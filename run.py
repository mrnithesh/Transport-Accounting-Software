#!/usr/bin/env python3
"""
Transport Accounting System
Startup script for the Flask application
"""

from app import app

if __name__ == '__main__':
    print("Starting Transport Accounting System...")
    print("Default login: admin / admin")
    print("Access the application at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
