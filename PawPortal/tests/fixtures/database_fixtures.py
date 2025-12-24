"""
Database test fixtures and mock data
"""
import pytest
from unittest.mock import Mock, MagicMock
from mysql.connector import Error


@pytest.fixture
def mock_connection():
    """Mock MySQL connection object"""
    mock_conn = Mock()
    mock_conn.is_connected.return_value = True
    mock_conn.cursor.return_value = Mock()
    return mock_conn


@pytest.fixture
def mock_cursor():
    """Mock MySQL cursor object"""
    mock_cursor = Mock()
    mock_cursor.fetchone.return_value = (1, "admin")
    mock_cursor.fetchall.return_value = [(1, "admin")]
    return mock_cursor


@pytest.fixture
def mock_database_config():
    """Mock DatabaseConfig with test settings"""
    from backend.database_config import DatabaseConfig
    
    config = DatabaseConfig()
    config.host = "test-host"
    config.database = "test_db"
    config.user = "test_user"
    config.password = "test_password"
    config.port = 3306
    
    return config


@pytest.fixture
def sample_user_data():
    """Sample user data for testing"""
    return {
        "username": "admin",
        "password": "FwKZpJ8Eowjxuaam4R3q",
        "id": 1
    }


@pytest.fixture
def mock_mysql_error():
    """Mock MySQL error for testing error handling"""
    return Error("2003", "Can't connect to MySQL server")


@pytest.fixture
def mock_successful_connection():
    """Mock successful database connection"""
    mock_conn = Mock()
    mock_conn.is_connected.return_value = True
    mock_cursor = Mock()
    mock_cursor.fetchone.return_value = (1, "admin")
    mock_conn.cursor.return_value = mock_cursor
    return mock_conn, mock_cursor


@pytest.fixture
def mock_failed_connection():
    """Mock failed database connection"""
    mock_conn = None
    return mock_conn
