#!/usr/bin/env python3
"""
PawPortal Database Initialization Script

This script initializes the PawPortal database with the complete schema
and creates sample data for testing.

Usage:
    python init_database.py [--sample-data]
"""

import sys
import argparse
from database_config import DatabaseConfig

def initialize_database(include_sample_data=False):
    """Initialize the database schema"""
    print("=" * 60)
    print("PawPortal Database Initialization")
    print("=" * 60)
    
    db_config = DatabaseConfig()
    
    # Test connection
    print("\n1. Testing database connection...")
    if not db_config.test_connection():
        print("❌ Failed to connect to database")
        return False
    print("✓ Database connection successful")
    
    # Initialize schema
    print("\n2. Initializing database schema...")
    if not db_config.initialize_schema():
        print("❌ Failed to initialize schema")
        return False
    print("✓ Database schema initialized successfully")
    
    # Add sample data if requested
    if include_sample_data:
        print("\n3. Adding sample data...")
        if not add_sample_data(db_config):
            print("⚠ Warning: Some sample data could not be added")
        else:
            print("✓ Sample data added successfully")
    
    print("\n" + "=" * 60)
    print("Database initialization complete!")
    print("=" * 60)
    print("\nDefault Admin Credentials:")
    print("  Username: admin")
    print("  Password: admin123")
    print("\nPlease change the admin password after first login.")
    print("=" * 60)
    
    return True

def add_sample_data(db_config):
    """Add sample data for testing"""
    connection = db_config.get_connection()
    if not connection:
        return False
    
    try:
        cursor = connection.cursor()
        
        # Add sample users
        print("  - Adding sample users...")
        sample_users = [
            ('vet_john', 'password123', 'john.doe@pawportal.com', 'John', 'Doe', 'veterinarian'),
            ('handler_jane', 'password123', 'jane.smith@pawportal.com', 'Jane', 'Smith', 'animal_handler'),
            ('coord_mike', 'password123', 'mike.jones@pawportal.com', 'Mike', 'Jones', 'event_coordinator'),
            ('manager_sarah', 'password123', 'sarah.williams@pawportal.com', 'Sarah', 'Williams', 'facility_manager'),
        ]
        
        for username, password, email, first_name, last_name, role in sample_users:
            db_config.register_user(username, password, email, first_name, last_name, role)
        
        # Add sample species
        print("  - Adding sample species...")
        species_query = """
        INSERT INTO species (common_name, scientific_name, family, conservation_status, average_lifespan_years)
        VALUES 
        ('African Lion', 'Panthera leo', 'Felidae', 'vulnerable', 15),
        ('African Elephant', 'Loxodonta africana', 'Elephantidae', 'endangered', 60),
        ('Giant Panda', 'Ailuropoda melanoleuca', 'Ursidae', 'vulnerable', 20),
        ('Polar Bear', 'Ursus maritimus', 'Ursidae', 'vulnerable', 25),
        ('Red Panda', 'Ailurus fulgens', 'Ailuridae', 'endangered', 10)
        ON DUPLICATE KEY UPDATE common_name=common_name
        """
        cursor.execute(species_query)
        
        # Add sample enclosures
        print("  - Adding sample enclosures...")
        enclosure_query = """
        INSERT INTO enclosures (name, description, location, enclosure_type, capacity, 
                               status, temperature_min, temperature_max, humidity_min, humidity_max)
        VALUES 
        ('Lion Pride Rock', 'Large outdoor habitat for lions', 'North Wing', 'outdoor', 5, 
         'active', 20.0, 35.0, 30.0, 60.0),
        ('Elephant Sanctuary', 'Spacious area for elephants', 'East Wing', 'mixed', 3, 
         'active', 15.0, 30.0, 40.0, 70.0),
        ('Panda Pavilion', 'Indoor/outdoor habitat for pandas', 'West Wing', 'mixed', 2, 
         'active', 10.0, 25.0, 50.0, 80.0),
        ('Arctic Zone', 'Climate-controlled polar habitat', 'North Wing', 'indoor', 2, 
         'active', -10.0, 10.0, 40.0, 60.0)
        ON DUPLICATE KEY UPDATE name=name
        """
        cursor.execute(enclosure_query)
        
        connection.commit()
        print("✓ Sample data added")
        return True
        
    except Exception as e:
        print(f"❌ Error adding sample data: {e}")
        return False
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description='Initialize PawPortal database with schema and optional sample data'
    )
    parser.add_argument(
        '--sample-data',
        action='store_true',
        help='Include sample data for testing'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Force initialization (will drop existing data)'
    )
    
    args = parser.parse_args()
    
    if args.force:
        print("\n⚠ WARNING: Force mode will drop existing data!")
        response = input("Are you sure you want to continue? (yes/no): ")
        if response.lower() != 'yes':
            print("Initialization cancelled.")
            return
    
    success = initialize_database(include_sample_data=args.sample_data)
    
    if not success:
        print("\n❌ Database initialization failed!")
        sys.exit(1)
    
    sys.exit(0)

if __name__ == "__main__":
    main()

