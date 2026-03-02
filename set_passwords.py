#!/usr/bin/env python3
"""
Set passwords for existing users to test email/password authentication
"""

import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.core.database import get_db
from app.core.security import hash_password
from sqlalchemy import text

def set_user_passwords():
    """Set passwords for existing users"""
    db = next(get_db())
    try:
        # Get existing users
        result = db.execute(text("SELECT user_id, email FROM users"))
        users = result.fetchall()
        
        print(f"Found {len(users)} users")
        
        # Set test passwords for users
        password_mapping = {
            "admin@recruitflow.se": "admin123",
            "john.doe@example.com": "john123",
            "jane.smith@example.com": "jane123",
            "recruiter@company.com": "recruiter123",
            "candidate@example.com": "candidate123"
        }
        
        for user in users:
            email = user[1]
            user_id = user[0]
            
            if email in password_mapping:
                password = password_mapping[email]
                hashed = hash_password(password)
                print(f"Set password for {email} -> {password}")
            else:
                # Set default password
                hashed = hash_password("test123")
                print(f"Set default password for {email} -> test123")
            
            # Update password using raw SQL
            db.execute(text(
                "UPDATE users SET password_hash = :password_hash WHERE user_id = :user_id"
            ), {
                "password_hash": hashed,
                "user_id": user_id
            })
        
        db.commit()
        print(" All user passwords updated successfully!")
    finally:
        db.close()

if __name__ == "__main__":
    set_user_passwords()