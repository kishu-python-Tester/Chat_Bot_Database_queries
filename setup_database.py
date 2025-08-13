#!/usr/bin/env python3
"""
Database Setup Script
Creates sample tables and populates them with data for testing
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.database import DatabaseManager
from database.models import Base, User, Category, Product, Order, OrderItem
from database.sample_data import SampleDataGenerator

def setup_database():
    """Setup the database with sample tables and data"""
    print("🚀 Setting up database with sample data...")
    
    try:
        # Initialize database manager
        db_manager = DatabaseManager()
        
        # Create tables
        print("📋 Creating tables...")
        db_manager.create_tables()
        
        # Generate sample data
        print("📊 Generating sample data...")
        
        # Get session and populate data
        session = db_manager.get_session()
        try:
            sample_generator = SampleDataGenerator(session)
            sample_generator.generate_all_sample_data()
            session.commit()
            print("✅ Sample data populated successfully!")
        except Exception as e:
            session.rollback()
            print(f"❌ Error populating sample data: {e}")
        finally:
            db_manager.close_session(session)
        
        # Show database info
        print("\n📊 Database Information:")
        db_info = db_manager.get_database_info()
        
        if "error" not in db_info:
            print(f"Database Type: {db_info['database_type'].upper()}")
            print(f"Tables Created: {len(db_info['tables'])}")
            
            for table in db_info["tables"]:
                count = db_manager.get_table_count(table)
                print(f"  • {table}: {count} records")
                
                if "schemas" in db_info and table in db_info["schemas"]:
                    columns = db_info["schemas"][table]
                    print(f"    Columns: {', '.join([col[0] for col in columns])}")
        else:
            print(f"Error getting database info: {db_info['error']}")
        
        print("\n🎉 Database setup complete! You can now run the chatbot.")
        print("Run: python3 main.py")
        
    except Exception as e:
        print(f"❌ Error setting up database: {e}")
        return False
    
    return True

if __name__ == "__main__":
    setup_database() 