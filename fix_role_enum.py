#!/usr/bin/env python3
"""
Fix PostgreSQL role_name enum to include all required role values
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy import create_engine, text
from app.core.config import get_settings

def fix_role_enum():
    """Fix the role_name enum in PostgreSQL database"""
    settings = get_settings()
    engine = create_engine(settings.DATABASE_URL)
    
    print(" Fixing role_name enum in database...")
    
    with engine.connect() as conn:
        # Check if enum exists and what values it has
        check_enum = text("""
            SELECT enumlabel 
            FROM pg_enum 
            JOIN pg_type ON pg_enum.enumtypid = pg_type.oid 
            WHERE pg_type.typname = 'role_name_enum'
            ORDER BY enumsortorder;
        """)
        
        try:
            result = conn.execute(check_enum)
            existing_values = [row[0] for row in result]
            print(f" Current enum values: {existing_values}")
        except Exception as e:
            print(f"  Enum doesn't exist or error checking: {e}")
            existing_values = []
        
        # Required role values
        required_roles = ['system_administrator', 'superuser', 'recruiter', 'candidate']
        
        # Add missing enum values
        for role in required_roles:
            if role not in existing_values:
                try:
                    add_value = text(f"ALTER TYPE role_name_enum ADD VALUE '{role}';")
                    conn.execute(add_value)
                    conn.commit()
                    print(f" Added '{role}' to role_name_enum")
                except Exception as e:
                    print(f"  Could not add '{role}': {e}")
                    conn.rollback()
            else:
                print(f" '{role}' already exists in enum")
        
        # If enum doesn't exist or has issues, drop and recreate
        if not existing_values:
            print("\n Creating role_name enum from scratch...")
            try:
                # Drop existing enum if it exists
                drop_enum = text("DROP TYPE IF EXISTS role_name_enum CASCADE;")
                conn.execute(drop_enum)
                conn.commit()
                
                # Create new enum with all values
                roles_str = "', '".join(required_roles)
                create_enum = text(f"CREATE TYPE role_name_enum AS ENUM ('{roles_str}');")
                conn.execute(create_enum)
                conn.commit()
                
                # Update the column to use the enum
                alter_column = text("""
                    ALTER TABLE roles 
                    ALTER COLUMN role_name TYPE role_name_enum 
                    USING role_name::role_name_enum;
                """)
                conn.execute(alter_column)
                conn.commit()
                
                print(" Successfully created role_name_enum")
            except Exception as e:
                print(f" Error creating enum: {e}")
                conn.rollback()
                raise
        
        # Verify final state
        result = conn.execute(check_enum)
        final_values = [row[0] for row in result]
        print(f"\n Final enum values: {final_values}")
        
        # Check if all required roles exist
        missing = set(required_roles) - set(final_values)
        if missing:
            print(f"  Still missing: {missing}")
            print(" Manual intervention may be required")
        else:
            print(" All required role values are present!")
    
    print("\n Database enum fix completed!")


if __name__ == "__main__":
    try:
        fix_role_enum()
    except Exception as e:
        print(f"\n Error: {e}")
        sys.exit(1)
