#!/usr/bin/env python3
"""
Test Authentication System
Quick test to verify our enhanced authentication is working.
"""

import sys
import os
from pathlib import Path
import httpx
import asyncio
import json

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_google_auth_url():
    """Test Google OAuth URL generation"""
    try:
        response = httpx.get("http://localhost:8000/api/v1/auth/google")
        print(" Google OAuth URL Test:")
        if response.status_code == 200:
            data = response.json()
            print(f" Status: {response.status_code}")
            print(f" Auth URL: {data.get('auth_url')}")
            print(f" Redirect URI: {data.get('redirect_uri')}")
            return True
        else:
            print(f" Status: {response.status_code}")
            print(f" Error: {response.text}")
            return False
    except Exception as e:
        print(f" Error: {e}")
        return False

def test_email_password_login():
    """Test email/password login"""
    try:
        # Try to login with existing test user
        login_data = {
            "email": "admin@recruitflow.se", # Existing user
            "password": "admin123"  # Password we set
        }
        
        response = httpx.post(
            "http://localhost:8000/api/v1/auth/login", 
            json=login_data,
            timeout=10.0
        )
        
        print("\n Email/Password Login Test:")
        print(f" Email: {login_data['email']}")
        print(f" Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(" Login successful!")
            print(f" User: {data['user']['full_name']}")
            print(f" Role: {data['user']['role']}")
            print(f" Modules: {len(data['access_control']['modules'])} available")
            print(f" Permissions: {len(data['access_control']['permissions'])} granted")
            print(f" Token: {data['auth']['access_token'][:20]}...")
            return True
        else:
            print(f" Login failed")
            print(f" Error: {response.text}")
            return False
            
    except Exception as e:
        print(f" Error: {e}")
        return False

def test_me_endpoint():
    """Test the /auth/me endpoint with a valid token"""
    # This would require a valid token from login
    print("\n /auth/me endpoint test (requires manual token)...")
    print(" Skipped - needs valid token from login")

async def main():
    """Main test function"""
    print(" Testing Recruitment Backend Authentication")
    print("=" * 50)
    
    print(" Testing server connection...")
    try:
        response = httpx.get("http://localhost:8000/docs", timeout=5)
        if response.status_code == 200:
            print(" FastAPI server is running")
        else:
            print(f" Server responding but docs unavailable: {response.status_code}")
    except Exception as e:
        print(f" Cannot connect to server: {e}")
        print(" Make sure to start the server with: uvicorn app.main:app --reload --port 8001")
        return
    
    # Test OAuth URL generation 
    test_google_auth_url()
    
    # Test email/password login
    test_email_password_login()
    
    # Test protected endpoint
    test_me_endpoint()
    
    print("\n Authentication Testing Complete!")
    print("\n Next Steps:")
    print("1. Set password for existing users")  
    print("2. Test Google OAuth flow")
    print("3. Test protected endpoints with tokens")
    print("4. Verify role-based access control")

if __name__ == "__main__":
    asyncio.run(main())