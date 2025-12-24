"""
Enhanced PawPortal API Server with comprehensive endpoints
Provides role-based authentication and full CRUD operations
"""
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
import secrets
from datetime import datetime, timedelta

from models import *
from database_service import DatabaseService

app = FastAPI(
    title="PawPortal API",
    version="2.0.0",
    description="Comprehensive zoo management system API with role-based access control"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory token store (in production, use Redis or database)
active_tokens = {}

# Initialize database service
db = DatabaseService()


# ============================================
# AUTHENTICATION & AUTHORIZATION
# ============================================

def get_current_user(authorization: Optional[str] = Header(None)):
    """Dependency to get current authenticated user from token"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    user_data = active_tokens.get(token)
    if not user_data:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    return user_data


def require_role(allowed_roles: List[str]):
    """Decorator to require specific roles"""
    def role_checker(user: dict = Depends(get_current_user)):
        user_role = user.get("role", "")
        if user_role not in allowed_roles and "admin" not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied. Required roles: {', '.join(allowed_roles)}"
            )
        return user
    return role_checker


# ============================================
# HEALTH & STATUS
# ============================================

@app.get("/health")
def health_check():
    """Health check endpoint"""
    is_ok = db.test_connection()
    if not is_ok:
        raise HTTPException(status_code=503, detail="database_unavailable")
    return {"status": "ok", "version": "2.0.0"}


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "PawPortal API v2.0",
        "documentation": "/docs",
        "health": "/health"
    }


# ============================================
# AUTHENTICATION ENDPOINTS
# ============================================

@app.post("/api/auth/register", status_code=201, response_model=MessageResponse)
def register(user: UserRegister):
    """Register a new user with role"""
    success, message = db.register_user(
        username=user.username,
        password=user.password,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        role=user.role
    )
    
    if not success:
        if message == "username_exists":
            raise HTTPException(status_code=409, detail="Username already exists")
        elif message == "email_exists":
            raise HTTPException(status_code=409, detail="Email already exists")
        raise HTTPException(status_code=500, detail=f"Registration failed: {message}")
    
    return MessageResponse(message="User registered successfully", success=True)


@app.post("/api/auth/login", response_model=TokenResponse)
def login(credentials: UserLogin):
    """Login and get access token"""
    success, user_data = db.authenticate_user(credentials.username, credentials.password)
    
    if not success or not user_data:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # Generate access token
    token = secrets.token_urlsafe(32)
    
    # Store token with user data (expires in 24 hours)
    active_tokens[token] = {
        **user_data,
        "expires_at": datetime.now() + timedelta(hours=24)
    }
    
    # Create response
    user_response = UserResponse(
        user_id=user_data.get("user_id", 0),
        username=user_data.get("username", ""),
        email=user_data.get("email", ""),
        first_name=user_data.get("first_name", ""),
        last_name=user_data.get("last_name", ""),
        role=user_data.get("role", "animal_handler"),
        department=user_data.get("department"),
        is_active=user_data.get("is_active", True),
        last_login=user_data.get("last_login")
    )
    
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=user_response
    )


@app.post("/api/auth/logout")
def logout(user: dict = Depends(get_current_user), authorization: Optional[str] = Header(None)):
    """Logout and invalidate token"""
    if authorization:
        try:
            scheme, token = authorization.split()
            if token in active_tokens:
                del active_tokens[token]
        except ValueError:
            pass
    
    return MessageResponse(message="Logged out successfully")


@app.get("/api/auth/me", response_model=UserResponse)
def get_me(user: dict = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(
        user_id=user.get("user_id", 0),
        username=user.get("username", ""),
        email=user.get("email", ""),
        first_name=user.get("first_name", ""),
        last_name=user.get("last_name", ""),
        role=user.get("role", "animal_handler"),
        department=user.get("department"),
        is_active=user.get("is_active", True),
        last_login=user.get("last_login")
    )


# ============================================
# ANIMAL ENDPOINTS
# ============================================

@app.get("/api/animals", response_model=List[AnimalResponse])
def get_animals(
    limit: int = 100,
    offset: int = 0,
    user: dict = Depends(get_current_user)
):
    """Get list of animals"""
    animals = db.get_animals(limit=limit, offset=offset)
    return animals


@app.get("/api/animals/{animal_id}", response_model=AnimalResponse)
def get_animal(animal_id: int, user: dict = Depends(get_current_user)):
    """Get animal by ID"""
    animal = db.get_animal(animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")
    return animal


@app.post("/api/animals", response_model=AnimalResponse, status_code=201)
def create_animal(
    animal: AnimalCreate,
    user: dict = Depends(require_role(["veterinarian", "animal_handler", "facility_manager", "admin"]))
):
    """Create a new animal record"""
    animal_id = db.create_animal(animal.dict(), user_id=user["user_id"])
    if not animal_id:
        raise HTTPException(status_code=500, detail="Failed to create animal")
    
    # Fetch and return the created animal
    created_animal = db.get_animal_by_id(animal_id)
    if not created_animal:
        raise HTTPException(status_code=500, detail="Animal created but could not be retrieved")
    return created_animal


@app.put("/api/animals/{animal_id}", response_model=AnimalResponse)
def update_animal(
    animal_id: int,
    animal: AnimalCreate,
    user: dict = Depends(require_role(["veterinarian", "animal_handler", "facility_manager", "admin"]))
):
    """Update animal information"""
    result = db.update_animal(animal_id, animal.dict())
    if not result:
        raise HTTPException(status_code=404, detail="Animal not found")
    return result


# ============================================
# ENCLOSURE ENDPOINTS
# ============================================

@app.get("/api/enclosures")
def get_enclosures(
    limit: int = 100,
    offset: int = 0,
    user: dict = Depends(get_current_user)
):
    """Get list of enclosures"""
    enclosures = db.get_enclosures(limit=limit, offset=offset)
    return enclosures


@app.get("/api/enclosures/{enclosure_id}")
def get_enclosure(enclosure_id: int, user: dict = Depends(get_current_user)):
    """Get enclosure by ID"""
    enclosure = db.get_enclosure(enclosure_id)
    if not enclosure:
        raise HTTPException(status_code=404, detail="Enclosure not found")
    return enclosure


# ============================================
# MEDICAL ENDPOINTS
# ============================================

@app.post("/api/medical/records", status_code=201)
def create_medical_record(
    record: MedicalRecordCreate,
    user: dict = Depends(require_role(["veterinarian", "admin"]))
):
    """Create a medical record (veterinarians only)"""
    result = db.create_medical_record(record.dict(), veterinarian_id=user["user_id"])
    if not result:
        raise HTTPException(status_code=500, detail="Failed to create medical record")
    return result


@app.get("/api/medical/records/{animal_id}")
def get_medical_records(
    animal_id: int,
    user: dict = Depends(get_current_user)
):
    """Get medical records for an animal"""
    records = db.get_medical_records(animal_id)
    return records


# ============================================
# FEEDING ENDPOINTS
# ============================================

@app.post("/api/feeding/schedules", status_code=201)
def create_feeding_schedule(
    schedule: FeedingScheduleCreate,
    user: dict = Depends(require_role(["veterinarian", "animal_handler", "admin"]))
):
    """Create a feeding schedule"""
    result = db.create_feeding_schedule(schedule.dict(), user_id=user["user_id"])
    if not result:
        raise HTTPException(status_code=500, detail="Failed to create feeding schedule")
    return result


@app.post("/api/feeding/logs", status_code=201)
def log_feeding(
    log: FeedingLogCreate,
    user: dict = Depends(require_role(["veterinarian", "animal_handler", "admin"]))
):
    """Log a completed feeding"""
    result = db.create_feeding_log(log.dict(), user_id=user["user_id"])
    if not result:
        raise HTTPException(status_code=500, detail="Failed to log feeding")
    return result


@app.get("/api/feeding/schedules/{animal_id}")
def get_feeding_schedules(
    animal_id: int,
    user: dict = Depends(get_current_user)
):
    """Get feeding schedules for an animal"""
    schedules = db.get_feeding_schedules(animal_id)
    return schedules


# ============================================
# EVENT ENDPOINTS
# ============================================

@app.get("/api/events", response_model=List[EventResponse])
def get_events(
    limit: int = 100,
    upcoming_only: bool = True,
    user: dict = Depends(get_current_user)
):
    """Get events"""
    events = db.get_events(limit=limit, upcoming_only=upcoming_only)
    return events


@app.post("/api/events", response_model=EventResponse, status_code=201)
def create_event(
    event: EventCreate,
    user: dict = Depends(require_role(["event_coordinator", "admin"]))
):
    """Create a new event"""
    event_id = db.create_event(event.dict(), created_by=user["user_id"])
    if not event_id:
        raise HTTPException(status_code=500, detail="Failed to create event")
    
    # Fetch and return the created event
    created_event = db.get_event_by_id(event_id)
    if not created_event:
        raise HTTPException(status_code=500, detail="Event created but could not be retrieved")
    return created_event


# ============================================
# NOTIFICATION ENDPOINTS
# ============================================

@app.get("/api/notifications", response_model=List[NotificationResponse])
def get_notifications(
    unread_only: bool = False,
    limit: int = 50,
    user: dict = Depends(get_current_user)
):
    """Get user notifications"""
    notifications = db.get_notifications(user["user_id"], unread_only=unread_only, limit=limit)
    return notifications


@app.post("/api/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    user: dict = Depends(get_current_user)
):
    """Mark notification as read"""
    success = db.mark_notification_read(notification_id, user["user_id"])
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")
    return MessageResponse(message="Notification marked as read")


@app.post("/api/notifications", status_code=201)
def create_notification(
    notification: NotificationCreate,
    user: dict = Depends(require_role(["admin", "facility_manager", "event_coordinator"]))
):
    """Create a notification for a user"""
    result = db.create_notification(notification.dict())
    if not result:
        raise HTTPException(status_code=500, detail="Failed to create notification")
    return result


# ============================================
# CHAT/MESSAGING ENDPOINTS
# ============================================

@app.post("/api/chat/messages", status_code=201)
def send_message(
    message: ChatMessageCreate,
    user: dict = Depends(get_current_user)
):
    """Send a chat message"""
    result = db.send_message(
        sender_id=user["user_id"],
        recipient_id=message.recipient_id,
        subject=message.subject,
        message_body=message.message_body
    )
    if not result:
        raise HTTPException(status_code=500, detail="Failed to send message")
    return result


@app.get("/api/chat/messages", response_model=List[ChatMessageResponse])
def get_messages(
    limit: int = 50,
    user: dict = Depends(get_current_user)
):
    """Get chat messages for current user"""
    messages = db.get_messages(user["user_id"], limit=limit)
    return messages


@app.post("/api/chat/messages/{message_id}/read")
def mark_message_read(
    message_id: int,
    user: dict = Depends(get_current_user)
):
    """Mark message as read"""
    success = db.mark_message_read(message_id, user["user_id"])
    if not success:
        raise HTTPException(status_code=404, detail="Message not found")
    return MessageResponse(message="Message marked as read")


# ============================================
# DASHBOARD ENDPOINTS
# ============================================

@app.get("/api/dashboard/stats", response_model=DashboardStats)
def get_dashboard_stats(user: dict = Depends(get_current_user)):
    """Get dashboard statistics"""
    stats = db.get_dashboard_stats(user["user_id"])
    return stats


# ============================================
# USER MANAGEMENT ENDPOINTS (Admin only)
# ============================================

@app.get("/api/users")
def get_users(
    limit: int = 100,
    offset: int = 0,
    user: dict = Depends(require_role(["admin"]))
):
    """Get list of users (admin only)"""
    users = db.get_users(limit=limit, offset=offset)
    return users


@app.get("/api/users/{user_id}")
def get_user(
    user_id: int,
    user: dict = Depends(require_role(["admin"]))
):
    """Get user by ID (admin only)"""
    target_user = db.get_user(user_id)
    if not target_user:
        raise HTTPException(status_code=404, detail="User not found")
    return target_user


@app.put("/api/users/profile")
def update_profile(
    profile_data: dict,
    user: dict = Depends(get_current_user)
):
    """Update current user's profile"""
    success = db.update_user_profile(user["user_id"], profile_data)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to update profile")
    return MessageResponse(message="Profile updated successfully")


# ============================================
# SPECIES ENDPOINTS
# ============================================

@app.get("/api/species")
def get_species(
    limit: int = 100,
    offset: int = 0,
    user: dict = Depends(get_current_user)
):
    """Get list of species"""
    species = db.get_species(limit=limit, offset=offset)
    return species


@app.post("/api/species", status_code=201)
def create_species(
    species_data: dict,
    user: dict = Depends(require_role(["veterinarian", "admin"]))
):
    """Create a new species"""
    result = db.create_species(species_data)
    if not result:
        raise HTTPException(status_code=500, detail="Failed to create species")
    return result


# ============================================
# MAINTENANCE ENDPOINTS
# ============================================

@app.get("/api/maintenance")
def get_maintenance_requests(
    status: Optional[str] = None,
    limit: int = 100,
    user: dict = Depends(get_current_user)
):
    """Get maintenance requests"""
    requests = db.get_maintenance_requests(status=status, limit=limit)
    return requests


@app.post("/api/maintenance", status_code=201)
def create_maintenance_request(
    request_data: dict,
    user: dict = Depends(require_role(["facility_manager", "admin", "animal_handler"]))
):
    """Create a maintenance request"""
    result = db.create_maintenance_request(request_data, user_id=user["user_id"])
    if not result:
        raise HTTPException(status_code=500, detail="Failed to create maintenance request")
    return result


# ============================================
# STAFF SCHEDULE ENDPOINTS
# ============================================

@app.get("/api/schedules")
def get_staff_schedules(
    date: Optional[str] = None,
    staff_id: Optional[int] = None,
    limit: int = 100,
    user: dict = Depends(get_current_user)
):
    """Get staff schedules"""
    schedules = db.get_staff_schedules(date=date, staff_id=staff_id, limit=limit)
    return schedules


@app.post("/api/schedules", status_code=201)
def create_staff_schedule(
    schedule_data: dict,
    user: dict = Depends(require_role(["facility_manager", "admin"]))
):
    """Create a staff schedule"""
    result = db.create_staff_schedule(schedule_data, created_by=user["user_id"])
    if not result:
        raise HTTPException(status_code=500, detail="Failed to create schedule")
    return result


@app.delete("/api/schedules/{schedule_id}")
def delete_staff_schedule(
    schedule_id: int,
    user: dict = Depends(require_role(["facility_manager", "admin"]))
):
    """Delete a staff schedule"""
    success = db.delete_staff_schedule(schedule_id)
    if not success:
        raise HTTPException(status_code=404, detail="Schedule not found")
    return MessageResponse(message="Schedule deleted successfully")


# ============================================
# ADVANCED SEARCH ENDPOINTS
# ============================================

@app.get("/api/animals/search")
def search_animals(
    q: Optional[str] = None,
    species_id: Optional[int] = None,
    enclosure_id: Optional[int] = None,
    limit: int = 100,
    user: dict = Depends(get_current_user)
):
    """Search animals with filters"""
    animals = db.search_animals(
        search_term=q,
        species_id=species_id,
        enclosure_id=enclosure_id,
        limit=limit
    )
    return animals


@app.get("/api/enclosures/with-animals")
def get_enclosures_with_animals(
    limit: int = 100,
    user: dict = Depends(get_current_user)
):
    """Get enclosures with their animals"""
    enclosures = db.get_enclosures_with_animals(limit=limit)
    return enclosures


# ============================================
# STARTUP EVENT
# ============================================

@app.on_event("startup")
def on_startup():
    """Initialize database on startup"""
    print("Starting PawPortal API Server v2.0...")
    print("Initializing database connection...")
    if db.test_connection():
        print("Database connected successfully!")
    else:
        print("Warning: Database connection failed!")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
