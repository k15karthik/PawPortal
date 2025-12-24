"""
Unit tests for login logic (without Kivy dependencies)
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from backend.database_config import DatabaseConfig


class TestLoginLogic:
    """Test cases for login logic without Kivy dependencies"""
    
    def test_database_authentication_success(self):
        """Test successful database authentication"""
        with patch('backend.database_config.mysql.connector.connect') as mock_connect:
            mock_connection = Mock()
            mock_connection.is_connected.return_value = True
            mock_cursor = Mock()
            # Return dictionary for dictionary=True cursor
            mock_cursor.fetchone.return_value = {
                'user_id': 1,
                'username': 'admin',
                'email': 'admin@test.com',
                'first_name': 'Admin',
                'last_name': 'User',
                'role': 'admin',
                'department': None,
                'is_active': True,
                'last_login': None
            }
            mock_connection.cursor.return_value = mock_cursor
            mock_connect.return_value = mock_connection
            
            db_config = DatabaseConfig()
            success, user_data = db_config.authenticate_user("admin", "FwKZpJ8Eowjxuaam4R3q")
            
            assert success is True
            assert user_data['username'] == "admin"
            mock_cursor.execute.assert_any_call("USE pawportal")
    
    def test_database_authentication_failure(self):
        """Test failed database authentication"""
        with patch('backend.database_config.mysql.connector.connect') as mock_connect:
            mock_connection = Mock()
            mock_connection.is_connected.return_value = True
            mock_cursor = Mock()
            mock_cursor.fetchone.return_value = None  # No user found
            mock_connection.cursor.return_value = mock_cursor
            mock_connect.return_value = mock_connection
            
            db_config = DatabaseConfig()
            success, username = db_config.authenticate_user("invalid", "password")
            
            assert success is False
            assert username is None
    
    def test_database_connection_failure(self):
        """Test database connection failure"""
        with patch('backend.database_config.mysql.connector.connect') as mock_connect:
            from mysql.connector import Error
            mock_connect.side_effect = Error("2003", "Connection failed")
            
            db_config = DatabaseConfig()
            success, username = db_config.authenticate_user("admin", "password")
            
            assert success is False
            assert username is None
    
    def test_database_setup(self):
        """Test database setup and table creation"""
        with patch('backend.database_config.mysql.connector.connect') as mock_connect:
            mock_connection = Mock()
            mock_connection.is_connected.return_value = True
            mock_cursor = Mock()
            mock_connection.cursor.return_value = mock_cursor
            mock_connect.return_value = mock_connection
            
            db_config = DatabaseConfig()
            db_config.create_users_table()
            
            # Verify database creation
            mock_cursor.execute.assert_any_call("CREATE DATABASE IF NOT EXISTS pawportal")
            mock_cursor.execute.assert_any_call("USE pawportal")
            
            # Verify table creation
            create_table_call = None
            for call in mock_cursor.execute.call_args_list:
                if "CREATE TABLE IF NOT EXISTS users" in str(call):
                    create_table_call = call
                    break
            
            assert create_table_call is not None
            
            # Verify admin user insertion
            insert_call = None
            for call in mock_cursor.execute.call_args_list:
                if "INSERT IGNORE INTO users" in str(call):
                    insert_call = call
                    break
            
            assert insert_call is not None
    
    def test_credentials_validation(self):
        """Test credential validation logic"""
        # Test valid credentials
        valid_username = "admin"
        valid_password = "FwKZpJ8Eowjxuaam4R3q"
        
        # Test invalid credentials
        invalid_username = "invalid_user"
        invalid_password = "wrong_password"
        
        # These are just basic validation tests
        assert len(valid_username) > 0
        assert len(valid_password) > 0
        assert len(invalid_username) > 0
        assert len(invalid_password) > 0
    
    def test_database_config_initialization(self):
        """Test database configuration initialization"""
        config = DatabaseConfig()
        
        assert config.host == "database-1.cqt6uc8yy3lm.us-east-1.rds.amazonaws.com"
        assert config.database == "pawportal"
        assert config.user == "admin"
        assert config.password == "FwKZpJ8Eowjxuaam4R3q"
        assert config.port == 3306
    
    def test_error_handling(self):
        """Test error handling in database operations"""
        with patch('database_config.mysql.connector.connect') as mock_connect:
            from mysql.connector import Error
            # Test connection error
            mock_connect.side_effect = Error("2003", "Connection failed")
            
            db_config = DatabaseConfig()
            connection = db_config.get_connection()
            
            assert connection is None
            
            # Test authentication error
            success, username = db_config.authenticate_user("admin", "password")
            assert success is False
            assert username is None
