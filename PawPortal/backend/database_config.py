import mysql.connector
from mysql.connector import Error
import os


class DatabaseConfig:
    """Database configuration and connection management for MySQL RDS"""
    
    def __init__(self):
        self.host = os.getenv("PAW_DB_HOST", "database-1.cqt6uc8yy3lm.us-east-1.rds.amazonaws.com")
        self.database = os.getenv("PAW_DB_NAME", "pawportal")  # Connect to pawportal database
        self.user = os.getenv("PAW_DB_USER", "admin")
        self.password = os.getenv("PAW_DB_PASS", "FwKZpJ8Eowjxuaam4R3q")
        self.port = int(os.getenv("PAW_DB_PORT", "3306"))
        # self.create_users_table()  # Ensure users table exists on init
        # self.create_animals_table()  # Ensure animals table exists on init
        # self.create_species_table()  # Ensure species table exists on init
        # self.create_enclosures_table()  # Ensure enclosures table exists on init
        
    def get_connection(self):
        """Create and return a database connection"""
        try:
            connection = mysql.connector.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
                port=self.port
            )
            return connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return None
    
    def test_connection(self):
        """Test the database connection"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                cursor.execute("SELECT VERSION()")
                version = cursor.fetchone()
                # Handle both tuple and dict (for test mocks)
                if isinstance(version, (tuple, list)) and len(version) > 0:
                    print(f"Connected to MySQL version: {version[0]}")
                elif isinstance(version, dict):
                    print(f"Connected to MySQL (mock)")
                else:
                    print(f"Connected to MySQL")
                return True
            except Error as e:
                print(f"Error testing connection: {e}")
                return False
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return False
    
    def initalize_tables(self):
        """Initialize core tables in the database"""
        print("Initializing core database tables...")
        self.create_users_table()
        self.create_species_table()
        self.create_enclosures_table()
        self.create_animals_table()
        print("All tables created successfully.")
    
    def create_users_table(self):
        """Create the pawportal database and users table if they don't exist"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                # First, create the pawportal database if it doesn't exist
                create_db_query = "CREATE DATABASE IF NOT EXISTS pawportal"
                cursor.execute(create_db_query)
                connection.commit()
                print("PawPortal database created/verified successfully")
                
                # Switch to the pawportal database
                cursor.execute("USE pawportal")
                
                # Create the users table
                create_table_query = """
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
                """
                cursor.execute(create_table_query)
                connection.commit()
                print("Users table created successfully")
                
                # Insert the admin user if it doesn't exist
                insert_admin_query = """
                INSERT IGNORE INTO users (username, password) 
                VALUES ('admin', 'FwKZpJ8Eowjxuaam4R3q')
                """
                cursor.execute(insert_admin_query)
                connection.commit()
                print("Admin user created successfully")
                
            except Error as e:
                print(f"Error creating database/table: {e}")
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
    
    def authenticate_user(self, username, password):
        """Authenticate user against the database. Returns (success, user_data)"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                # Switch to pawportal database
                cursor.execute("USE pawportal")
                
                # Try to query from the full users table with all fields
                query = """
                SELECT user_id, username, email, first_name, last_name, role, 
                       department, is_active, last_login
                FROM users 
                WHERE username = %s AND password_hash = %s AND is_active = TRUE
                """
                cursor.execute(query, (username, password))
                user = cursor.fetchone()
                
                if user:
                    # Update last_login timestamp
                    update_query = "UPDATE users SET last_login = NOW() WHERE user_id = %s"
                    cursor.execute(update_query, (user['user_id'],))
                    connection.commit()
                    
                    print(f"User authenticated: {user['username']} (ID: {user['user_id']}, Role: {user['role']})")
                    return True, user
                else:
                    # Try fallback to simple users table (for backward compatibility)
                    simple_query = "SELECT user_id, username FROM users WHERE username = %s AND password_hash = %s"
                    cursor.execute(simple_query, (username, password))
                    simple_user = cursor.fetchone()
                    if simple_user:
                        print(f"User authenticated (simple): {simple_user['username']}")
                        return True, {"user_id": simple_user['user_id'], "username": simple_user['username'], "role": "admin"}
                    
                    print("Authentication failed")
                    return False, None
                    
            except Error as e:
                print(f"Error authenticating user: {e}")
                return False, None
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return False, None

    def register_user(self, username, password, email=None, first_name=None, last_name=None, role="animal_handler"):
        """Register a new user with full details. Returns (success: bool, message: str)."""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                cursor.execute("USE pawportal")
                
                # Generate a unique identification key
                import uuid
                unique_id = str(uuid.uuid4())
                
                # Default email if not provided
                if not email:
                    email = f"{username}@pawportal.local"
                
                # Default names if not provided
                if not first_name:
                    first_name = username.capitalize()
                if not last_name:
                    last_name = "User"
                
                # Try to insert into the full users table
                insert_query = """
                INSERT INTO users (
                    username, email, password_hash, first_name, last_name, 
                    role, unique_identification_key, is_active
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE)
                """
                cursor.execute(insert_query, (
                    username, email, password, first_name, last_name, role, unique_id
                ))
                connection.commit()
                print(f"User registered: {username} (Role: {role})")
                return True, "created"
                
            except Error as e:
                # Duplicate entry for key 'username' or 'email' has errno 1062
                errno = getattr(e, 'errno', None)
                if errno == 1062 or "1062" in str(e):
                    if "username" in str(e).lower():
                        print(f"Registration failed - username exists: {username}")
                        return False, "username_exists"
                    elif "email" in str(e).lower():
                        print(f"Registration failed - email exists: {email}")
                        return False, "email_exists"
                    return False, "duplicate_entry"
                
                # Table doesn't exist - try creating simple version
                if "doesn't exist" in str(e).lower():
                    try:
                        cursor.execute(
                            """
                            CREATE TABLE IF NOT EXISTS users (
                                id INT AUTO_INCREMENT PRIMARY KEY,
                                username VARCHAR(50) UNIQUE NOT NULL,
                                password VARCHAR(255) NOT NULL,
                                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                            )
                            """
                        )
                        insert_query = "INSERT INTO users (username, password) VALUES (%s, %s)"
                        cursor.execute(insert_query, (username, password))
                        connection.commit()
                        print(f"User registered (simple): {username}")
                        return True, "created"
                    except Error as e2:
                        print(f"Error creating simple user: {e2}")
                        return False, "error"
                
                print(f"Error registering user: {e}")
                return False, "error"
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return False, "connection_failed"


    def populate_animal_table(self):
        """Populate the animals table"""

        animals = [
            ("Leo", 1, 1, "RFID001", "M", "2017-05-12", 8, "2018-07-01", "Wildlife Rescue", 190.0, "kg", "Very social", "Weekly dental check"),
        ("Ellie", 2, 2, "RFID002", "F", "2001-03-21", 24, "2003-05-10", "Animal Sanctuary", 2700.0, "kg", "Calm behavior", "Monitor tusk condition"),
        ("Kiki", 3, 3, "RFID003", "F", "2019-09-01", 6, "2020-01-14", "Zoo Exchange", 85.0, "kg", "Energetic", "Avoid cold exposure"),
        ("Benny", 1, 1, "RFID004", "M", "2012-08-15", 12, "2014-06-11", "Wildlife Transfer", 45.0, "kg", "Social", "Monitor stress levels"),
        ("Rina", 2, 2, "RFID005", "F", "2010-07-08", 15, "2012-09-30", "Wildlife Reserve", 2200.0, "kg", "Gentle", "Monitor eyesight"),
        ("Tara", 1, 1, "RFID006", "F", "2016-03-05", 9, "2017-05-14", "Private Rescue", 140.0, "kg", "Aggressive when hungry", "Special feeding schedule"),
        ("Milo", 3, 3, "RFID007", "M", "2021-02-18", 4, "2021-06-20", "Zoo Birth", 1.2, "kg", "Playful", "Ensure group feeding")
        ]

        # Establish connection
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                cursor.execute("USE pawportal") # Switch to pawportal database

                insert_query = """
                INSERT INTO animals (
                    name, species_id, enclosure_id, rfid_tag, gender,
                    date_of_birth, estimated_age_years, acquisition_date, acquisition_source,
                    current_weight, weight_unit, behavioral_notes, special_care_instructions
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                cursor.executemany(insert_query, animals)
                connection.commit()
                print("Animals table populated successfully.")
            except Error as e:
                print(f"Error populating animals table: {e}")
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()

    def create_animals_table(self):
        """ Create the animal data table in the pawportal database"""
        connection = self.get_connection()
        if connection: #successful connection
            try:
                # Create a cursor object
                cursor = connection.cursor()
                cursor.execute("USE pawportal") # Go to the pawportal database

                create_animal_table_query = """
                CREATE TABLE IF NOT EXISTS animals (
                    animal_id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    species_id INT,
                    enclosure_id INT,
                    rfid_tag VARCHAR(50) UNIQUE,
                    gender ENUM('M', 'F', 'U') default 'U',
                    date_of_birth DATE,
                    estimated_age_years INT,
                    acquisition_date DATE,
                    acquisition_source VARCHAR(100),
                    current_weight DECIMAL(6,1),
                    weight_unit VARCHAR(10) DEFAULT 'kg',
                    behavioral_notes TEXT,
                    special_care_instructions TEXT,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (species_id) REFERENCES species(species_id),
                    FOREIGN KEY (enclosure_id) REFERENCES enclosures(enclosure_id)
                )
                """
                cursor.execute(create_animal_table_query)
                connection.commit()
                print("Animals table created successfully")

                # Insert the data here
                self.populate_animal_table()

            except Error as e:
                print(f"Error creating animals table: {e}")
            finally:
                # If it is still connected, close the cursor and connection
                if connection.is_connected():
                    cursor.close()
                    connection.close()
    

    def create_species_table(self):
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                cursor.execute("USE pawportal")

                create_table = """
                CREATE TABLE IF NOT EXISTS species (
                    species_id INT AUTO_INCREMENT PRIMARY KEY,
                    common_name VARCHAR(100) NOT NULL,
                    scientific_name VARCHAR(100),
                    family VARCHAR(100),
                    conservation_status ENUM(
                        'least_concern', 'near_threatened', 'vulnerable',
                        'endangered', 'critically_endangered',
                        'extinct_in_wild', 'extinct', 'data_deficient'
                    ) DEFAULT 'data_deficient',
                    average_lifespan_years INT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )    
                """
                cursor.execute(create_table)
                connection.commit()
                print("Species table created successfully")

                # Populate species with rich data
                species_data = [
                    ("Lion", "Panthera leo", "Felidae", "vulnerable", 14),
                    ("Elephant", "Loxodonta africana", "Elephantidae", "endangered", 60),
                    ("Kangaroo", "Macropus rufus", "Macropodidae", "least_concern", 20),
                    ("Baboon", "Papio anubis", "Cercopithecidae", "least_concern", 30),
                    ("Rhinoceros", "Ceratotherium simum", "Rhinocerotidae", "near_threatened", 40),
                    ("Tiger", "Panthera tigris", "Felidae", "endangered", 15),
                    ("Meerkat", "Suricata suricatta", "Herpestidae", "least_concern", 12),
                    ("Giraffe", "Giraffa camelopardalis", "Giraffidae", "vulnerable", 25),
                    ("Zebra", "Equus quagga", "Equidae", "near_threatened", 20),
                    ("Penguin", "Aptenodytes forsteri", "Spheniscidae", "near_threatened", 20)
                ]

                insert_query = """
                INSERT INTO species (common_name, scientific_name, family, conservation_status, average_lifespan_years)
                VALUES (%s, %s, %s, %s, %s)
                """
                cursor.executemany(insert_query, species_data)
                connection.commit()
            except Error as e:
                print("Error creating species table: {e}")
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()

    def create_enclosures_table(self):
        """Create the enclosures table and populate with data."""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                cursor.execute("USE pawportal")

                create_table_query = """
                CREATE TABLE IF NOT EXISTS enclosures (
                    enclosure_id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    description TEXT,
                    location VARCHAR(100),
                    enclosure_type VARCHAR(50),
                    capacity INT DEFAULT 0,
                    status ENUM('active','maintenance','closed') DEFAULT 'active',
                    temperature_min DECIMAL(5,2),
                    temperature_max DECIMAL(5,2),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
                """
                cursor.execute(create_table_query)
                connection.commit()
                print("Enclosures table created successfully")

                # Check if table already populated
                cursor.execute("SELECT COUNT(*) FROM enclosures")
                count = cursor.fetchone()[0]
                if count > 0:
                    print(f"Enclosures table already has {count} entries — skipping population.")
                    return

                # Populate enclosures with data
                enclosure_data = [
                    ("Savannah Exhibit", "Expansive open area with warm grasslands ideal for lions.", "Zone A", "Outdoor", 5, "active", 24.0, 38.0),
                    ("Jungle Yard", "Dense tropical environment suitable for elephants and tropical birds.", "Zone B", "Outdoor", 4, "active", 22.0, 35.0),
                    ("Outback Habitat", "Dry and open terrain resembling the Australian outback.", "Zone C", "Outdoor", 6, "active", 18.0, 32.0),
                    ("Cliff Habitat", "Rocky, elevated terrain perfect for baboons.", "Zone D", "Outdoor", 10, "active", 20.0, 30.0),
                    ("Grasslands", "Large plain enclosure for rhinos and grazing herbivores.", "Zone E", "Outdoor", 3, "active", 22.0, 34.0),
                    ("Forest Habitat", "Shaded forest enclosure for tigers and leopards.", "Zone F", "Outdoor", 2, "active", 20.0, 30.0),
                    ("Desert Dome", "Enclosed warm environment for meerkats and reptiles.", "Zone G", "Indoor", 12, "active", 25.0, 40.0),
                    ("Aviary Oasis", "Large enclosed dome for tropical birds and small mammals.", "Zone H", "Indoor", 50, "active", 23.0, 36.0),
                    ("Arctic Zone", "Cold, climate-controlled area for penguins and arctic animals.", "Zone I", "Indoor", 15, "active", -5.0, 10.0),
                    ("Veterinary Quarters", "Special area for animal recovery and quarantine.", "Zone J", "Indoor", 8, "maintenance", 20.0, 25.0)
                ]

                insert_query = """
                INSERT INTO enclosures (name, description, location, enclosure_type, capacity, status, temperature_min, temperature_max)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
                cursor.executemany(insert_query, enclosure_data)
                connection.commit()
                print(f"🏡 Inserted {cursor.rowcount} enclosures successfully.")

            except Error as e:
                print(f"Error creating enclosures table: {e}")
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()

    
if __name__ == "__main__":
    print("🐍 Starting PawPortal database setup test...\n")

    # Import the class and initialize
    db = DatabaseConfig()

    # Test connection
    print("\n🔌 Testing database connection...")
    if db.test_connection():
        print("✅ Database connection successful.")
    else:
        print("❌ Database connection failed.")
        exit()

    # Create and populate core tables
    print("\n🧱 Creating core tables...")
    db.create_species_table()
    db.create_enclosures_table()
    db.create_animals_table()

    # Debugging: show created tables
    connection = db.get_connection()
    if connection:
        try:
            cursor = connection.cursor()
            cursor.execute("USE pawportal")

            print("\n📦 Tables currently in pawportal:")
            cursor.execute("SHOW TABLES")
            for (table_name,) in cursor.fetchall():
                print(f"   - {table_name}")

            # Print animals table structure
            print("\n📋 Structure of 'animals' table:")
            cursor.execute("DESCRIBE animals")
            for col in cursor.fetchall():
                print(col)

            # Print inserted animal data
            print("\n🐾 Contents of 'animals' table:")
            cursor.execute("SELECT * FROM animals")
            rows = cursor.fetchall()
            for row in rows:
                print(row)

        except Exception as e:
            print(f"❌ Error during debug inspection: {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

    print("\n✅ Test complete. Database setup and population verified.")
