"""
Integration tests for login functionality - focusing on database integration
"""
import pytest
from unittest.mock import Mock, patch
from backend.database_config import DatabaseConfig


class TestLoginIntegration:
    """Integration tests for login functionality"""
    
    @pytest.mark.integration
    @patch('backend.database_config.mysql.connector.connect')
    def test_database_connection_and_authentication_success(self, mock_connect):
        """Test complete database connection and authentication flow"""
        # Setup database mock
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
        
        # Test database configuration
        db_config = DatabaseConfig()
        assert db_config.test_connection() is True
        
        # Test authentication
        success, user_data = db_config.authenticate_user("admin", "FwKZpJ8Eowjxuaam4R3q")
        assert success is True
        assert user_data['username'] == "admin"
        
        # Verify database operations were called
        mock_cursor.execute.assert_called()
        # Note: commit() is called to update last_login
    
    @pytest.mark.integration
    @patch('backend.database_config.mysql.connector.connect')
    def test_database_authentication_failure(self, mock_connect):
        """Test authentication failure with invalid credentials"""
        # Setup database mock
        mock_connection = Mock()
        mock_connection.is_connected.return_value = True
        mock_cursor = Mock()
        mock_cursor.fetchone.return_value = None  # No user found
        mock_connection.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_connection
        
        # Test authentication failure
        db_config = DatabaseConfig()
        success, username = db_config.authenticate_user("invalid", "password")
        assert success is False
        assert username is None
        
        # Verify database query was executed
        mock_cursor.execute.assert_called()
    
    @pytest.mark.integration
    @patch('backend.database_config.mysql.connector.connect')
    def test_database_setup_and_authentication(self, mock_connect):
        """Test database setup and authentication integration"""
        # Setup database mock
        mock_connection = Mock()
        mock_connection.is_connected.return_value = True
        mock_cursor = Mock()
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
        
        # Test database setup
        db_config = DatabaseConfig()
        db_config.create_users_table()
        
        # Verify database operations
        mock_cursor.execute.assert_any_call("CREATE DATABASE IF NOT EXISTS pawportal")
        mock_cursor.execute.assert_any_call("USE pawportal")
        
        # Test authentication after setup
        success, user_data = db_config.authenticate_user("admin", "FwKZpJ8Eowjxuaam4R3q")
        assert success is True
        assert user_data['username'] == "admin"
    
    @pytest.mark.integration
    @patch('backend.database_config.mysql.connector.connect')
    def test_error_handling_integration(self, mock_connect):
        """Test error handling across database components"""
        from mysql.connector import Error
        
        # Setup database connection failure with proper MySQL Error
        mock_connect.side_effect = Error("Connection failed")
        
        # Test database configuration error handling
        db_config = DatabaseConfig()
        
        # Test connection test error handling
        assert db_config.test_connection() is False
        
        # Test authentication error handling
        success, username = db_config.authenticate_user("admin", "password")
        assert success is False
        assert username is None
    
    @pytest.mark.integration
    @patch('database_config.mysql.connector.connect')
    def test_database_operations_integration(self, mock_connect):
        """Test all database operations work together"""
        # Setup database mock
        mock_connection = Mock()
        mock_connection.is_connected.return_value = True
        mock_cursor = Mock()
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
        
        # Test connection
        assert db_config.test_connection() is True
        
        # Test database creation
        db_config.create_users_table()
        
        # Test authentication
        success, user_data = db_config.authenticate_user("admin", "FwKZpJ8Eowjxuaam4R3q")
        assert success is True
        assert user_data['username'] == "admin"
        
        # Verify all operations were called
        assert mock_cursor.execute.call_count >= 3  # Multiple SQL operations
        mock_connection.commit.assert_called()
        mock_cursor.close.assert_called()
        mock_connection.close.assert_called()
