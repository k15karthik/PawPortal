"""
Pydantic models for API request/response validation
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime, date, time
from enum import Enum


# Enums
class UserRole(str, Enum):
    veterinarian = "veterinarian"
    animal_handler = "animal_handler"
    event_coordinator = "event_coordinator"
    facility_manager = "facility_manager"
    admin = "admin"


class Gender(str, Enum):
    male = "male"
    female = "female"
    unknown = "unknown"


class NotificationType(str, Enum):
    feeding = "feeding"
    medical = "medical"
    event = "event"
    maintenance = "maintenance"
    emergency = "emergency"
    system = "system"
    general = "general"


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


# User Models
class UserLogin(BaseModel):
    username: str
    password: str


class UserRegister(BaseModel):
    username: str
    password: str
    email: Optional[EmailStr] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: UserRole = UserRole.animal_handler


class UserResponse(BaseModel):
    user_id: int
    username: str
    email: str
    first_name: str
    last_name: str
    role: str
    department: Optional[str] = None
    is_active: bool
    last_login: Optional[datetime] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Animal Models
class AnimalCreate(BaseModel):
    name: str
    species_id: int
    enclosure_id: Optional[int] = None
    rfid_tag: Optional[str] = None
    gender: Gender = Gender.unknown
    date_of_birth: Optional[date] = None
    estimated_age_years: Optional[int] = None
    acquisition_date: date
    acquisition_source: Optional[str] = None
    current_weight: Optional[float] = None
    weight_unit: str = "kg"
    behavioral_notes: Optional[str] = None
    special_care_instructions: Optional[str] = None


class AnimalResponse(BaseModel):
    animal_id: int
    name: str
    species_id: int
    species_name: Optional[str] = None
    enclosure_id: Optional[int] = None
    enclosure_name: Optional[str] = None
    rfid_tag: Optional[str] = None
    gender: str
    date_of_birth: Optional[date] = None
    current_weight: Optional[float] = None
    weight_unit: Optional[str] = None
    is_active: bool


# Event Models
class EventCreate(BaseModel):
    event_name: str
    description: Optional[str] = None
    event_type: str
    location: str
    enclosure_id: Optional[int] = None
    start_datetime: datetime
    end_datetime: datetime
    capacity: Optional[int] = None


class EventResponse(BaseModel):
    event_id: int
    event_name: str
    description: Optional[str] = None
    event_type: str
    location: str
    start_datetime: datetime
    end_datetime: datetime
    capacity: Optional[int] = None
    status: str
    visitor_count: int


# Feeding Models
class FeedingScheduleCreate(BaseModel):
    animal_id: int
    food_type: str
    quantity: float
    quantity_unit: str
    frequency: str
    time_of_day: Optional[time] = None
    special_instructions: Optional[str] = None


class FeedingLogCreate(BaseModel):
    feeding_schedule_id: int
    animal_id: int
    quantity_given: float
    quantity_unit: str
    food_consumed_percentage: Optional[int] = None
    notes: Optional[str] = None


# Medical Models
class MedicalRecordCreate(BaseModel):
    animal_id: int
    visit_date: date
    visit_type: str
    diagnosis: Optional[str] = None
    symptoms: Optional[str] = None
    treatment_provided: Optional[str] = None
    medications_prescribed: Optional[str] = None
    follow_up_required: bool = False
    follow_up_date: Optional[date] = None
    notes: Optional[str] = None


# Notification Models
class NotificationCreate(BaseModel):
    user_id: int
    notification_type: NotificationType
    priority: Priority = Priority.medium
    title: str
    message: str
    related_entity_type: Optional[str] = None
    related_entity_id: Optional[int] = None


class NotificationResponse(BaseModel):
    notification_id: int
    notification_type: str
    priority: str
    title: str
    message: str
    is_read: bool
    created_at: datetime


# Chat Models
class ChatMessageCreate(BaseModel):
    recipient_id: int
    subject: Optional[str] = None
    message_body: str


class ChatMessageResponse(BaseModel):
    message_id: int
    sender_id: int
    sender_name: str
    recipient_id: int
    recipient_name: str
    subject: Optional[str] = None
    message_body: str
    is_read: bool
    created_at: datetime
    parent_message_id: Optional[int] = None


# Dashboard Models
class DashboardStats(BaseModel):
    active_animals: int
    events_today: int
    pending_maintenance: int
    unread_notifications: int
    staff_on_duty: int


# Generic Response
class MessageResponse(BaseModel):
    message: str
    success: bool = True

