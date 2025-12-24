"""
PawPortal FastAPI Backend
Main application entry point
"""
from fastapi import FastAPI, HTTPException, Depends, status, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import FileResponse
from typing import Optional, List
import secrets
import base64
import os
from pathlib import Path
from datetime import datetime, timedelta

from models import (
    UserLogin, UserRegister, UserResponse, TokenResponse,
    AnimalCreate, AnimalResponse, EventCreate, EventResponse,
    FeedingScheduleCreate, FeedingLogCreate, MedicalRecordCreate,
    NotificationResponse, ChatMessageCreate, ChatMessageResponse,
    DashboardStats, MessageResponse
)
from database_service import DatabaseService

# Initialize FastAPI app
app = FastAPI(
    title="PawPortal API",
    description="Backend API for PawPortal Zoo Management System",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Database service
db_service = DatabaseService()

# Simple in-memory token storage (use Redis in production)
active_tokens = {}


# ============================================
# HELPER FUNCTIONS
# ============================================

def create_token(user_id: int) -> str:
    """Create authentication token"""
    token = secrets.token_urlsafe(32)
    active_tokens[token] = {
        'user_id': user_id,
        'expires': datetime.now() + timedelta(hours=24)
    }
    return token


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> int:
    """Verify token and return user_id"""
    token = credentials.credentials
    
    if token not in active_tokens:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    token_data = active_tokens[token]
    if datetime.now() > token_data['expires']:
        del active_tokens[token]
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired"
        )
    
    return token_data['user_id']


# ============================================
# AUTHENTICATION ENDPOINTS
# ============================================

@app.post("/api/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """User login"""
    success, user = db_service.authenticate_user(credentials.username, credentials.password)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    
    token = create_token(user['user_id'])
    
    return TokenResponse(
        access_token=token,
        user=UserResponse(**user)
    )


@app.post("/api/auth/register", response_model=MessageResponse)
async def register(user_data: UserRegister):
    """User registration"""
    success, message = db_service.register_user(
        username=user_data.username,
        password=user_data.password,
        email=user_data.email,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        role=user_data.role.value
    )
    
    if not success:
        if message == "username_exists":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already exists"
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )
    
    return MessageResponse(message="User registered successfully")


@app.post("/api/auth/logout", response_model=MessageResponse)
async def logout(user_id: int = Depends(verify_token)):
    """User logout"""
    # Remove all tokens for this user
    tokens_to_remove = [token for token, data in active_tokens.items() if data['user_id'] == user_id]
    for token in tokens_to_remove:
        del active_tokens[token]
    
    return MessageResponse(message="Logged out successfully")


@app.get("/api/auth/me", response_model=UserResponse)
async def get_current_user(user_id: int = Depends(verify_token)):
    """Get current user info"""
    user = db_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(**user)


# ============================================
# ANIMAL ENDPOINTS
# ============================================

@app.post("/api/animals", response_model=MessageResponse)
async def create_animal(animal: AnimalCreate, user_id: int = Depends(verify_token)):
    """Create new animal profile"""
    animal_id = db_service.create_animal(animal.dict())
    
    if not animal_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create animal"
        )
    
    return MessageResponse(message=f"Animal created with ID {animal_id}")


@app.get("/api/animals", response_model=List[AnimalResponse])
async def get_animals(
    limit: int = 100,
    offset: int = 0,
    user_id: int = Depends(verify_token)
):
    """Get list of animals"""
    animals = db_service.get_animals(limit=limit, offset=offset)
    return [AnimalResponse(**animal) for animal in animals]


@app.get("/api/animals/{animal_id}", response_model=AnimalResponse)
async def get_animal(animal_id: int, user_id: int = Depends(verify_token)):
    """Get animal by ID"""
    animal = db_service.get_animal_by_id(animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")
    return AnimalResponse(**animal)


# ============================================
# EVENT ENDPOINTS
# ============================================

@app.post("/api/events", response_model=MessageResponse)
async def create_event(event: EventCreate, user_id: int = Depends(verify_token)):
    """Create new event"""
    event_id = db_service.create_event(event.dict(), user_id)
    
    if not event_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create event"
        )
    
    return MessageResponse(message=f"Event created with ID {event_id}")


@app.get("/api/events", response_model=List[EventResponse])
async def get_events(limit: int = 100, user_id: int = Depends(verify_token)):
    """Get upcoming events"""
    events = db_service.get_events(limit=limit)
    return [EventResponse(**event) for event in events]


# ============================================
# FEEDING ENDPOINTS
# ============================================

@app.post("/api/feeding/schedules", response_model=MessageResponse)
async def create_feeding_schedule(
    schedule: FeedingScheduleCreate,
    user_id: int = Depends(verify_token)
):
    """Create feeding schedule"""
    schedule_id = db_service.create_feeding_schedule(schedule.dict(), user_id)
    
    if not schedule_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create feeding schedule"
        )
    
    return MessageResponse(message=f"Feeding schedule created with ID {schedule_id}")


@app.post("/api/feeding/logs", response_model=MessageResponse)
async def log_feeding(log: FeedingLogCreate, user_id: int = Depends(verify_token)):
    """Log completed feeding"""
    success = db_service.log_feeding(log.dict(), user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to log feeding"
        )
    
    return MessageResponse(message="Feeding logged successfully")


# ============================================
# MEDICAL ENDPOINTS
# ============================================

@app.post("/api/medical/records", response_model=MessageResponse)
async def create_medical_record(
    record: MedicalRecordCreate,
    user_id: int = Depends(verify_token)
):
    """Create medical record"""
    record_id = db_service.create_medical_record(record.dict(), user_id)
    
    if not record_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create medical record"
        )
    
    return MessageResponse(message=f"Medical record created with ID {record_id}")


# ============================================
# NOTIFICATION ENDPOINTS
# ============================================

@app.get("/api/notifications", response_model=List[NotificationResponse])
async def get_notifications(
    unread_only: bool = False,
    limit: int = 50,
    user_id: int = Depends(verify_token)
):
    """Get user notifications"""
    notifications = db_service.get_notifications(user_id, unread_only=unread_only, limit=limit)
    return [NotificationResponse(**notif) for notif in notifications]


@app.post("/api/notifications/{notification_id}/read", response_model=MessageResponse)
async def mark_notification_read(
    notification_id: int,
    user_id: int = Depends(verify_token)
):
    """Mark notification as read"""
    success = db_service.mark_notification_read(notification_id, user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark notification as read"
        )
    
    return MessageResponse(message="Notification marked as read")


# ============================================
# CHAT ENDPOINTS
# ============================================

@app.post("/api/chat/messages", response_model=MessageResponse)
async def send_message(message: ChatMessageCreate, user_id: int = Depends(verify_token)):
    """Send chat message"""
    message_id = db_service.send_message(
        sender_id=user_id,
        recipient_id=message.recipient_id,
        subject=message.subject,
        message_body=message.message_body
    )
    
    if not message_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send message"
        )
    
    return MessageResponse(message=f"Message sent with ID {message_id}")


@app.get("/api/chat/messages", response_model=List[ChatMessageResponse])
async def get_messages(limit: int = 50, user_id: int = Depends(verify_token)):
    """Get chat messages (polling endpoint)"""
    messages = db_service.get_messages(user_id, limit=limit)
    return [ChatMessageResponse(**msg) for msg in messages]


@app.post("/api/chat/messages/{message_id}/read", response_model=MessageResponse)
async def mark_message_read(message_id: int, user_id: int = Depends(verify_token)):
    """Mark message as read"""
    success = db_service.mark_message_read(message_id, user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark message as read"
        )
    
    return MessageResponse(message="Message marked as read")


# ============================================
# DASHBOARD ENDPOINTS
# ============================================

@app.get("/api/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(user_id: int = Depends(verify_token)):
    """Get dashboard statistics"""
    stats = db_service.get_dashboard_stats(user_id)
    
    if not stats:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch dashboard stats"
        )
    
    return DashboardStats(**stats)


# ============================================
# HEALTH CHECK
# ============================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "PawPortal API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


# ============================================
# IMAGE UPLOAD ENDPOINTS
# ============================================

# Create uploads directory
UPLOAD_DIR = Path(__file__).parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

@app.post("/api/upload/profile-image", response_model=MessageResponse)
async def upload_profile_image(
    file: UploadFile = File(...),
    user_id: int = Depends(verify_token)
):
    """Upload profile image"""
    # Validate file type
    allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Allowed: JPEG, PNG, GIF, WEBP"
        )
    
    # Generate unique filename
    file_ext = file.filename.split('.')[-1]
    filename = f"profile_{user_id}_{datetime.now().timestamp()}.{file_ext}"
    file_path = UPLOAD_DIR / "profiles" / filename
    file_path.parent.mkdir(exist_ok=True)
    
    # Save file
    try:
        contents = await file.read()
        with open(file_path, 'wb') as f:
            f.write(contents)
        
        # TODO: Update user profile with image URL in database
        image_url = f"/uploads/profiles/{filename}"
        
        return MessageResponse(message=f"Profile image uploaded: {image_url}")
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload image: {str(e)}"
        )


@app.post("/api/upload/animal-image/{animal_id}", response_model=MessageResponse)
async def upload_animal_image(
    animal_id: int,
    file: UploadFile = File(...),
    user_id: int = Depends(verify_token)
):
    """Upload animal image"""
    # Validate file type
    allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Allowed: JPEG, PNG, GIF, WEBP"
        )
    
    # Generate unique filename
    file_ext = file.filename.split('.')[-1]
    filename = f"animal_{animal_id}_{datetime.now().timestamp()}.{file_ext}"
    file_path = UPLOAD_DIR / "animals" / filename
    file_path.parent.mkdir(exist_ok=True)
    
    # Save file
    try:
        contents = await file.read()
        with open(file_path, 'wb') as f:
            f.write(contents)
        
        # TODO: Update animal record with image URL in database
        image_url = f"/uploads/animals/{filename}"
        
        return MessageResponse(message=f"Animal image uploaded: {image_url}")
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload image: {str(e)}"
        )


@app.get("/uploads/{folder}/{filename}")
async def get_uploaded_file(folder: str, filename: str):
    """Serve uploaded files"""
    file_path = UPLOAD_DIR / folder / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(file_path)


# ============================================
# RUN SERVER
# ============================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=80, reload=True)

