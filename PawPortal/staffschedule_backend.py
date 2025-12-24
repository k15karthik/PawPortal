import csv
import os
from typing import List, Dict, Optional


class ScheduleBackend:
    """
    Handles all reading and writing to the staff schedule CSV file and API
    Supports role-based permissions and CRUD operations
    """

    def __init__(self, filename = "staff_schedule.csv", api_client=None, user_role: str = "staff"):
        """
        Initialize schedule backend
        
        Args:
            filename: CSV file for local storage
            api_client: Optional API client for server integration
            user_role: Current user's role for permissions
        """
        self.filename = filename
        self.api_client = api_client
        self.user_role = user_role
        
        # If the file does not exist, create it with headers
        if not os.path.exists(self.filename):
            with open(self.filename, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['Name', 'Role', 'Animal' ,'Location', 'Date', 'Shift Start', 'Shift End']) # Header

    def load_schedule(self, date: str = None, staff_name: str = None) -> List[Dict]:
        """
        Loads schedule from API or CSV with optional filters
        
        Args:
            date: Filter by date (YYYY-MM-DD)
            staff_name: Filter by staff name
            
        Returns:
            List of schedule dictionaries
        """
        # Try API first
        if self.api_client:
            try:
                schedules = self.api_client.get_staff_schedules(date=date, limit=100)
                # Check for None (error) vs empty list (valid no results)
                if schedules is not None:
                    entries = []
                    for sched in schedules:
                        entry = {
                            "Name": f"{sched.get('first_name', '')} {sched.get('last_name', '')}".strip(),
                            "Role": sched.get('role', 'staff').replace('_', ' ').title(),
                            "Animal": sched.get('assigned_area', 'General'),
                            "Location": sched.get('assigned_area', 'N/A'),
                            "Date": str(sched.get('schedule_date', '')),
                            "Shift Start": str(sched.get('shift_start', '')),
                            "Shift End": str(sched.get('shift_end', ''))
                        }
                        entries.append(entry)
                    
                    if staff_name:
                        entries = [e for e in entries if staff_name.lower() in e['Name'].lower()]
                    
                    return entries  # Return even if empty list
            except Exception as e:
                print(f"Error loading from API: {e}")
        
        # Fallback to CSV
        if not os.path.exists(self.filename):
            return []
        
        with open(self.filename, newline = "") as file:
            reader = csv.DictReader(file)
            entries = list(reader)
            
            # Apply filters
            if date:
                entries = [e for e in entries if e.get('Date') == date]
            if staff_name:
                entries = [e for e in entries if staff_name.lower() in e.get('Name', '').lower()]
            
            return entries
    
    def can_edit(self) -> bool:
        """Check if current user can edit schedules based on role"""
        allowed_roles = ['admin', 'facility_manager', 'event_coordinator']
        return self.user_role in allowed_roles
    
    def add_entry(self, name, role, animal, location, date, shift_start, shift_end):
        """
        Appends a new entry to the schedule (API or CSV)
        
        Returns:
            bool: True if successful, False if duplicate or error
        """
        # Check permissions
        if not self.can_edit():
            print(f"Permission denied: {self.user_role} cannot add schedules")
            return False
        
        # Check for duplicate
        existing = self.load_schedule(date=date)
        for row in existing:
            if (row.get("Name") == name and 
                row.get("Date") == date and 
                row.get("Shift Start") == shift_start and 
                row.get("Shift End") == shift_end):
                return False
        
        # Try API first
        if self.api_client:
            try:
                # TODO: Get staff_id from name
                schedule_data = {
                    "staff_id": 1,  # Placeholder - should lookup by name
                    "schedule_date": date,
                    "shift_start": shift_start,
                    "shift_end": shift_end,
                    "assigned_area": location,
                    "notes": f"{role} - {animal}"
                }
                result = self.api_client.create_staff_schedule(schedule_data)
                if result:
                    print(f"Schedule created via API: {result}")
                    return True
            except Exception as e:
                print(f"Error creating schedule via API: {e}")
        
        # Fallback to CSV
        with open(self.filename, "a", newline = "") as file:
            writer = csv.writer(file)
            writer.writerow([name, role, animal, location, date, shift_start, shift_end])
        return True

    def update_entry(self, old_entry: Dict, new_data: Dict) -> bool:
        """
        Update an existing schedule entry
        
        Args:
            old_entry: Original entry to update
            new_data: New data for the entry
            
        Returns:
            bool: True if successful
        """
        if not self.can_edit():
            print(f"Permission denied: {self.user_role} cannot update schedules")
            return False
        
        # Try API first
        if self.api_client:
            try:
                # TODO: Implement update via API
                print("API update not yet implemented, using CSV")
            except Exception as e:
                print(f"Error updating via API: {e}")
        
        # Update in CSV
        rows = self.load_schedule()
        updated = False
        
        for row in rows:
            if (row.get("Name") == old_entry.get("Name") and 
                row.get("Date") == old_entry.get("Date") and
                row.get("Shift Start") == old_entry.get("Shift Start")):
                # Update fields
                row.update(new_data)
                updated = True
                break
        
        if updated:
            self._save_entries(rows)
        
        return updated
    
    def delete_entry(self, entry: Dict) -> bool:
        """
        Delete a schedule entry
        
        Args:
            entry: Entry to delete
            
        Returns:
            bool: True if successful
        """
        if not self.can_edit():
            print(f"Permission denied: {self.user_role} cannot delete schedules")
            return False
        
        # Try API first
        if self.api_client:
            try:
                # TODO: Implement delete via API
                print("API delete not yet implemented, using CSV")
            except Exception as e:
                print(f"Error deleting via API: {e}")
        
        # Delete from CSV
        rows = self.load_schedule()
        original_count = len(rows)
        
        rows = [
            row for row in rows
            if not (row.get("Name") == entry.get("Name") and 
                   row.get("Date") == entry.get("Date") and
                   row.get("Shift Start") == entry.get("Shift Start"))
        ]
        
        if len(rows) < original_count:
            self._save_entries(rows)
            return True
        
        return False
            
    def _save_entries(self, rows):
        """
        Saves the entire list of entries back to the CSV file.
        """
        with open(self.filename, "w", newline = "") as file:
            writer = csv.DictWriter(file, fieldnames = ["Name", "Role", "Animal", "Location", "Date", "Shift Start", "Shift End"])
            writer.writeheader()
            writer.writerows(rows)
