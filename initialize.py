#!/usr/bin/env python
"""
Initialize Hospital Management System
This script sets up the default admin account on first run.
"""

import requests
import json
import sys

# Configuration
BASE_URL = 'http://localhost:5000'
DEFAULT_ADMIN = {
    'admin_name': 'Hospital Administrator',
    'admin_username': 'admin',
    'admin_password': 'Admin@123',
    'admin_email': 'admin@hospital.com'
}

def check_server():
    """Check if the Flask server is running"""
    try:
        response = requests.get(f'{BASE_URL}/')
        return True
    except:
        return False

def create_admin():
    """Create default admin account"""
    try:
        print("Creating default admin account...")
        response = requests.post(
            f'{BASE_URL}/admin-register',
            json=DEFAULT_ADMIN,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 201:
            print("✓ Admin account created successfully!")
            print(f"  Username: {DEFAULT_ADMIN['admin_username']}")
            print(f"  Password: {DEFAULT_ADMIN['admin_password']}")
            print(f"  Email: {DEFAULT_ADMIN['admin_email']}")
            return True
        elif response.status_code == 409:
            print("✓ Admin account already exists.")
            return True
        else:
            print(f"✗ Error creating admin: {response.json()}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    print("=" * 50)
    print("Hospital Management System - Initialization")
    print("=" * 50)
    
    # Check if server is running
    print("\nChecking if server is running...")
    if not check_server():
        print("✗ Server is not running!")
        print("Please start the server with: python app.py")
        sys.exit(1)
    
    print("✓ Server is running!")
    
    # Create admin account
    print("\nSetting up authentication...")
    if create_admin():
        print("\n" + "=" * 50)
        print("Setup completed successfully!")
        print("=" * 50)
        print("\nAccess points:")
        print(f"  Patient Login: {BASE_URL}/patient-login.html")
        print(f"  Patient Register: {BASE_URL}/patient-register.html")
        print(f"  Admin Login: {BASE_URL}/admin-login.html")
        print("\nDocumentation:")
        print("  - QUICKSTART.md - Quick setup guide")
        print("  - AUTHENTICATION.md - Full documentation")
    else:
        print("\n✗ Setup failed!")
        sys.exit(1)

if __name__ == '__main__':
    main()
