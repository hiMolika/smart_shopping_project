#!/usr/bin/env python3
"""
Simple script to run the Django server with proper setup
"""

import os
import sys
import subprocess
import time

def check_requirements():
    """Check if all requirements are installed"""
    try:
        import django
        import requests
        import aiohttp
        import bs4
        print("✓ All required packages are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing required package: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def run_migrations():
    """Run Django migrations"""
    print("Running Django migrations...")
    try:
        result = subprocess.run([sys.executable, 'manage.py', 'migrate'], 
                              capture_output=True, text=True, check=True)
        print("✓ Migrations completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Migration failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def start_server():
    """Start the Django development server"""
    print("Starting Django development server...")
    print("Server will be available at: http://127.0.0.1:8000/")
    print("API endpoints:")
    print("  - Health Check: http://127.0.0.1:8000/api/health/")
    print("  - API Info: http://127.0.0.1:8000/api/")
    print("  - Search: http://127.0.0.1:8000/api/search/?query=peanut butter")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        subprocess.run([sys.executable, 'manage.py', 'runserver'], check=True)
    except KeyboardInterrupt:
        print("\n" + "=" * 60)
        print("Server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"✗ Server failed to start: {e}")

def main():
    """Main function to set up and run the server"""
    print("Smart Shopping Assistant - Server Setup")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not os.path.exists('manage.py'):
        print("✗ manage.py not found. Please run this script from the project root directory.")
        return
    
    # Check requirements
    if not check_requirements():
        return
    
    # Run migrations
    if not run_migrations():
        return
    
    # Start server
    start_server()

if __name__ == "__main__":
    main()