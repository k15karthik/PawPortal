"""
Pytest configuration and shared fixtures
"""
import pytest
import os
import sys
from unittest.mock import Mock, patch

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def test_config():
    """Test configuration settings"""
    return {
        "test_host": "test-host",
        "test_database": "test_db",
        "test_user": "test_user",
        "test_password": "test_password",
        "test_port": 3306
    }


@pytest.fixture
def mock_kivy_app():
    """Mock Kivy app for testing"""
    with patch('kivy.app.App.get_running_app') as mock_get_app:
        mock_app = Mock()
        mock_app.curr_user = ""
        mock_get_app.return_value = mock_app
        yield mock_app


@pytest.fixture
def mock_database_connection():
    """Mock database connection for testing"""
    mock_conn = Mock()
    mock_conn.is_connected.return_value = True
    mock_cursor = Mock()
    mock_cursor.fetchone.return_value = (1, "admin")
    mock_conn.cursor.return_value = mock_cursor
    return mock_conn, mock_cursor


@pytest.fixture(autouse=True)
def setup_test_environment():
    """Setup test environment before each test"""
    # Skip Kivy mocking for now since Kivy is not installed in test environment
    # Tests will mock Kivy components individually as needed
    yield


@pytest.fixture
def sample_credentials():
    """Sample login credentials for testing"""
    return {
        "valid": {
            "username": "admin",
            "password": "FwKZpJ8Eowjxuaam4R3q"
        },
        "invalid": {
            "username": "invalid_user",
            "password": "wrong_password"
        }
    }


@pytest.fixture
def mock_mysql_connector():
    """Mock mysql.connector module"""
    with patch('mysql.connector.connect') as mock_connect:
        yield mock_connect


# Test markers configuration
def pytest_configure(config):
    """Configure pytest markers"""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "database: mark test as requiring database connection"
    )
