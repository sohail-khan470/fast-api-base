#!/usr/bin/env python3
"""
Database Testing and Query Script for recruitment_db
This script helps you connect to and query your PostgreSQL database.
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker
from app.core.config import get_settings
from app.core.database import Base, get_db
from app.modules.users.model import User
from app.modules.roles.model import Role, RoleName


def test_database_connection():
    """Test the database connection and display basic info"""
    try:
        settings = get_settings()
        print(f" Testing database connection...")
        print(f" Database URL: {settings.DATABASE_URL}")
        
        engine = create_engine(settings.DATABASE_URL)
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f" Successfully connected to PostgreSQL!")
            print(f" Database version: {version}")
            
        return engine
        
    except Exception as e:
        print(f" Database connection failed: {e}")
        return None


def list_tables(engine):
    """List all tables in the database"""
    try:
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        print(f"\n Database Tables ({len(tables)} found):")
        print("-" * 50)
        
        if not tables:
            print("No tables found in the database.")
            return
            
        for table in tables:
            columns = inspector.get_columns(table)
            print(f" {table} ({len(columns)} columns)")
            for col in columns[:3]:  # Show first 3 columns
                print(f"   - {col['name']} ({col['type']})")
            if len(columns) > 3:
                print(f"   ... and {len(columns)-3} more columns")
        
    except Exception as e:
        print(f" Error listing tables: {e}")


def query_users(engine):
    """Query and display users from the database"""
    try:
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        with SessionLocal() as db:
            print(f"\n Users in database:")
            print("-" * 50)
            
            users = db.query(User).all()
            
            if not users:
                print("No users found in the database.")
                return
                
            for user in users:
                print(f" ID: {user.user_id}")
                print(f"   Email: {user.email}")
                print(f"   Name: {user.first_name} {user.last_name}")
                print(f"   Active: {user.is_active}")
                print(f"   Role ID: {user.role_id}")
                print()
                
    except Exception as e:
        print(f" Error querying users: {e}")


def query_roles(engine):
    """Query and display roles from the database"""
    try:
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        with SessionLocal() as db:
            print(f"\n Roles in database:")
            print("-" * 50)
            
            roles = db.query(Role).all()
            
            if not roles:
                print("No roles found in the database.")
                return
                
            for role in roles:
                print(f" ID: {role.id}")
                print(f"   Name: {role.name.value if role.name else 'Unknown'}")
                print(f"   Description: {role.description}")
                print(f"   Created: {role.created_at}")
                print()
                
    except Exception as e:
        print(f" Error querying roles: {e}")


def run_custom_query(engine):
    """Run a custom SQL query"""
    print(f"\n Custom SQL Query:")
    print("-" * 50)
    print("Enter your SQL query (or 'exit' to quit):")
    
    while True:
        try:
            query = input("SQL> ").strip()
            
            if query.lower() in ['exit', 'quit', 'q']:
                break
                
            if not query:
                continue
                
            with engine.connect() as conn:
                result = conn.execute(text(query))
                
                if result.returns_rows:
                    rows = result.fetchall()
                    columns = result.keys()
                    
                    print(f"\n Results ({len(rows)} rows):")
                    print("-" * 30)
                    
                    # Print column headers
                    print(" | ".join(columns))
                    print("-" * (len(" | ".join(columns))))
                    
                    # Print rows
                    for row in rows[:10]:  # Limit to 10 rows
                        print(" | ".join(str(value) for value in row))
                    
                    if len(rows) > 10:
                        print(f"... and {len(rows)-10} more rows")
                else:
                    print(" Query executed successfully (no results returned)")
                    
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f" Query error: {e}")


def main():
    """Main function to run database tests and queries"""
    print(" Recruitment DB - Database Testing Script")
    print("=" * 50)
    
    # Test connection
    engine = test_database_connection()
    if not engine:
        return
    
    # List tables
    list_tables(engine)
    
    # Query data
    query_users(engine)
    query_roles(engine)
    
    # Interactive query mode
    print(f"\n Available commands:")
    print("- Type 'tables' to list tables again")
    print("- Type 'users' to query users again")  
    print("- Type 'roles' to query roles again")
    print("- Type SQL queries directly")
    print("- Type 'exit' to quit")
    
    while True:
        try:
            command = input("\nCommand> ").strip().lower()
            
            if command in ['exit', 'quit', 'q']:
                break
            elif command == 'tables':
                list_tables(engine)
            elif command == 'users':
                query_users(engine)
            elif command == 'roles':
                query_roles(engine)
            elif command:
                # Execute as SQL query
                try:
                    with engine.connect() as conn:
                        result = conn.execute(text(command))
                        
                        if result.returns_rows:
                            rows = result.fetchall()
                            columns = result.keys()
                            
                            print(f"\n Results ({len(rows)} rows):")
                            if columns:
                                print(" | ".join(columns))
                                print("-" * 30)
                            
                            for row in rows[:10]:
                                print(" | ".join(str(value) for value in row))
                            
                            if len(rows) > 10:
                                print(f"... and {len(rows)-10} more rows")
                        else:
                            print(" Query executed successfully")
                            
                except Exception as e:
                    print(f" Error: {e}")
                
        except KeyboardInterrupt:
            print("\nGoodbye! ")
            break


if __name__ == "__main__":
    main()