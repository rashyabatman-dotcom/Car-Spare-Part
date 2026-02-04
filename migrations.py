"""
============================================================
DATABASE MIGRATIONS FOR CAR SPARE PARTS E-COMMERCE
============================================================

This file provides migration utilities for the database.
Migrations help you evolve your database schema over time
while preserving existing data.

For beginners:
- Migrations track changes to your database structure
- They allow you to "upgrade" or "downgrade" your schema
- This is especially important when deploying to production

Usage:
    python migrations.py init      # Initialize the database
    python migrations.py reset     # Reset and recreate all tables
    python migrations.py seed      # Seed the database with sample data
============================================================
"""

import sys
import os

# Add the parent directory to the path so we can import our app
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db


def init_db():
    """
    Initialize the database by creating all tables.
    
    This is equivalent to running db.create_all() but wrapped
    in the proper application context.
    """
    app = create_app('development')
    
    with app.app_context():
        # Create instance folder if it doesn't exist
        instance_path = os.path.join(os.path.dirname(__file__), 'instance')
        os.makedirs(instance_path, exist_ok=True)
        
        # Create all database tables
        db.create_all()
        print("✓ Database tables created successfully!")
        print(f"  Database location: {app.config['SQLALCHEMY_DATABASE_URI']}")


def reset_db():
    """
    Reset the database by dropping all tables and recreating them.
    
    WARNING: This will delete all data! Only use in development.
    """
    app = create_app('development')
    
    with app.app_context():
        print("⚠ Dropping all tables...")
        db.drop_all()
        
        print("✓ Creating fresh tables...")
        db.create_all()
        
        print("✓ Database reset complete!")


def run_seed():
    """
    Run the seed script to populate the database.
    """
    # Import here to avoid circular imports
    from seed import seed_database
    
    app = create_app('development')
    
    with app.app_context():
        seed_database()


def show_help():
    """Display help message."""
    print("""
Database Migration Utility for CarParts Pro
============================================

Usage: python migrations.py <command>

Commands:
    init    - Initialize the database (create tables)
    reset   - Reset database (WARNING: deletes all data!)
    seed    - Seed the database with sample data
    help    - Show this help message

Examples:
    python migrations.py init      # First time setup
    python migrations.py reset     # Reset everything (dev only)
    python migrations.py seed      # Add sample data
    """)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        show_help()
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == 'init':
        init_db()
    elif command == 'reset':
        confirm = input("Are you sure you want to reset the database? This will delete ALL data! (yes/no): ")
        if confirm.lower() == 'yes':
            reset_db()
        else:
            print("Operation cancelled.")
    elif command == 'seed':
        run_seed()
    elif command == 'help':
        show_help()
    else:
        print(f"Unknown command: {command}")
        show_help()
        sys.exit(1)
