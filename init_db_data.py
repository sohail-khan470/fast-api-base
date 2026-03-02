#!/usr/bin/env python3
"""
Database Initialization Script for recruitment_db
This script sets up initial data for modules, permissions, and sample users.
"""

import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import get_settings
from app.core.database import Base
from app.modules.roles.model import Role
from app.modules.roles.schema import RoleName
from app.modules.users.model import User
from app.modules.modules.model import Module
from app.modules.permissions.model import Permission, PermissionKey, RolePermission
from app.core.security import hash_password
import uuid
from datetime import datetime


def init_database():
    """Initialize database with sample data"""
    settings = get_settings()
    engine = create_engine(settings.DATABASE_URL)
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    with SessionLocal() as db:
        print(" Initializing recruitment_db with sample data...")
        
        # 1. Create Modules
        modules_data = [
            {"key": "dashboard", "name": "Dashboard", "icon": "dashboard", "order": 1},
            {"key": "candidates", "name": "Candidates", "icon": "people", "order": 2},
            {"key": "jobs", "name": "Job Postings", "icon": "work", "order": 3},
            {"key": "applications", "name": "Applications", "icon": "assignment", "order": 4},
            {"key": "reports", "name": "Reports", "icon": "bar_chart", "order": 5},
            {"key": "settings", "name": "Settings", "icon": "settings", "order": 6},
        ]
        
        created_modules = {}
        for mod_data in modules_data:
            # Check if module already exists
            existing = db.query(Module).filter(Module.module_key == mod_data["key"]).first()
            if not existing:
                module = Module(
                    module_key=mod_data["key"],
                    display_name=mod_data["name"],
                    icon_name=mod_data["icon"],
                    sort_order=mod_data["order"]
                )
                db.add(module)
                db.flush()
                created_modules[mod_data["key"]] = module
                print(f" Created module: {mod_data['name']}")
            else:
                created_modules[mod_data["key"]] = existing
                print(f" Module already exists: {mod_data['name']}")
        
        # 2. Create Permission Keys
        permission_keys_data = [
            "read", "create", "update", "delete", "manage", "export", "import", "approve"
        ]
        
        created_permission_keys = {}
        for key_name in permission_keys_data:
            existing = db.query(PermissionKey).filter(PermissionKey.key_name == key_name).first()
            if not existing:
                perm_key = PermissionKey(
                    key_name=key_name,
                    description=f"{key_name.capitalize()} permission"
                )
                db.add(perm_key)
                db.flush()
                created_permission_keys[key_name] = perm_key
                print(f" Created permission key: {key_name}")
            else:
                created_permission_keys[key_name] = existing
                print(f" Permission key already exists: {key_name}")
        
        # 3. Create Permissions (Module + PermissionKey combinations)
        permissions_data = [
            # Dashboard permissions
            ("dashboard", "read"),
            
            # Candidates permissions  
            ("candidates", "read"),
            ("candidates", "create"),
            ("candidates", "update"),
            ("candidates", "delete"),
            ("candidates", "export"),
            
            # Jobs permissions
            ("jobs", "read"),
            ("jobs", "create"),
            ("jobs", "update"),
            ("jobs", "delete"),
            ("jobs", "manage"),
            
            # Applications permissions
            ("applications", "read"),
            ("applications", "update"),
            ("applications", "approve"),
            ("applications", "export"),
            
            # Reports permissions
            ("reports", "read"),
            ("reports", "export"),
            
            # Settings permissions  
            ("settings", "read"),
            ("settings", "update"),
            ("settings", "manage"),
        ]
        
        created_permissions = {}
        for module_key, perm_key in permissions_data:
            module = created_modules[module_key]
            permission_key = created_permission_keys[perm_key]
            
            # Check if permission already exists
            existing = db.query(Permission).filter(
                Permission.module_id == module.module_id,
                Permission.permission_key_id == permission_key.permission_key_id
            ).first()
            
            if not existing:
                permission = Permission(
                    module_id=module.module_id,
                    permission_key_id=permission_key.permission_key_id,
                    display_name=f"{module_key}.{perm_key}"
                )
                db.add(permission)
                db.flush()
                created_permissions[f"{module_key}_{perm_key}"] = permission
                print(f" Created permission: {module_key}.{perm_key}")
            else:
                created_permissions[f"{module_key}_{perm_key}"] = existing
                print(f" Permission already exists: {module_key}.{perm_key}")
        
        # 4. Create Roles
        roles_data = [
            {"role_name": RoleName.ADMIN.value, "description": "System Administrator with full access"},
            {"role_name": RoleName.HR.value, "description": "HR Manager with hiring permissions"}, 
            {"role_name": RoleName.RECRUITER.value, "description": "Recruiter with candidate and job management"},
            {"role_name": RoleName.MANAGER.value, "description": "Department Manager with team oversight"},
            {"role_name": RoleName.USER.value, "description": "General User with limited access"}, 
            {"role_name": RoleName.CANDIDATE.value, "description": "Job Candidate with application access"},
        ]
        
        created_roles = {}
        for role_data in roles_data:
            existing = db.query(Role).filter(Role.role_name == role_data["role_name"]).first()
            if not existing:
                role = Role(
                    role_name=role_data["role_name"],
                    description=role_data["description"]
                )
                db.add(role)
                db.flush()
                created_roles[role_data["role_name"]] = role
                print(f" Created role: {role_data['role_name']}")
            else:
                created_roles[role_data["role_name"]] = existing
                print(f" Role already exists: {role_data['role_name']}")
        
        # 5. Create Role-Permission Mappings
        role_permissions = {
            RoleName.ADMIN.value: [  # Full access
                ("dashboard", "read"),
                ("candidates", "read"), ("candidates", "create"), ("candidates", "update"), ("candidates", "delete"), ("candidates", "export"),
                ("jobs", "read"), ("jobs", "create"), ("jobs", "update"), ("jobs", "delete"), ("jobs", "manage"),
                ("applications", "read"), ("applications", "update"), ("applications", "approve"), ("applications", "export"),
                ("reports", "read"), ("reports", "export"),
                ("settings", "read"), ("settings", "update"), ("settings", "manage"),
            ],
            RoleName.RECRUITER.value: [  # Job and candidate management
                ("dashboard", "read"),
                ("candidates", "read"), ("candidates", "create"), ("candidates", "update"), ("candidates", "export"),
                ("jobs", "read"), ("jobs", "create"), ("jobs", "update"),
                ("applications", "read"), ("applications", "update"), ("applications", "approve"),
                ("reports", "read"),
            ],
            RoleName.CANDIDATE.value: [  # Limited access
                ("dashboard", "read"),
                ("jobs", "read"),
                ("applications", "read"),
            ],
        }
        
        for role_name, perms in role_permissions.items():
            # Get role
            role = db.query(Role).filter(Role.role_name == role_name).first()
            if role:
                for module_key, perm_key in perms:
                    permission = created_permissions.get(f"{module_key}_{perm_key}")
                    if permission:
                        # Check if role-permission already exists
                        existing_rp = db.query(RolePermission).filter(
                            RolePermission.role_id == role.role_id,
                            RolePermission.permission_id == permission.permission_id
                        ).first()
                        
                        if not existing_rp:
                            role_permission = RolePermission(
                                role_id=role.role_id,
                                permission_id=permission.permission_id
                            )
                            db.add(role_permission)
                            print(f" Assigned permission {module_key}.{perm_key} to {role_name}")
                        else:
                            print(f" Permission {module_key}.{perm_key} already assigned to {role_name}")
        
        # 6. Create Sample Users with Passwords
        sample_users = [
            {
                "email": "admin@recruitment.test",
                "password": "admin123",
                "first_name": "Admin",
                "last_name": "User",
                "role_name": RoleName.ADMIN.value
            },
            {
                "email": "recruiter@recruitment.test",
                "password": "recruiter123", 
                "first_name": "Jane",
                "last_name": "Recruiter",
                "role_name": RoleName.RECRUITER.value
            },
            {
                "email": "candidate@recruitment.test",
                "password": "candidate123",
                "first_name": "John",
                "last_name": "Candidate", 
                "role_name": RoleName.CANDIDATE.value
            }
        ]
        
        for user_data in sample_users:
            existing_user = db.query(User).filter(User.email == user_data["email"]).first()
            if not existing_user:
                # Get role
                role = db.query(Role).filter(Role.role_name == user_data["role_name"]).first()
                if role:
                    user = User(
                        email=user_data["email"],
                        password_hash=hash_password(user_data["password"]),
                        first_name=user_data["first_name"],
                        last_name=user_data["last_name"],
                        role_id=role.role_id
                    )
                    db.add(user)
                    print(f" Created user: {user_data['email']} (password: {user_data['password']})")
            else:
                print(f" User already exists: {user_data['email']}")
        
        # Commit all changes
        db.commit()
        print(" Database initialization completed!")
        
        print("\n Test Credentials:")
        print("Admin: admin@recruitment.test / admin123")
        print("Recruiter: recruiter@recruitment.test / recruiter123")
        print("Candidate: candidate@recruitment.test / candidate123")


if __name__ == "__main__":
    init_database()