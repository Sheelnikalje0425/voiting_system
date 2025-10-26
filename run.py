#!/usr/bin/env python3
"""
Smart Election System - Run Script
"""
import os
import sys

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from main import app

if __name__ == '__main__':
    print("🚀 Starting Smart Election System...")
    print("📧 Default Admin: admin@smartelection.com / admin123")
    print("👤 Default Voter: voter@example.com / voter123")
    print("📍 Access: http://localhost:5000")
    app.run(debug=True)