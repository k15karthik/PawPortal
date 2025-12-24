import mysql.connector
from mysql.connector import Error
import os
import hashlib

class DatabaseConfig:
    """Database configuration and connection management for MySQL RDS"""
    
    def __init__(self):
        self.host = os.getenv("PAW_DB_HOST", "database-1.cqt6uc8yy3lm.us-east-1.rds.amazonaws.com")
        self.database = os.getenv("PAW_DB_NAME", "pawportal")
        self.user = os.getenv("PAW_DB_USER", "admin")
        self.password = os.getenv("PAW_DB_PASS", "FwKZpJ8Eowjxuaam4R3q")
        self.port = int(os.getenv("PAW_DB_PORT", "3306"))
        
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
                print(f"Connected to MySQL version: {version[0]}")
                return True
            except Error as e:
                print(f"Error testing connection: {e}")
                return False
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return False
    
    def initialize_schema(self):
        """Initialize the complete PawPortal database schema"""
        try:
            # Read the schema file
            schema_file = os.path.join(os.path.dirname(__file__), 'database_schema.sql')
            if not os.path.exists(schema_file):
                print(f"Schema file not found: {schema_file}")
                return False
                
            with open(schema_file, 'r') as f:
                schema_sql = f.read()
            
            # Connect without database first to create it
            connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                port=self.port
            )
            
            if connection:
                cursor = connection.cursor()
                
                # Create database if it doesn't exist
                cursor.execute("CREATE DATABASE IF NOT EXISTS pawportal")
                print("PawPortal database created/verified successfully")
                
                cursor.close()
                connection.close()
                
                # Now connect to the pawportal database
                connection = self.get_connection()
                cursor = connection.cursor()
                
                # Execute schema (split by delimiter and execute each statement)
                statements = schema_sql.split(';')
                for statement in statements:
                    statement = statement.strip()
                    if statement and not statement.startswith('--'):
                        try:
                            cursor.execute(statement)
                        except Error as e:
                            # Ignore "already exists" errors
                            if 'already exists' not in str(e).lower():
                                print(f"Error executing statement: {e}")
                
                connection.commit()
                print("Database schema initialized successfully")
                
                # Create default admin user
                self._create_default_admin(cursor, connection)
                
                cursor.close()
                connection.close()
                return True
                
        except Error as e:
            print(f"Error initializing schema: {e}")
            return False
    
    def _create_default_admin(self, cursor, connection):
        """Create default admin user if not exists"""
        try:
            # Generate unique ID
            import uuid
            unique_id = str(uuid.uuid4())
            
            # Hash the password
            password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
            
            insert_query = """
            INSERT INTO users (username, email, password_hash, first_name, last_name, 
                             role, unique_identification_key, is_active)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE username=username
            """
            cursor.execute(insert_query, (
                'admin', 
                'admin@pawportal.com', 
                password_hash,
                'Admin',
                'User',
                'admin',
                unique_id,
                True
            ))
            connection.commit()
            print("Default admin user created successfully")
        except Error as e:
            print(f"Note: {e}")
    
    def create_users_table(self):
        """Legacy method - now uses initialize_schema"""
        return self.initialize_schema()
    
    def authenticate_user(self, username, password):
        """Authenticate user against the database using new schema"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                
                # Hash the password
                password_hash = hashlib.sha256(password.encode()).hexdigest()
                
                query = """
                SELECT user_id, username, email, first_name, last_name, role, is_active 
                FROM users 
                WHERE username = %s AND password_hash = %s AND is_active = TRUE
                """
                cursor.execute(query, (username, password_hash))
                user = cursor.fetchone()
                
                if user:
                    # Update last login
                    update_query = "UPDATE users SET last_login = NOW() WHERE user_id = %s"
                    cursor.execute(update_query, (user['user_id'],))
                    connection.commit()
                    
                    print(f"User authenticated: {user['username']} (Role: {user['role']})")
                    return True, user
                else:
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

    def register_user(self, username, password, email=None, first_name=None, last_name=None, role='animal_handler'):
        """Register a new user using new schema. Returns (success: bool, message: str)."""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                # Generate unique ID
                import uuid
                unique_id = str(uuid.uuid4())
                
                # Hash the password
                password_hash = hashlib.sha256(password.encode()).hexdigest()
                
                # Set default values
                if not email:
                    email = f"{username}@pawportal.com"
                if not first_name:
                    first_name = username
                if not last_name:
                    last_name = "User"

                insert_query = """
                INSERT INTO users (username, email, password_hash, first_name, last_name, 
                                 role, unique_identification_key, is_active)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(insert_query, (
                    username, 
                    email, 
                    password_hash,
                    first_name,
                    last_name,
                    role,
                    unique_id,
                    True
                ))
                connection.commit()
                print(f"User registered: {username}")
                return True, "created"
            except Error as e:
                # Duplicate entry for key 'username' has errno 1062
                errno = getattr(e, 'errno', None)
                if errno == 1062 or "1062" in str(e):
                    print(f"Registration failed - username exists: {username}")
                    return False, "username_exists"
                print(f"Error registering user: {e}")
                return False, "error"
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return False, "connection_failed"
    
    def get_user_by_id(self, user_id):
        """Get user information by user_id"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                query = """
                SELECT user_id, username, email, first_name, last_name, role, 
                       phone_number, department, is_active, last_login, created_at
                FROM users 
                WHERE user_id = %s
                """
                cursor.execute(query, (user_id,))
                user = cursor.fetchone()
                return user
            except Error as e:
                print(f"Error fetching user: {e}")
                return None
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return None
    
    def get_user_by_username(self, username):
        """Get user information by username"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                query = """
                SELECT user_id, username, email, first_name, last_name, role, 
                       phone_number, department, is_active, last_login, created_at
                FROM users 
                WHERE username = %s
                """
                cursor.execute(query, (username,))
                user = cursor.fetchone()
                return user
            except Error as e:
                print(f"Error fetching user: {e}")
                return None
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return None
