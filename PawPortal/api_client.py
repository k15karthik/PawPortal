"""
API Client for PawPortal Kivy Application
Provides easy-to-use methods for interacting with the FastAPI backend
"""
import os
import requests
from typing import Optional, Dict, List, Any


class APIClient:
    """Client for making requests to PawPortal FastAPI backend"""
    
    def __init__(self, base_url: str = None, token: str = None):
        """
        Initialize API client
        
        Args:
            base_url: Base URL of API server (e.g., http://34.225.66.230)
            token: Authentication token
        """
        self.base_url = base_url or os.getenv("PAW_API_BASE", "http://34.225.66.230")
        self.token = token
        self.timeout = 10  # seconds
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers with authentication"""
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Optional[Dict]:
        """
        Make HTTP request to API
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (e.g., '/api/animals')
            **kwargs: Additional arguments for requests
            
        Returns:
            Response data as dict, or None on error
        """
        url = f"{self.base_url.rstrip('/')}{endpoint}"
        headers = self._get_headers()
        
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                timeout=kwargs.pop('timeout', self.timeout),
                **kwargs
            )
            
            if response.status_code >= 200 and response.status_code < 300:
                return response.json()
            else:
                print(f"API Error: {response.status_code} - {response.text}")
                return None
                
        except requests.RequestException as e:
            print(f"Network Error: {e}")
            return None
    
    # ============================================
    # AUTHENTICATION
    # ============================================
    
    def login(self, username: str, password: str) -> Optional[Dict]:
        """Login and get token"""
        return self._make_request(
            "POST",
            "/api/auth/login",
            json={"username": username, "password": password}
        )
    
    def register(self, username: str, password: str, email: str = None,
                first_name: str = None, last_name: str = None, role: str = "animal_handler") -> Optional[Dict]:
        """Register new user"""
        data = {
            "username": username,
            "password": password,
            "role": role
        }
        if email:
            data["email"] = email
        if first_name:
            data["first_name"] = first_name
        if last_name:
            data["last_name"] = last_name
            
        return self._make_request("POST", "/api/auth/register", json=data)
    
    def logout(self) -> Optional[Dict]:
        """Logout"""
        return self._make_request("POST", "/api/auth/logout")
    
    def get_current_user(self) -> Optional[Dict]:
        """Get current user info"""
        return self._make_request("GET", "/api/auth/me")
    
    # ============================================
    # ANIMALS
    # ============================================
    
    def get_animals(self, limit: int = 100, offset: int = 0) -> Optional[List[Dict]]:
        """Get list of animals"""
        return self._make_request(
            "GET",
            "/api/animals",
            params={"limit": limit, "offset": offset}
        )
    
    def get_animal(self, animal_id: int) -> Optional[Dict]:
        """Get animal by ID"""
        return self._make_request("GET", f"/api/animals/{animal_id}")
    
    def create_animal(self, animal_data: Dict) -> Optional[Dict]:
        """Create new animal"""
        return self._make_request("POST", "/api/animals", json=animal_data)
    
    def update_animal(self, animal_id: int, animal_data: Dict) -> Optional[Dict]:
        """Update animal information"""
        return self._make_request("PUT", f"/api/animals/{animal_id}", json=animal_data)
    
    # ============================================
    # ENCLOSURES
    # ============================================
    
    def get_enclosures(self, limit: int = 100, offset: int = 0) -> Optional[List[Dict]]:
        """Get list of enclosures"""
        return self._make_request(
            "GET",
            "/api/enclosures",
            params={"limit": limit, "offset": offset}
        )
    
    def get_enclosure(self, enclosure_id: int) -> Optional[Dict]:
        """Get enclosure by ID"""
        return self._make_request("GET", f"/api/enclosures/{enclosure_id}")
    
    # ============================================
    # EVENTS
    # ============================================
    
    def get_events(self, limit: int = 100) -> Optional[List[Dict]]:
        """Get upcoming events"""
        return self._make_request(
            "GET",
            "/api/events",
            params={"limit": limit}
        )
    
    def create_event(self, event_data: Dict) -> Optional[Dict]:
        """Create new event"""
        return self._make_request("POST", "/api/events", json=event_data)
    
    # ============================================
    # FEEDING
    # ============================================
    
    def create_feeding_schedule(self, schedule_data: Dict) -> Optional[Dict]:
        """Create feeding schedule"""
        return self._make_request("POST", "/api/feeding/schedules", json=schedule_data)
    
    def log_feeding(self, log_data: Dict) -> Optional[Dict]:
        """Log completed feeding"""
        return self._make_request("POST", "/api/feeding/logs", json=log_data)
    
    def get_feeding_schedules(self, animal_id: int) -> Optional[List[Dict]]:
        """Get feeding schedules for an animal"""
        return self._make_request("GET", f"/api/feeding/schedules/{animal_id}")
    
    # ============================================
    # MEDICAL
    # ============================================
    
    def create_medical_record(self, record_data: Dict) -> Optional[Dict]:
        """Create medical record"""
        return self._make_request("POST", "/api/medical/records", json=record_data)
    
    def get_medical_records(self, animal_id: int) -> Optional[List[Dict]]:
        """Get medical records for an animal"""
        return self._make_request("GET", f"/api/medical/records/{animal_id}")
    
    # ============================================
    # NOTIFICATIONS
    # ============================================
    
    def get_notifications(self, unread_only: bool = False, limit: int = 50) -> Optional[List[Dict]]:
        """Get user notifications"""
        return self._make_request(
            "GET",
            "/api/notifications",
            params={"unread_only": unread_only, "limit": limit}
        )
    
    def mark_notification_read(self, notification_id: int) -> Optional[Dict]:
        """Mark notification as read"""
        return self._make_request("POST", f"/api/notifications/{notification_id}/read")
    
    # ============================================
    # CHAT/MESSAGING
    # ============================================
    
    def send_message(self, recipient_id: int, subject: str, message: str) -> Optional[Dict]:
        """Send chat message"""
        return self._make_request(
            "POST",
            "/api/chat/messages",
            json={
                "recipient_id": recipient_id,
                "subject": subject,
                "message_body": message
            }
        )
    
    def get_messages(self, limit: int = 50) -> Optional[List[Dict]]:
        """Get chat messages (for polling)"""
        return self._make_request(
            "GET",
            "/api/chat/messages",
            params={"limit": limit}
        )
    
    def mark_message_read(self, message_id: int) -> Optional[Dict]:
        """Mark message as read"""
        return self._make_request("POST", f"/api/chat/messages/{message_id}/read")
    
    # ============================================
    # DASHBOARD
    # ============================================
    
    def get_dashboard_stats(self) -> Optional[Dict]:
        """Get dashboard statistics"""
        return self._make_request("GET", "/api/dashboard/stats")
    
    # ============================================
    # USER MANAGEMENT (Admin only)
    # ============================================
    
    def get_users(self, limit: int = 100, offset: int = 0) -> Optional[List[Dict]]:
        """Get list of users (admin only)"""
        return self._make_request(
            "GET",
            "/api/users",
            params={"limit": limit, "offset": offset}
        )
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user by ID (admin only)"""
        return self._make_request("GET", f"/api/users/{user_id}")
    
    def update_profile(self, profile_data: Dict) -> Optional[Dict]:
        """Update current user's profile"""
        return self._make_request("PUT", "/api/users/profile", json=profile_data)
    
    # ============================================
    # SPECIES
    # ============================================
    
    def get_species(self, limit: int = 100, offset: int = 0) -> Optional[List[Dict]]:
        """Get list of species"""
        return self._make_request(
            "GET",
            "/api/species",
            params={"limit": limit, "offset": offset}
        )
    
    def create_species(self, species_data: Dict) -> Optional[Dict]:
        """Create new species"""
        return self._make_request("POST", "/api/species", json=species_data)
    
    # ============================================
    # MAINTENANCE
    # ============================================
    
    def get_maintenance_requests(self, status: str = None, limit: int = 100) -> Optional[List[Dict]]:
        """Get maintenance requests"""
        params = {"limit": limit}
        if status:
            params["status"] = status
        return self._make_request("GET", "/api/maintenance", params=params)
    
    def create_maintenance_request(self, request_data: Dict) -> Optional[Dict]:
        """Create maintenance request"""
        return self._make_request("POST", "/api/maintenance", json=request_data)
    
    # ============================================
    # STAFF SCHEDULES
    # ============================================
    
    def get_staff_schedules(self, date: str = None, staff_id: int = None, limit: int = 100) -> Optional[List[Dict]]:
        """Get staff schedules"""
        params = {"limit": limit}
        if date:
            params["date"] = date
        if staff_id:
            params["staff_id"] = staff_id
        return self._make_request("GET", "/api/schedules", params=params)
    
    def create_staff_schedule(self, schedule_data: Dict) -> Optional[Dict]:
        """Create staff schedule"""
        return self._make_request("POST", "/api/schedules", json=schedule_data)
    
    def delete_staff_schedule(self, schedule_id: int) -> Optional[Dict]:
        """Delete staff schedule"""
        return self._make_request("DELETE", f"/api/schedules/{schedule_id}")
    
    # ============================================
    # ADVANCED SEARCH
    # ============================================
    
    def search_animals(self, search_term: str = None, species_id: int = None, 
                      enclosure_id: int = None, limit: int = 100) -> Optional[List[Dict]]:
        """Search animals with filters"""
        params = {"limit": limit}
        if search_term:
            params["q"] = search_term
        if species_id:
            params["species_id"] = species_id
        if enclosure_id:
            params["enclosure_id"] = enclosure_id
        return self._make_request("GET", "/api/animals/search", params=params)
    
    def get_enclosures_with_animals(self, limit: int = 100) -> Optional[List[Dict]]:
        """Get enclosures with their animals"""
        return self._make_request(
            "GET",
            "/api/enclosures/with-animals",
            params={"limit": limit}
        )
    
    # ============================================
    # IMAGE UPLOADS
    # ============================================
    
    def upload_profile_image(self, image_path: str) -> Optional[Dict]:
        """
        Upload profile image
        
        Args:
            image_path: Path to image file
            
        Returns:
            Response with image URL
        """
        url = f"{self.base_url.rstrip('/')}/api/upload/profile-image"
        headers = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        
        try:
            with open(image_path, 'rb') as f:
                files = {'file': (os.path.basename(image_path), f, 'image/jpeg')}
                response = requests.post(
                    url,
                    files=files,
                    headers=headers,
                    timeout=self.timeout
                )
                
                if response.status_code >= 200 and response.status_code < 300:
                    return response.json()
                else:
                    print(f"Upload Error: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            print(f"Upload Error: {e}")
            return None
    
    def upload_animal_image(self, animal_id: int, image_path: str) -> Optional[Dict]:
        """
        Upload animal image
        
        Args:
            animal_id: ID of the animal
            image_path: Path to image file
            
        Returns:
            Response with image URL
        """
        url = f"{self.base_url.rstrip('/')}/api/upload/animal-image/{animal_id}"
        headers = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        
        try:
            with open(image_path, 'rb') as f:
                files = {'file': (os.path.basename(image_path), f, 'image/jpeg')}
                response = requests.post(
                    url,
                    files=files,
                    headers=headers,
                    timeout=self.timeout
                )
                
                if response.status_code >= 200 and response.status_code < 300:
                    return response.json()
                else:
                    print(f"Upload Error: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            print(f"Upload Error: {e}")
            return None


# ============================================
# CONVENIENCE FUNCTION
# ============================================

def create_api_client(app) -> APIClient:
    """
    Create API client from app instance
    
    Args:
        app: Kivy app instance with auth_token and api_base attributes
        
    Returns:
        Configured APIClient instance
    """
    base_url = getattr(app, 'api_base', None) or os.getenv("PAW_API_BASE", "http://34.225.66.230")
    token = getattr(app, 'auth_token', None)
    return APIClient(base_url=base_url, token=token)

