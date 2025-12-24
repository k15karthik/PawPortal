"""
Unit tests for DatabaseConfig class
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from mysql.connector import Error
from backend.database_config import DatabaseConfig


class TestDatabaseConfig:
    """Test cases for DatabaseConfig class"""
    
    def test_init(self):
        """Test DatabaseConfig initialization"""
        config = DatabaseConfig()
        
        assert config.host == "database-1.cqt6uc8yy3lm.us-east-1.rds.amazonaws.com"
        assert config.database == "pawportal"
        assert config.user == "admin"
        assert config.password == "FwKZpJ8Eowjxuaam4R3q"
        assert config.port == 3306
    
    @patch('backend.database_config.mysql.connector.connect')
    def test_get_connection_success(self, mock_connect):
        """Test successful database connection"""
        mock_connection = Mock()
        mock_connect.return_value = mock_connection
        
        config = DatabaseConfig()
        connection = config.get_connection()
        
        assert connection == mock_connection
        mock_connect.assert_called_once_with(
            host=config.host,
            database=config.database,
            user=config.user,
            password=config.password,
            port=config.port
        )
    
    @patch('backend.database_config.mysql.connector.connect')
    def test_get_connection_failure(self, mock_connect):
        """Test failed database connection"""
        mock_connect.side_effect = Error("2003", "Connection failed")
        
        config = DatabaseConfig()
        connection = config.get_connection()
        
        assert connection is None
    
    @patch('backend.database_config.mysql.connector.connect')
    def test_test_connection_success(self, mock_connect):
        """Test successful connection test"""
        mock_connection = Mock()
        mock_connection.is_connected.return_value = True
        mock_cursor = Mock()
        mock_cursor.fetchone.return_value = ("8.0.35",)
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        config = DatabaseConfig()
        result = config.test_connection()
        
        assert result is True
        mock_cursor.execute.assert_called_once_with("SELECT VERSION()")
        mock_cursor.close.assert_called_once()
        mock_connection.close.assert_called_once()
    
    @patch('backend.database_config.mysql.connector.connect')
    def test_test_connection_failure(self, mock_connect):
        """Test failed connection test"""
        mock_connect.side_effect = Error("2003", "Connection failed")
        
        config = DatabaseConfig()
        result = config.test_connection()
        
        assert result is False
    
    @patch('backend.database_config.mysql.connector.connect')
    def test_create_users_table_success(self, mock_connect):
        """Test successful table creation"""
        mock_connection = Mock()
        mock_connection.is_connected.return_value = True
        mock_cursor = Mock()
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        config = DatabaseConfig()
        config.create_users_table()
        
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
        
        mock_connection.commit.assert_called()
        mock_cursor.close.assert_called_once()
        mock_connection.close.assert_called_once()
    
    @patch('backend.database_config.mysql.connector.connect')
    def test_create_users_table_failure(self, mock_connect):
        """Test table creation failure"""
        mock_connect.side_effect = Error("2003", "Connection failed")
        
        config = DatabaseConfig()
        config.create_users_table()
        
        # Should not raise exception, just fail silently
        mock_connect.assert_called_once()
    
    @patch('backend.database_config.mysql.connector.connect')
    def test_authenticate_user_success(self, mock_connect):
        """Test successful user authentication"""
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
        
        config = DatabaseConfig()
        success, user_data = config.authenticate_user("admin", "FwKZpJ8Eowjxuaam4R3q")
        
        assert success is True
        assert user_data['username'] == "admin"
        mock_cursor.execute.assert_any_call("USE pawportal")
        mock_cursor.close.assert_called_once()
        mock_connection.close.assert_called_once()
    
    @patch('backend.database_config.mysql.connector.connect')
    def test_authenticate_user_invalid_credentials(self, mock_connect):
        """Test authentication with invalid credentials"""
        mock_connection = Mock()
        mock_connection.is_connected.return_value = True
        mock_cursor = Mock()
        mock_cursor.fetchone.return_value = None  # No user found
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        config = DatabaseConfig()
        success, username = config.authenticate_user("invalid", "password")
        
        assert success is False
        assert username is None
        mock_cursor.close.assert_called_once()
        mock_connection.close.assert_called_once()
    
    @patch('backend.database_config.mysql.connector.connect')
    def test_authenticate_user_connection_failure(self, mock_connect):
        """Test authentication with connection failure"""
        mock_connect.side_effect = Error("2003", "Connection failed")
        
        config = DatabaseConfig()
        success, username = config.authenticate_user("admin", "password")
        
        assert success is False
        assert username is None
    
    @patch('database_config.mysql.connector.connect')
    def test_authenticate_user_database_error(self, mock_connect):
        """Test authentication with database error"""
        mock_connection = Mock()
        mock_connection.is_connected.return_value = True
        mock_cursor = Mock()
        mock_cursor.execute.side_effect = Error("1146", "Table doesn't exist")
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        config = DatabaseConfig()
        success, username = config.authenticate_user("admin", "password")
        
        assert success is False
        assert username is None
        mock_cursor.close.assert_called_once()
        mock_connection.close.assert_called_once()
