
# This file contains the functions needed to complete the backend of the dashboard
# For example, if the user clicks the calandar button, then the calandar will pop up on the right side of the screen
# This handles all the backend for the buttons

# Include sqlite3 for database management
import sqlite3

class DashBoardBackend():
    
    #* First need to initialize a database for the calandar
    def __init__(self):
        self.create_appointments_table()

    #* Create the appointments table if it doesn't exist
    def create_appointments_table(self):
        self.conn = sqlite3.connect('appointments.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute(self.initialize_database())
        self.conn.commit()
        self.conn.close()

    def initialize_database(self):
        return '''
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                date TEXT,
                time TEXT,
                description TEXT,
                animal_name TEXT,
                animal_type TEXT
            )
        '''
    #* Query to check for a date and time to see if the appointment can be added
    def appointment_exists(self, date, time, animal_name, animal_type):
        # Connect to the database
        conn = sqlite3.connect('appointments.db')
        cursor = conn.cursor()
        # Execute the query to check for duplicates
        cursor.execute(self.check_valid_date_query(), (date, time, animal_name, animal_type))
        # If the query returns any rows, the appointment exists
        exists = cursor.fetchone() is not None
        # Close the connection to the database
        conn.close()
        return exists 
        
    def check_valid_date_query(self):  
        return '''
        SELECT 1
        FROM appointments
        WHERE date = ? AND time = ? AND animal_name = ? AND animal_type = ?
        '''
    
    def add_appointment(self, username, date, time, description, animal_name, animal_type):
        # check if the appointment exists
        if self.appointment_exists(date, time, animal_name, animal_type):
            return False  # Appointment not added due to duplication
        
        # add an appointment to the database, if it doesnt exitst
        conn = sqlite3.connect('appointments.db')
        cursor = conn.cursor()
        # add the appointment to the calendar
        cursor.execute(self.add_appointment_query(), (username, date, time, description, animal_name, animal_type))
        # commit the changes to the table
        conn.commit()
        # close the connection to the database
        conn.close()
        return True  # Appointment successfully added
    
    def add_appointment_query(self):
        return '''
        INSERT INTO appointments (username, date, time, description, animal_name, animal_type)
        Values (?, ?, ?, ?, ?, ?)
        '''

    def get_appointments_on(self, date: str):
        conn = sqlite3.connect('appointments.db')
        cursor = conn.cursor()
        cursor.execute(
            '''SELECT id, username, date, time, description, animal_name, animal_type
               FROM appointments WHERE date = ?''',
            (date,)
        )
        rows = cursor.fetchall()
        conn.close()
        return rows

    def get_appointment_by_id(self, appointment_id: int):
        """Get a single appointment by ID"""
        conn = sqlite3.connect('appointments.db')
        cursor = conn.cursor()
        cursor.execute(
            '''SELECT id, username, date, time, description, animal_name, animal_type
               FROM appointments WHERE id = ?''',
            (appointment_id,)
        )
        row = cursor.fetchone()
        conn.close()
        return row

    def update_appointment(self, appointment_id: int, date: str, time: str, description: str, animal_name: str, animal_type: str):
        """Update an existing appointment"""
        conn = sqlite3.connect('appointments.db')
        cursor = conn.cursor()
        cursor.execute(
            '''UPDATE appointments
               SET date = ?, time = ?, description = ?, animal_name = ?, animal_type = ?
               WHERE id = ?''',
            (date, time, description, animal_name, animal_type, appointment_id)
        )
        conn.commit()
        conn.close()
        return True

    def delete_appointment(self, appointment_id: int):
        """Delete an appointment by ID"""
        conn = sqlite3.connect('appointments.db')
        cursor = conn.cursor()
        cursor.execute(
            '''DELETE FROM appointments WHERE id = ?''',
            (appointment_id,)
        )
        conn.commit()
        conn.close()
        return True
