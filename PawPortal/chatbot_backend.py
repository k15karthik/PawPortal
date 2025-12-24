#Jesse Martinez

# chatbot_backend.py

"""
Smart chatbot that handles basic commands and integrates with backend data
It can handle requests for schedules, animals, appointments, etc.
"""

class ChatBot:
    def __init__(self, api_client=None):
        self.name = "PawBot"
        self.api_client = api_client

    def get_reply(self, user_message: str) -> str:
        """Return a text reply based on user input."""
        msg = user_message.lower()

        # Greetings
        if any(word in msg for word in ["hello", "hi", "hey"]):
            return "Hi there! 👋 I'm PawBot. How can I help you today?"

        # Ask about events
        elif "event" in msg or "appointment" in msg:
            return "What would you like to know about events? Try asking about 'upcoming events' or 'today's events'."

        # Ask about today's events/appointments
        elif "today" in msg and ("event" in msg or "appointment" in msg or "schedule" in msg):
            if self.api_client:
                try:
                    stats = self.api_client.get_dashboard_stats()
                    if stats:
                        events_today = stats.get('events_today', 0)
                        return f"You have {events_today} event(s) scheduled for today. Check the Calendar view for details!"
                except Exception:
                    pass
            return "You can view today's events in the Calendar screen."

        # Scheduling help
        elif "schedule" in msg or "shift" in msg:
            if self.api_client:
                try:
                    stats = self.api_client.get_dashboard_stats()
                    if stats:
                        staff_on_duty = stats.get('staff_on_duty', 0)
                        return f"Currently {staff_on_duty} staff member(s) on duty. View the full schedule in the Schedule screen to see shifts."
                except Exception:
                    pass
            return "You can view or update shifts in the Schedule screen."

        # Animal info
        elif "animal" in msg or "zoo" in msg:
            if self.api_client:
                try:
                    stats = self.api_client.get_dashboard_stats()
                    if stats:
                        active_animals = stats.get('active_animals', 0)
                        return f"We currently have {active_animals} active animal(s) in the system. Visit 'View Animal Records' for more details!"
                except Exception:
                    pass
            return "Our zoo has various animals. Visit the Animal Records section to see them all!"

        # Staff or contact info
        elif "staff" in msg or "contact" in msg:
            return "You can chat with staff directly or visit the Contact section. Use the 'STAFF CHAT' button to connect!"

        # Help / Assistance
        elif "help" in msg or "what can you do" in msg:
            return "I can help you with:\n• Event/appointment info\n• Today's schedule\n• Staff on duty\n• Animal information\n• General guidance"

        # Farewell
        elif any(word in msg for word in ["bye", "goodbye", "see you"]):
            return "Goodbye! 🐾 Have a wonderful day!"

        # Fallback
        else:
            return "I'm not sure I understand yet 🤔 — could you try rephrasing that? Or ask about events, schedules, or animals!"
