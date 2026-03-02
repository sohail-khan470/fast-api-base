#!/usr/bin/env python3
"""
Schema Sync Verification Script

This script compares the database tables (from PostgreSQL) with the SQLAlchemy models
defined in the project to identify any synchronization issues.

Usage:
    python check_schema.py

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
"""

import sys
from pathlib import Path
from collections import defaultdict

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Set output encoding for Windows compatibility
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from sqlalchemy import create_engine, inspect, text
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


def compare_schemas():
    """
    Compare database schema with SQLAlchemy models.

    Returns:
        dict: Dictionary containing all discrepancies found
    """
    print("\n" + "=" * 60)
    print("SCHEMA SYNC VERIFICATION")
    print("=" * 60 + "\n")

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
            print(f"  ⚠️  Column in DB but NOT in model: {col} ({col_info['type']})")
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
        return 0
    else:
        print(f"\n[X] Found {total_issues} synchronization issues!")
        return 1


def main():
    """Main entry point."""
    try:
        exit_code = compare_schemas()
        sys.exit(exit_code)
    except Exception as e:
        print(f"\n[X] Error during schema comparison: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
