"""
Database Service Layer for PawPortal API
Handles all database operations and queries
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, date, timedelta
from database_config import DatabaseConfig


class DatabaseService:
    """Service layer for database operations"""
    
    def __init__(self):
        self.db_config = DatabaseConfig()
        self.ensure_table_exists()

    def ensure_table_exists(self):
        """Ensure core tables exist in the database, avoids runtime errors."""
        try:
            print("Checking for tables...")
            connection = self.db_config.get_connection()
            if not connection:
                print("Could not connect to the database to check tables.")
                return
            
            # Connect to pawportal database
            cursor = connection.cursor()
            cursor.execute("USE pawportal")

            # Check existing tables
            cursor.execute("SHOW TABLES")
            exists = {r[0] for r in cursor.fetchall()}

            # List of required tables
            required_tables = {'users', 'animals', 'enclosures', 'species'}

            # Create missing tables
            missing_tables = required_tables - exists
            if missing_tables:
                print(f"Missing tables detected: {missing_tables}. Creating...")
                self.db_config.initalize_tables()
            else: 
                print("All required tables exist.")
        except Exception as e:
            print(f"Error ensuring tables exist: {e}")
        finally:
            if connection and connection.is_connected():
                cursor.close()
                connection.close()
    
    def test_connection(self) -> bool:
        """Test database connection"""
        return self.db_config.test_connection()
    
    def register_user(self, username: str, password: str, email: str = None,
                     first_name: str = None, last_name: str = None, 
                     role: str = "animal_handler") -> tuple:
        """Register a new user"""
        return self.db_config.register_user(
            username, password, email, first_name, last_name, role
        )
    
    def authenticate_user(self, username: str, password: str) -> tuple:
        """Authenticate user and return user data"""
        return self.db_config.authenticate_user(username, password)
    
    # ============================================
    # ANIMAL OPERATIONS
    # ============================================
    
    def get_animals(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get list of animals"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT 
                a.animal_id, a.name, a.species_id, s.common_name as species_name,
                a.enclosure_id, e.name as enclosure_name, a.rfid_tag, a.gender,
                a.date_of_birth, a.current_weight, a.weight_unit, a.is_active
            FROM animals a
            LEFT JOIN species s ON a.species_id = s.species_id
            LEFT JOIN enclosures e ON a.enclosure_id = e.enclosure_id
            WHERE a.is_active = TRUE
            ORDER BY a.name
            LIMIT %s OFFSET %s
            """
            cursor.execute(query, (limit, offset))
            animals = cursor.fetchall()
            return animals
        except Exception as e:
            print(f"Error fetching animals: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def get_animal(self, animal_id: int) -> Optional[Dict]:
        """Get animal by ID"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT 
                a.animal_id, a.name, a.species_id, s.common_name as species_name,
                a.enclosure_id, e.name as enclosure_name, a.rfid_tag, a.gender,
                a.date_of_birth, a.current_weight, a.weight_unit, a.is_active,
                a.behavioral_notes, a.special_care_instructions
            FROM animals a
            LEFT JOIN species s ON a.species_id = s.species_id
            LEFT JOIN enclosures e ON a.enclosure_id = e.enclosure_id
            WHERE a.animal_id = %s
            """
            cursor.execute(query, (animal_id,))
            animal = cursor.fetchone()
            return animal
        except Exception as e:
            print(f"Error fetching animal: {e}")
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def get_animal_by_id(self, animal_id: int) -> Optional[Dict]:
        """Get animal by ID (alias for get_animal)"""
        return self.get_animal(animal_id)
    
    def create_animal(self, animal_data: Dict, user_id: int = None) -> Optional[int]:
        """Create a new animal and return the animal_id"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            INSERT INTO animals (
                name, species_id, enclosure_id, rfid_tag, gender, date_of_birth,
                estimated_age_years, acquisition_date, acquisition_source,
                current_weight, weight_unit, behavioral_notes, special_care_instructions
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                animal_data.get('name'),
                animal_data.get('species_id'),
                animal_data.get('enclosure_id'),
                animal_data.get('rfid_tag'),
                animal_data.get('gender', 'unknown'),
                animal_data.get('date_of_birth'),
                animal_data.get('estimated_age_years'),
                animal_data.get('acquisition_date'),
                animal_data.get('acquisition_source'),
                animal_data.get('current_weight'),
                animal_data.get('weight_unit', 'kg'),
                animal_data.get('behavioral_notes'),
                animal_data.get('special_care_instructions')
            ))
            connection.commit()
            animal_id = cursor.lastrowid
            return animal_id
        except Exception as e:
            print(f"Error creating animal: {e}")
            connection.rollback()
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def update_animal(self, animal_id: int, animal_data: Dict) -> Optional[Dict]:
        """Update animal information"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            query = """
            UPDATE animals SET
                name = %s, enclosure_id = %s, current_weight = %s,
                behavioral_notes = %s, special_care_instructions = %s
            WHERE animal_id = %s
            """
            cursor.execute(query, (
                animal_data.get('name'),
                animal_data.get('enclosure_id'),
                animal_data.get('current_weight'),
                animal_data.get('behavioral_notes'),
                animal_data.get('special_care_instructions'),
                animal_id
            ))
            connection.commit()
            
            if cursor.rowcount > 0:
                return self.get_animal(animal_id)
            return None
        except Exception as e:
            print(f"Error updating animal: {e}")
            connection.rollback()
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

    # def get_upcoming_checkups(self, within_days: int = 7) -> List[Dict]:
    #     """Returns all animals that have upcoming checkups in the database as a list of dictionaries."""
    #     connection = self.db_config.get_connection()
    #     if not connection:
    #         return []
        
    #     try:
    #         cursor = connection.cursor(dictionary=True)
    #         today = datetime.today().date()
    #         soon = today + timedelta(days=within_days)
    #         query = """
    #         SELECT * FROM animals
    #         WHERE next_checkup BETWEEN %s AND %s
    #         ORDER BY next_checkup ASC
    #         """
            

    
    # ============================================
    # ENCLOSURE OPERATIONS
    # ============================================
    
    def get_enclosures(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get list of enclosures"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT 
                enclosure_id, name, description, location, enclosure_type,
                capacity, status, temperature_min, temperature_max
            FROM enclosures
            WHERE status = 'active'
            ORDER BY name
            LIMIT %s OFFSET %s
            """
            cursor.execute(query, (limit, offset))
            enclosures = cursor.fetchall()
            return enclosures
        except Exception as e:
            print(f"Error fetching enclosures: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def get_enclosure(self, enclosure_id: int) -> Optional[Dict]:
        """Get enclosure by ID"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT * FROM enclosures WHERE enclosure_id = %s
            """
            cursor.execute(query, (enclosure_id,))
            enclosure = cursor.fetchone()
            return enclosure
        except Exception as e:
            print(f"Error fetching enclosure: {e}")
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    # ============================================
    # MEDICAL OPERATIONS
    # ============================================
    
    def create_medical_record(self, record_data: Dict, veterinarian_id: int) -> Optional[int]:
        """Create a medical record and return the record_id"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            query = """
            INSERT INTO medical_records (
                animal_id, veterinarian_id, visit_date, visit_type,
                diagnosis, symptoms, treatment_provided, medications_prescribed,
                follow_up_required, follow_up_date, notes
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                record_data.get('animal_id'),
                veterinarian_id,
                record_data.get('visit_date'),
                record_data.get('visit_type'),
                record_data.get('diagnosis'),
                record_data.get('symptoms'),
                record_data.get('treatment_provided'),
                record_data.get('medications_prescribed'),
                record_data.get('follow_up_required', False),
                record_data.get('follow_up_date'),
                record_data.get('notes')
            ))
            connection.commit()
            record_id = cursor.lastrowid
            return record_id
        except Exception as e:
            print(f"Error creating medical record: {e}")
            connection.rollback()
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def get_medical_records(self, animal_id: int) -> List[Dict]:
        """Get medical records for an animal"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT 
                mr.*, u.first_name, u.last_name,
                CONCAT(u.first_name, ' ', u.last_name) as veterinarian_name
            FROM medical_records mr
            LEFT JOIN users u ON mr.veterinarian_id = u.user_id
            WHERE mr.animal_id = %s
            ORDER BY mr.visit_date DESC
            """
            cursor.execute(query, (animal_id,))
            records = cursor.fetchall()
            return records
        except Exception as e:
            print(f"Error fetching medical records: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    # ============================================
    # FEEDING OPERATIONS
    # ============================================
    
    def create_feeding_schedule(self, schedule_data: Dict, user_id: int) -> Optional[int]:
        """Create a feeding schedule and return the schedule_id"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            query = """
            INSERT INTO feeding_schedules (
                animal_id, food_type, quantity, quantity_unit, frequency,
                time_of_day, special_instructions, assigned_handler_id
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                schedule_data.get('animal_id'),
                schedule_data.get('food_type'),
                schedule_data.get('quantity'),
                schedule_data.get('quantity_unit'),
                schedule_data.get('frequency'),
                schedule_data.get('time_of_day'),
                schedule_data.get('special_instructions'),
                user_id
            ))
            connection.commit()
            schedule_id = cursor.lastrowid
            return schedule_id
        except Exception as e:
            print(f"Error creating feeding schedule: {e}")
            connection.rollback()
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def create_feeding_log(self, log_data: Dict, user_id: int) -> Optional[Dict]:
        """Create a feeding log"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            query = """
            INSERT INTO feeding_logs (
                feeding_schedule_id, animal_id, fed_by_user_id, feeding_date,
                feeding_time, quantity_given, quantity_unit, food_consumed_percentage, notes
            ) VALUES (%s, %s, %s, CURDATE(), CURTIME(), %s, %s, %s, %s)
            """
            cursor.execute(query, (
                log_data.get('feeding_schedule_id'),
                log_data.get('animal_id'),
                user_id,
                log_data.get('quantity_given'),
                log_data.get('quantity_unit'),
                log_data.get('food_consumed_percentage'),
                log_data.get('notes')
            ))
            connection.commit()
            log_id = cursor.lastrowid
            return {"feeding_log_id": log_id, **log_data}
        except Exception as e:
            print(f"Error creating feeding log: {e}")
            connection.rollback()
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def log_feeding(self, log_data: Dict, user_id: int) -> bool:
        """Log completed feeding (returns boolean for success)"""
        result = self.create_feeding_log(log_data, user_id)
        return result is not None
    
    def get_feeding_schedules(self, animal_id: int) -> List[Dict]:
        """Get feeding schedules for an animal"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT * FROM feeding_schedules
            WHERE animal_id = %s AND is_active = TRUE
            ORDER BY time_of_day
            """
            cursor.execute(query, (animal_id,))
            schedules = cursor.fetchall()
            return schedules
        except Exception as e:
            print(f"Error fetching feeding schedules: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    # ============================================
    # EVENT OPERATIONS
    # ============================================
    
    def get_events(self, limit: int = 100, upcoming_only: bool = True) -> List[Dict]:
        """Get events"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            if upcoming_only:
                query = """
                SELECT * FROM events
                WHERE start_datetime >= NOW() AND status IN ('scheduled', 'in_progress')
                ORDER BY start_datetime
                LIMIT %s
                """
            else:
                query = """
                SELECT * FROM events
                ORDER BY start_datetime DESC
                LIMIT %s
                """
            cursor.execute(query, (limit,))
            events = cursor.fetchall()
            return events
        except Exception as e:
            print(f"Error fetching events: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def get_event_by_id(self, event_id: int) -> Optional[Dict]:
        """Get event by ID"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = "SELECT * FROM events WHERE event_id = %s"
            cursor.execute(query, (event_id,))
            event = cursor.fetchone()
            return event
        except Exception as e:
            print(f"Error fetching event: {e}")
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def create_event(self, event_data: Dict, created_by: int) -> Optional[int]:
        """Create a new event and return the event_id"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            query = """
            INSERT INTO events (
                event_name, description, event_type, location, enclosure_id,
                start_datetime, end_datetime, capacity, created_by
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                event_data.get('event_name'),
                event_data.get('description'),
                event_data.get('event_type'),
                event_data.get('location'),
                event_data.get('enclosure_id'),
                event_data.get('start_datetime'),
                event_data.get('end_datetime'),
                event_data.get('capacity'),
                created_by
            ))
            connection.commit()
            event_id = cursor.lastrowid
            return event_id
        except Exception as e:
            print(f"Error creating event: {e}")
            connection.rollback()
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    # ============================================
    # NOTIFICATION OPERATIONS
    # ============================================
    
    def get_notifications(self, user_id: int, unread_only: bool = False, limit: int = 50) -> List[Dict]:
        """Get notifications for a user"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            if unread_only:
                query = """
                SELECT * FROM notifications
                WHERE user_id = %s AND is_read = FALSE
                ORDER BY created_at DESC
                LIMIT %s
                """
            else:
                query = """
                SELECT * FROM notifications
                WHERE user_id = %s
                ORDER BY created_at DESC
                LIMIT %s
                """
            cursor.execute(query, (user_id, limit))
            notifications = cursor.fetchall()
            return notifications
        except Exception as e:
            print(f"Error fetching notifications: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def mark_notification_read(self, notification_id: int, user_id: int) -> bool:
        """Mark notification as read"""
        connection = self.db_config.get_connection()
        if not connection:
            return False
        
        try:
            cursor = connection.cursor()
            query = """
            UPDATE notifications
            SET is_read = TRUE, read_at = NOW()
            WHERE notification_id = %s AND user_id = %s
            """
            cursor.execute(query, (notification_id, user_id))
            connection.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error marking notification read: {e}")
            connection.rollback()
            return False
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def create_notification(self, notification_data: Dict) -> Optional[Dict]:
        """Create a notification"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            query = """
            INSERT INTO notifications (
                user_id, notification_type, priority, title, message,
                related_entity_type, related_entity_id
            ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                notification_data.get('user_id'),
                notification_data.get('notification_type'),
                notification_data.get('priority', 'medium'),
                notification_data.get('title'),
                notification_data.get('message'),
                notification_data.get('related_entity_type'),
                notification_data.get('related_entity_id')
            ))
            connection.commit()
            notification_id = cursor.lastrowid
            return {"notification_id": notification_id, **notification_data}
        except Exception as e:
            print(f"Error creating notification: {e}")
            connection.rollback()
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    # ============================================
    # CHAT/MESSAGING OPERATIONS
    # ============================================
    
    def send_message(self, sender_id: int, recipient_id: int, subject: str, message_body: str) -> Optional[int]:
        """Send a chat message and return the message_id"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            query = """
            INSERT INTO messages (sender_id, recipient_id, subject, message_body)
            VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (sender_id, recipient_id, subject, message_body))
            connection.commit()
            message_id = cursor.lastrowid
            return message_id
        except Exception as e:
            print(f"Error sending message: {e}")
            connection.rollback()
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def get_messages(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get messages for a user (sent and received)"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT 
                m.message_id, m.sender_id, m.recipient_id, m.subject, m.message_body,
                m.is_read, m.created_at,
                s.username as sender_name, s.first_name as sender_first_name, 
                s.last_name as sender_last_name,
                r.username as recipient_name, r.first_name as recipient_first_name,
                r.last_name as recipient_last_name
            FROM messages m
            LEFT JOIN users s ON m.sender_id = s.user_id
            LEFT JOIN users r ON m.recipient_id = r.user_id
            WHERE m.sender_id = %s OR m.recipient_id = %s
            ORDER BY m.created_at DESC
            LIMIT %s
            """
            cursor.execute(query, (user_id, user_id, limit))
            messages = cursor.fetchall()
            
            # Format sender/recipient names
            for msg in messages:
                msg['sender_name'] = f"{msg.get('sender_first_name', '')} {msg.get('sender_last_name', '')}".strip()
                msg['recipient_name'] = f"{msg.get('recipient_first_name', '')} {msg.get('recipient_last_name', '')}".strip()
            
            return messages
        except Exception as e:
            print(f"Error fetching messages: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def mark_message_read(self, message_id: int, user_id: int) -> bool:
        """Mark message as read (only if user is recipient)"""
        connection = self.db_config.get_connection()
        if not connection:
            return False
        
        try:
            cursor = connection.cursor()
            query = """
            UPDATE messages
            SET is_read = TRUE, read_at = NOW()
            WHERE message_id = %s AND recipient_id = %s
            """
            cursor.execute(query, (message_id, user_id))
            connection.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error marking message read: {e}")
            connection.rollback()
            return False
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    # ============================================
    # DASHBOARD OPERATIONS
    # ============================================
    
    def get_dashboard_stats(self, user_id: int) -> Dict:
        """Get dashboard statistics for user"""
        connection = self.db_config.get_connection()
        if not connection:
            return {
                "active_animals": 0,
                "events_today": 0,
                "pending_maintenance": 0,
                "unread_notifications": 0,
                "staff_on_duty": 0
            }
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Active animals count
            cursor.execute("SELECT COUNT(*) as count FROM animals WHERE is_active = TRUE")
            active_animals = cursor.fetchone()['count']
            
            # Events today
            cursor.execute("""
                SELECT COUNT(*) as count FROM events 
                WHERE DATE(start_datetime) = CURDATE() AND status IN ('scheduled', 'in_progress')
            """)
            events_today = cursor.fetchone()['count']
            
            # Pending maintenance
            cursor.execute("""
                SELECT COUNT(*) as count FROM maintenance_requests 
                WHERE status IN ('pending', 'in_progress')
            """)
            pending_maintenance = cursor.fetchone()['count']
            
            # Unread notifications
            cursor.execute("""
                SELECT COUNT(*) as count FROM notifications 
                WHERE user_id = %s AND is_read = FALSE
            """, (user_id,))
            unread_notifications = cursor.fetchone()['count']
            
            # Staff on duty today
            cursor.execute("""
                SELECT COUNT(DISTINCT staff_id) as count FROM staff_schedules 
                WHERE schedule_date = CURDATE()
            """)
            staff_on_duty = cursor.fetchone()['count']
            
            return {
                "active_animals": active_animals,
                "events_today": events_today,
                "pending_maintenance": pending_maintenance,
                "unread_notifications": unread_notifications,
                "staff_on_duty": staff_on_duty
            }
        except Exception as e:
            print(f"Error fetching dashboard stats: {e}")
            return {
                "active_animals": 0,
                "events_today": 0,
                "pending_maintenance": 0,
                "unread_notifications": 0,
                "staff_on_duty": 0
            }
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    # ============================================
    # USER MANAGEMENT OPERATIONS
    # ============================================
    
    def get_users(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get list of users"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT 
                user_id, username, email, first_name, last_name, role,
                department, is_active, last_login, created_at
            FROM users
            ORDER BY username
            LIMIT %s OFFSET %s
            """
            cursor.execute(query, (limit, offset))
            users = cursor.fetchall()
            return users
        except Exception as e:
            print(f"Error fetching users: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT 
                user_id, username, email, first_name, last_name, role,
                department, is_active, last_login, created_at
            FROM users
            WHERE user_id = %s
            """
            cursor.execute(query, (user_id,))
            user = cursor.fetchone()
            return user
        except Exception as e:
            print(f"Error fetching user: {e}")
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID (alias for get_user)"""
        return self.get_user(user_id)
    
    # ============================================
    # SPECIES OPERATIONS
    # ============================================
    
    def get_species(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get list of species"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            query = """
            SELECT * FROM species
            ORDER BY common_name
            LIMIT %s OFFSET %s
            """
            cursor.execute(query, (limit, offset))
            species = cursor.fetchall()
            return species
        except Exception as e:
            print(f"Error fetching species: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def create_species(self, species_data: Dict) -> Optional[Dict]:
        """Create a new species"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            query = """
            INSERT INTO species (
                common_name, scientific_name, family,
                conservation_status, average_lifespan_years
            ) VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                species_data.get('common_name'),
                species_data.get('scientific_name'),
                species_data.get('family'),
                species_data.get('conservation_status', 'data_deficient'),
                species_data.get('average_lifespan_years')
            ))
            connection.commit()
            species_id = cursor.lastrowid
            return {"species_id": species_id, **species_data}
        except Exception as e:
            print(f"Error creating species: {e}")
            connection.rollback()
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    # ============================================
    # MAINTENANCE OPERATIONS
    # ============================================
    
    def get_maintenance_requests(self, status: str = None, limit: int = 100) -> List[Dict]:
        """Get maintenance requests"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            if status:
                query = """
                SELECT 
                    mr.*, e.name as enclosure_name,
                    u1.first_name as requester_first, u1.last_name as requester_last,
                    u2.first_name as assignee_first, u2.last_name as assignee_last
                FROM maintenance_requests mr
                LEFT JOIN enclosures e ON mr.enclosure_id = e.enclosure_id
                LEFT JOIN users u1 ON mr.requested_by = u1.user_id
                LEFT JOIN users u2 ON mr.assigned_to = u2.user_id
                WHERE mr.status = %s
                ORDER BY mr.priority DESC, mr.created_at DESC
                LIMIT %s
                """
                cursor.execute(query, (status, limit))
            else:
                query = """
                SELECT 
                    mr.*, e.name as enclosure_name,
                    u1.first_name as requester_first, u1.last_name as requester_last,
                    u2.first_name as assignee_first, u2.last_name as assignee_last
                FROM maintenance_requests mr
                LEFT JOIN enclosures e ON mr.enclosure_id = e.enclosure_id
                LEFT JOIN users u1 ON mr.requested_by = u1.user_id
                LEFT JOIN users u2 ON mr.assigned_to = u2.user_id
                ORDER BY mr.priority DESC, mr.created_at DESC
                LIMIT %s
                """
                cursor.execute(query, (limit,))
            
            requests = cursor.fetchall()
            return requests
        except Exception as e:
            print(f"Error fetching maintenance requests: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def create_maintenance_request(self, request_data: Dict, user_id: int) -> Optional[Dict]:
        """Create a maintenance request"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            query = """
            INSERT INTO maintenance_requests (
                enclosure_id, requested_by, request_type, priority,
                description, scheduled_date
            ) VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                request_data.get('enclosure_id'),
                user_id,
                request_data.get('request_type'),
                request_data.get('priority', 'medium'),
                request_data.get('description'),
                request_data.get('scheduled_date')
            ))
            connection.commit()
            request_id = cursor.lastrowid
            return {"maintenance_request_id": request_id, **request_data}
        except Exception as e:
            print(f"Error creating maintenance request: {e}")
            connection.rollback()
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    # ============================================
    # STAFF SCHEDULE OPERATIONS
    # ============================================
    
    def get_staff_schedules(self, date: str = None, staff_id: int = None, limit: int = 100) -> List[Dict]:
        """Get staff schedules"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            if date and staff_id:
                query = """
                SELECT ss.*, u.first_name, u.last_name, u.username, u.role
                FROM staff_schedules ss
                LEFT JOIN users u ON ss.staff_id = u.user_id
                WHERE ss.schedule_date = %s AND ss.staff_id = %s
                ORDER BY ss.shift_start
                """
                cursor.execute(query, (date, staff_id))
            elif date:
                query = """
                SELECT ss.*, u.first_name, u.last_name, u.username, u.role
                FROM staff_schedules ss
                LEFT JOIN users u ON ss.staff_id = u.user_id
                WHERE ss.schedule_date = %s
                ORDER BY ss.shift_start
                """
                cursor.execute(query, (date,))
            elif staff_id:
                query = """
                SELECT ss.*, u.first_name, u.last_name, u.username, u.role
                FROM staff_schedules ss
                LEFT JOIN users u ON ss.staff_id = u.user_id
                WHERE ss.staff_id = %s
                ORDER BY ss.schedule_date, ss.shift_start
                LIMIT %s
                """
                cursor.execute(query, (staff_id, limit))
            else:
                query = """
                SELECT ss.*, u.first_name, u.last_name, u.username, u.role
                FROM staff_schedules ss
                LEFT JOIN users u ON ss.staff_id = u.user_id
                ORDER BY ss.schedule_date DESC, ss.shift_start
                LIMIT %s
                """
                cursor.execute(query, (limit,))
            
            schedules = cursor.fetchall()
            return schedules
        except Exception as e:
            print(f"Error fetching staff schedules: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def create_staff_schedule(self, schedule_data: Dict, created_by: int) -> Optional[Dict]:
        """Create a staff schedule"""
        connection = self.db_config.get_connection()
        if not connection:
            return None
        
        try:
            cursor = connection.cursor()
            query = """
            INSERT INTO staff_schedules (
                staff_id, schedule_date, shift_start, shift_end,
                shift_type, assigned_area, notes, created_by
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                schedule_data.get('staff_id'),
                schedule_data.get('schedule_date'),
                schedule_data.get('shift_start'),
                schedule_data.get('shift_end'),
                schedule_data.get('shift_type', 'full_day'),
                schedule_data.get('assigned_area'),
                schedule_data.get('notes'),
                created_by
            ))
            connection.commit()
            schedule_id = cursor.lastrowid
            return {"schedule_id": schedule_id, **schedule_data}
        except Exception as e:
            print(f"Error creating staff schedule: {e}")
            connection.rollback()
            return None
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def delete_staff_schedule(self, schedule_id: int) -> bool:
        """Delete a staff schedule"""
        connection = self.db_config.get_connection()
        if not connection:
            return False
        
        try:
            cursor = connection.cursor()
            query = "DELETE FROM staff_schedules WHERE schedule_id = %s"
            cursor.execute(query, (schedule_id,))
            connection.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error deleting staff schedule: {e}")
            connection.rollback()
            return False
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    # ============================================
    # ADVANCED ANIMAL SEARCH
    # ============================================
    
    def search_animals(self, search_term: str = None, species_id: int = None, 
                      enclosure_id: int = None, limit: int = 100) -> List[Dict]:
        """Search animals with filters"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            conditions = ["a.is_active = TRUE"]
            params = []
            
            if search_term:
                conditions.append("(a.name LIKE %s OR s.common_name LIKE %s)")
                search_pattern = f"%{search_term}%"
                params.extend([search_pattern, search_pattern])
            
            if species_id:
                conditions.append("a.species_id = %s")
                params.append(species_id)
            
            if enclosure_id:
                conditions.append("a.enclosure_id = %s")
                params.append(enclosure_id)
            
            where_clause = " AND ".join(conditions)
            params.append(limit)
            
            query = f"""
            SELECT 
                a.animal_id, a.name, a.species_id, s.common_name as species_name,
                a.enclosure_id, e.name as enclosure_name, a.rfid_tag, a.gender,
                a.date_of_birth, a.current_weight, a.weight_unit, a.is_active,
                a.behavioral_notes
            FROM animals a
            LEFT JOIN species s ON a.species_id = s.species_id
            LEFT JOIN enclosures e ON a.enclosure_id = e.enclosure_id
            WHERE {where_clause}
            ORDER BY a.name
            LIMIT %s
            """
            
            cursor.execute(query, params)
            animals = cursor.fetchall()
            return animals
        except Exception as e:
            print(f"Error searching animals: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def get_enclosures_with_animals(self, limit: int = 100) -> List[Dict]:
        """Get enclosures with their animals"""
        connection = self.db_config.get_connection()
        if not connection:
            return []
        
        try:
            cursor = connection.cursor(dictionary=True)
            
            # Get enclosures
            query = """
            SELECT * FROM enclosures
            WHERE status = 'active'
            ORDER BY name
            LIMIT %s
            """
            cursor.execute(query, (limit,))
            enclosures = cursor.fetchall()
            
            # For each enclosure, get its animals
            for enclosure in enclosures:
                query = """
                SELECT 
                    a.animal_id, a.name, s.common_name as species_name,
                    a.gender, a.current_weight, a.behavioral_notes
                FROM animals a
                LEFT JOIN species s ON a.species_id = s.species_id
                WHERE a.enclosure_id = %s AND a.is_active = TRUE
                ORDER BY a.name
                """
                cursor.execute(query, (enclosure['enclosure_id'],))
                enclosure['animals'] = cursor.fetchall()
                enclosure['animal_count'] = len(enclosure['animals'])
            
            return enclosures
        except Exception as e:
            print(f"Error fetching enclosures with animals: {e}")
            return []
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
    
    def update_user_profile(self, user_id: int, profile_data: Dict) -> bool:
        """Update user profile"""
        connection = self.db_config.get_connection()
        if not connection:
            return False
        
        try:
            cursor = connection.cursor()
            query = """
            UPDATE users SET
                email = %s, first_name = %s, last_name = %s,
                phone_number = %s, department = %s
            WHERE user_id = %s
            """
            cursor.execute(query, (
                profile_data.get('email'),
                profile_data.get('first_name'),
                profile_data.get('last_name'),
                profile_data.get('phone_number'),
                profile_data.get('department'),
                user_id
            ))
            connection.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"Error updating user profile: {e}")
            connection.rollback()
            return False
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()