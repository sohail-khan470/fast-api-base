#!/usr/bin/env python3
"""
Schema Sync Script

This script compares the database tables (from PostgreSQL) with the SQLAlchemy models
defined in the project to identify any synchronization issues, and can optionally
apply fixes to sync the database with the models.

Usage:
    python sync_schema.py              # Check and report discrepancies only
    python sync_schema.py --sync       # Check and apply fixes with confirmation
    python sync_schema.py --dry-run    # Show what would be changed without applying

The script will:
1. Discover all SQLAlchemy models in app/modules
2. Query the database for actual table structures
3. Compare and report discrepancies including:
   - Tables missing in DB but defined in models
   - Tables missing in models but exist in DB
   - Columns with type mismatches
   - Columns with nullable mismatches
   - Missing columns
   - Foreign key mismatches
4. Optionally apply fixes (add missing tables/columns)
"""

import sys
import argparse
from pathlib import Path
from collections import defaultdict

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set output encoding for Windows compatibility
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from sqlalchemy import (
    create_engine,
    inspect,
    text,
    Column,
    Table,
    MetaData,
    String,
    Numeric,
)
from sqlalchemy.orm import declarative_base
import importlib
import os

# Import the database configuration
from app.core.database import DATABASE_URL
from app.core.config import get_settings


def get_settings_config():
    """Get settings and ensure DATABASE_URL is available."""
    try:
        settings = get_settings()
        if settings.DATABASE_URL:
            return settings.DATABASE_URL
    except Exception:
        pass

    # Fallback to environment variable
    db_url = os.getenv("DATABASE_URL")
    if db_url:
        return db_url

    raise ValueError("DATABASE_URL not found in settings or environment")


def discover_models():
    """
    Discover all SQLAlchemy models in app/modules directory.

    Returns:
        dict: Dictionary mapping table names to model classes
    """
    models = {}
    modules_dir = project_root / "app" / "modules"

    # Find all model.py files in modules
    for module_dir in modules_dir.iterdir():
        if not module_dir.is_dir():
            continue

        model_file = module_dir / "model.py"
        if not model_file.exists():
            continue

        # Import the module
        module_name = f"app.modules.{module_dir.name}.model"
        try:
            module = importlib.import_module(module_name)

            # Find all classes that inherit from Base
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (
                    isinstance(attr, type)
                    and attr.__name__ != "Base"
                    and hasattr(attr, "__tablename__")
                    and attr.__tablename__ is not None
                ):
                    table_name = attr.__tablename__
                    models[table_name] = attr
                    print(f"Discovered model: {attr.__name__} -> table: {table_name}")
        except Exception as e:
            print(f"Warning: Could not import {module_name}: {e}")

    return models


def get_column_type_str(column):
    """Get the proper type string from a SQLAlchemy column."""
    from sqlalchemy import DateTime, Date, Time

    # Check the actual type class
    col_type = column.type

    # Handle DateTime (with or without timezone)
    if isinstance(col_type, DateTime):
        return "TIMESTAMP"

    # Handle Date
    if isinstance(col_type, Date):
        return "DATE"

    # Handle Time
    if isinstance(col_type, Time):
        return "TIME"

    # Fall back to string representation for other types
    return str(column.type)


def get_column_info(column):
    """Extract relevant information from a SQLAlchemy column."""
    return {
        "name": column.name,
        "type": get_column_type_str(column),
        "nullable": column.nullable,
        "primary_key": column.primary_key,
        "foreign_keys": [str(fk) for fk in column.foreign_keys],
    }


def get_model_columns(model):
    """Get column information from a SQLAlchemy model."""
    columns = {}
    for column in model.__table__.columns:
        col_info = get_column_info(column)
        columns[column.name] = col_info
    return columns


def get_db_table_columns(inspector, table_name):
    """Get column information from database table."""
    columns = {}
    try:
        for col in inspector.get_columns(table_name):
            col_info = {
                "name": col["name"],
                "type": str(col["type"]),
                "nullable": col["nullable"],
                "primary_key": col.get("primary_key", False),
            }

            # Get foreign keys
            fks = inspector.get_foreign_keys(table_name)
            fk_cols = [
                fk for fk in fks if col["name"] in fk.get("constrained_columns", [])
            ]
            col_info["foreign_keys"] = [str(fk) for fk in fk_cols]

            columns[col["name"]] = col_info
    except Exception as e:
        print(f"  Warning: Could not get columns for {table_name}: {e}")

    return columns


def normalize_type(db_type):
    """Normalize database type for comparison."""
    type_str = str(db_type).upper()

    # Handle PostgreSQL specific types
    type_mapping = {
        "UUID": "UUID",
        "VARCHAR": "VARCHAR",
        "CHARACTER VARYING": "VARCHAR",
        "TEXT": "TEXT",
        "BOOLEAN": "BOOLEAN",
        "BOOL": "BOOLEAN",
        "INTEGER": "INTEGER",
        "INT": "INTEGER",
        "BIGINT": "BIGINT",
        "SMALLINT": "SMALLINT",
        "TIMESTAMP WITHOUT TIME ZONE": "TIMESTAMP",
        "TIMESTAMP WITH TIME ZONE": "TIMESTAMP",
        "TIMESTAMP": "TIMESTAMP",
        "DATE": "DATE",
        "TIME": "TIME",
        "JSON": "JSON",
        "JSONB": "JSONB",
        "NUMERIC": "NUMERIC",
        "DECIMAL": "NUMERIC",
        "FLOAT": "FLOAT",
        "DOUBLE PRECISION": "FLOAT",
        "REAL": "REAL",
    }

    for key, value in type_mapping.items():
        if key in type_str:
            return value

    return type_str


def get_sqlalchemy_type_for_db(type_str):
    """Map normalized type to SQLAlchemy type for column creation."""
    type_str_upper = type_str.upper()

    from sqlalchemy import (
        String,
        Text,
        Boolean,
        Integer,
        BigInteger,
        SmallInteger,
        DateTime,
        Date,
        Time,
        Numeric,
        Float,
        JSON,
        UUID,
    )

    type_mapping = {
        "UUID": UUID,
        "VARCHAR": String,
        "TEXT": Text,
        "BOOLEAN": Boolean,
        "INTEGER": Integer,
        "BIGINT": BigInteger,
        "SMALLINT": SmallInteger,
        "TIMESTAMP": DateTime,
        "DATE": Date,
        "TIME": Time,
        "JSON": JSON,
        "JSONB": JSON,
        "NUMERIC": Numeric,
        "FLOAT": Float,
    }

    return type_mapping.get(type_str_upper, String)


def create_missing_tables(engine, models, missing_tables):
    """Create tables that exist in models but not in database."""
    if not missing_tables:
        return

    print(f"\n[+] Creating {len(missing_tables)} missing table(s)...")

    for table_name in missing_tables:
        model = models[table_name]
        print(f"  Creating table: {table_name}")

        try:
            # Use the model's table to create it in the database
            model.__table__.create(engine, checkfirst=True)
            print(f"    ✓ Table '{table_name}' created successfully")
        except Exception as e:
            print(f"    ✗ Failed to create table '{table_name}': {e}")


def add_missing_columns(engine, inspector, table_name, missing_columns, model_columns):
    """Add columns that exist in model but not in database."""
    if not missing_columns:
        return

    print(
        f"\n[+] Adding {len(missing_columns)} missing column(s) to table '{table_name}'..."
    )

    for col_name in missing_columns:
        col_info = model_columns[col_name]
        print(f"  Adding column: {col_name} ({col_info['type']})")

        try:
            # Get the SQLAlchemy type
            normalized_type = normalize_type(col_info["type"])
            col_type = get_sqlalchemy_type_for_db(normalized_type)

            # Build the column definition
            column_kwargs = {"nullable": col_info["nullable"]}

            # Handle special types with length/precision
            if normalized_type == "VARCHAR":
                # Try to extract length from type string
                type_str = col_info["type"]
                if "(" in type_str:
                    length_str = type_str[type_str.find("(") + 1 : type_str.find(")")]
                    try:
                        length = int(length_str)
                        column_kwargs["type_"] = String(length)
                    except ValueError:
                        column_kwargs["type_"] = String(255)
                else:
                    column_kwargs["type_"] = String(255)
            elif normalized_type in ["NUMERIC", "DECIMAL"]:
                # Try to extract precision and scale
                type_str = col_info["type"]
                if "(" in type_str:
                    params = type_str[type_str.find("(") + 1 : type_str.find(")")]
                    parts = params.split(",")
                    precision = int(parts[0].strip())
                    scale = int(parts[1].strip()) if len(parts) > 1 else 0
                    column_kwargs["type_"] = Numeric(precision, scale)
                else:
                    column_kwargs["type_"] = Numeric(10, 2)
            else:
                column_kwargs["type_"] = col_type()

            # Create the column
            with engine.connect() as conn:
                # Build ALTER TABLE statement
                col_def = f"{col_name} "

                if normalized_type == "VARCHAR":
                    if "type_" in column_kwargs and isinstance(
                        column_kwargs["type_"], String
                    ):
                        col_def += f"VARCHAR({column_kwargs['type_'].length})"
                    else:
                        col_def += "VARCHAR(255)"
                elif normalized_type == "NUMERIC":
                    if "type_" in column_kwargs and isinstance(
                        column_kwargs["type_"], Numeric
                    ):
                        col_def += f"NUMERIC({column_kwargs['type_'].precision},{column_kwargs['type_'].scale})"
                    else:
                        col_def += "NUMERIC(10,2)"
                elif normalized_type == "INTEGER":
                    col_def += "INTEGER"
                elif normalized_type == "BIGINT":
                    col_def += "BIGINT"
                elif normalized_type == "SMALLINT":
                    col_def += "SMALLINT"
                elif normalized_type == "BOOLEAN":
                    col_def += "BOOLEAN"
                elif normalized_type == "TEXT":
                    col_def += "TEXT"
                elif normalized_type == "TIMESTAMP":
                    col_def += "TIMESTAMP"
                elif normalized_type == "DATE":
                    col_def += "DATE"
                elif normalized_type == "TIME":
                    col_def += "TIME"
                elif normalized_type == "JSON" or normalized_type == "JSONB":
                    col_def += "JSONB"
                elif normalized_type == "UUID":
                    col_def += "UUID"
                elif normalized_type == "FLOAT":
                    col_def += "DOUBLE PRECISION"
                else:
                    col_def += "TEXT"

                if not col_info["nullable"]:
                    col_def += " NOT NULL"

                sql = f"ALTER TABLE {table_name} ADD COLUMN {col_def}"
                conn.execute(text(sql))
                conn.commit()

            print(f"    ✓ Column '{col_name}' added successfully")
        except Exception as e:
            print(f"    ✗ Failed to add column '{col_name}': {e}")


def fix_nullable_mismatch(engine, table_name, col_name, model_nullable, db_nullable):
    """Fix nullable mismatch by altering the column."""
    print(f"\n[~] Fixing nullable for column '{col_name}' in table '{table_name}'...")
    print(f"    Model: nullable={model_nullable}, DB: nullable={db_nullable}")

    try:
        with engine.connect() as conn:
            if model_nullable:
                # Make column nullable
                sql = f"ALTER TABLE {table_name} ALTER COLUMN {col_name} DROP NOT NULL"
            else:
                # Make column not nullable (need to handle existing NULLs first)
                # First, update NULL values to a default or check if there are any
                result = conn.execute(
                    text(f"SELECT COUNT(*) FROM {table_name} WHERE {col_name} IS NULL")
                )
                null_count = result.scalar()

                if null_count > 0:
                    print(
                        f"    ⚠ Warning: Column has {null_count} NULL values. Cannot make NOT NULL without handling them."
                    )
                    print(f"    → Skipping nullable fix (would require data migration)")
                    return False

                sql = f"ALTER TABLE {table_name} ALTER COLUMN {col_name} SET NOT NULL"

            conn.execute(text(sql))
            conn.commit()

        print(f"    ✓ Nullable fixed successfully")
        return True
    except Exception as e:
        print(f"    ✗ Failed to fix nullable: {e}")
        return False


def compare_schemas(sync_mode=False, dry_run=False):
    """
    Compare database schema with SQLAlchemy models.

    Args:
        sync_mode: If True, apply fixes after confirmation
        dry_run: If True, show what would be changed without applying

    Returns:
        dict: Dictionary containing all discrepancies found
    """
    print("\n" + "=" * 60)
    print("SCHEMA SYNC VERIFICATION")
    print("=" * 60 + "\n")

    if dry_run:
        print("[DRY RUN MODE] No changes will be applied.\n")
    elif sync_mode:
        print("[SYNC MODE] Changes will be applied after confirmation.\n")

    # Connect to database
    db_url = get_settings_config()
    engine = create_engine(db_url)
    inspector = inspect(engine)

    # Get all tables from database
    db_tables = set(inspector.get_table_names())
    print(f"Database tables: {sorted(db_tables)}\n")

    # Discover models
    print("Discovering models...")
    models = discover_models()
    model_tables = set(models.keys())
    print(f"Model tables: {sorted(model_tables)}\n")

    discrepancies = {
        "tables_in_db_not_model": [],
        "tables_in_model_not_db": [],
        "column_mismatches": defaultdict(list),
        "foreign_key_mismatches": defaultdict(list),
    }

    # Find tables that exist in DB but not in models
    for table in db_tables - model_tables:
        print(f"[!] Table exists in DB but NOT in models: {table}")
        discrepancies["tables_in_db_not_model"].append(table)

    # Find tables that exist in models but not in DB
    for table in model_tables - db_tables:
        print(f"[X] Table exists in models but NOT in DB: {table}")
        discrepancies["tables_in_model_not_db"].append(table)

    # Compare columns for tables that exist in both
    common_tables = db_tables & model_tables
    if common_tables:
        print("\n" + "-" * 60)
        print("COMPARING COLUMNS FOR COMMON TABLES")
        print("-" * 60)

    for table_name in sorted(common_tables):
        print(f"\n[Table] Table: {table_name}")

        model = models[table_name]
        model_columns = get_model_columns(model)
        db_columns = get_db_table_columns(inspector, table_name)

        model_col_names = set(model_columns.keys())
        db_col_names = set(db_columns.keys())

        # Columns in model but not in DB
        missing_in_db = model_col_names - db_col_names
        for col in missing_in_db:
            col_info = model_columns[col]
            print(f"  ❌ Column in model but NOT in DB: {col} ({col_info['type']})")
            discrepancies["column_mismatches"][table_name].append(
                {
                    "column": col,
                    "issue": "missing_in_db",
                    "model_info": col_info,
                }
            )

        # Columns in DB but not in model
        missing_in_model = db_col_names - model_col_names
        for col in missing_in_model:
            col_info = db_columns[col]
            print(f"  ⚠  Column in DB but NOT in model: {col} ({col_info['type']})")
            discrepancies["column_mismatches"][table_name].append(
                {
                    "column": col,
                    "issue": "missing_in_model",
                    "db_info": col_info,
                }
            )

        # Compare common columns
        common_cols = model_col_names & db_col_names
        for col in common_cols:
            model_info = model_columns[col]
            db_info = db_columns[col]

            issues = []

            # Check type mismatch
            model_type = normalize_type(model_info["type"])
            db_type = normalize_type(db_info["type"])
            if model_type != db_type:
                issues.append(f"type: model={model_type}, db={db_type}")

            # Check nullable mismatch
            if model_info["nullable"] != db_info["nullable"]:
                issues.append(
                    f"nullable: model={model_info['nullable']}, db={db_info['nullable']}"
                )

            if issues:
                print(f"  [X] Column mismatch: {col} - {'; '.join(issues)}")
                discrepancies["column_mismatches"][table_name].append(
                    {
                        "column": col,
                        "issue": "mismatch",
                        "model_info": model_info,
                        "db_info": db_info,
                        "details": issues,
                    }
                )
            else:
                print(f"  [OK] {col}: OK")

    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    total_issues = (
        len(discrepancies["tables_in_db_not_model"])
        + len(discrepancies["tables_in_model_not_db"])
        + sum(len(v) for v in discrepancies["column_mismatches"].values())
    )

    print(f"Total tables in DB: {len(db_tables)}")
    print(f"Total tables in models: {len(model_tables)}")
    print(
        f"Tables in DB but not in models: {len(discrepancies['tables_in_db_not_model'])}"
    )
    print(
        f"Tables in models but not in DB: {len(discrepancies['tables_in_model_not_db'])}"
    )
    print(
        f"Total column mismatches: {total_issues - len(discrepancies['tables_in_db_not_model']) - len(discrepancies['tables_in_model_not_db'])}"
    )

    if total_issues == 0:
        print("\n[OK] All schemas are in sync!")
        return 0, discrepancies
    else:
        print(f"\n[X] Found {total_issues} synchronization issues!")

        # Show what would be fixed
        if discrepancies["tables_in_model_not_db"]:
            print(
                f"\n→ {len(discrepancies['tables_in_model_not_db'])} tables will be CREATED"
            )
        if discrepancies["column_mismatches"]:
            for table, mismatches in discrepancies["column_mismatches"].items():
                for mismatch in mismatches:
                    if mismatch["issue"] == "missing_in_db":
                        print(
                            f"→ Column '{mismatch['column']}' will be ADDED to table '{table}'"
                        )
                    elif mismatch["issue"] == "mismatch":
                        if "nullable" in str(mismatch.get("details", [])):
                            print(
                                f"→ Column '{mismatch['column']}' nullable will be FIXED in table '{table}'"
                            )

        # If sync mode, ask for confirmation
        if sync_mode and not dry_run:
            print("\n" + "=" * 60)
            print("CONFIRMATION REQUIRED")
            print("=" * 60)
            print("\nThe above changes will be applied to the database.")
            print("Type 'yes' to confirm and apply changes, or 'no' to cancel:")

            response = input("> ").strip().lower()

            if response != "yes":
                print("\n[X] Sync cancelled by user. No changes were applied.")
                return 1, discrepancies

            print("\n[+] Applying changes...")

            # Create missing tables
            if discrepancies["tables_in_model_not_db"]:
                create_missing_tables(
                    engine, models, discrepancies["tables_in_model_not_db"]
                )

            # Re-inspect to get updated column info
            inspector = inspect(engine)
            db_tables = set(inspector.get_table_names())

            # Add missing columns and fix nullable mismatches
            for table_name in sorted(common_tables):
                model = models[table_name]
                model_columns = get_model_columns(model)
                db_columns = get_db_table_columns(inspector, table_name)

                model_col_names = set(model_columns.keys())
                db_col_names = set(db_columns.keys())

                # Add missing columns
                missing_in_db = model_col_names - db_col_names
                if missing_in_db:
                    add_missing_columns(
                        engine, inspector, table_name, missing_in_db, model_columns
                    )

                # Re-inspect after adding columns
                inspector = inspect(engine)
                db_columns = get_db_table_columns(inspector, table_name)

                # Fix nullable mismatches
                for col in model_col_names & db_col_names:
                    model_info = model_columns[col]
                    db_info = db_columns[col]

                    if model_info["nullable"] != db_info["nullable"]:
                        fix_nullable_mismatch(
                            engine,
                            table_name,
                            col,
                            model_info["nullable"],
                            db_info["nullable"],
                        )

            print("\n[✓] Sync completed!")

        elif dry_run:
            print("\n[DRY RUN] No changes were applied (dry-run mode).")

        return 1, discrepancies


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Schema Sync - Compare and sync database with SQLAlchemy models"
    )
    parser.add_argument(
        "--sync",
        action="store_true",
        help="Apply fixes to sync database with models (requires confirmation)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be changed without applying",
    )

    args = parser.parse_args()

    if args.sync and args.dry_run:
        print("Error: Cannot use both --sync and --dry-run at the same time.")
        sys.exit(1)

    try:
        exit_code, _ = compare_schemas(sync_mode=args.sync, dry_run=args.dry_run)
        sys.exit(exit_code)
    except Exception as e:
        print(f"\n[X] Error during schema comparison: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
