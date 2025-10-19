#!/usr/bin/env python
"""
Simple script to run the API server
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.main import main

if __name__ == "__main__":
    print("🚀 Starting AI Content Detection API...")
    print("=" * 60)
    main()

