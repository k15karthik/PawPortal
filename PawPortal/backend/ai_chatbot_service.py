"""
AI-Powered Chatbot Backend for PawPortal
Uses OpenAI API for intelligent responses about zoo operations
"""
import os
from typing import Optional, List, Dict
import json


class AIChatBot:
    """
    AI-powered chatbot using OpenAI API
    Provides intelligent responses about zoo operations, animals, and staff
    """
    
    def __init__(self, api_client=None, ai_api_key: str = None):
        """
        Initialize AI chatbot
        
        Args:
            api_client: PawPortal API client for accessing zoo data
            ai_api_key: OpenAI API key (or set PAW_OPENAI_KEY env var)
        """
        self.name = "PawBot AI"
        self.api_client = api_client
        self.ai_api_key = ai_api_key or os.getenv("PAW_OPENAI_KEY")
        self.conversation_history = []
        
        # System prompt for the AI
        self.system_prompt = """You are PawBot, an intelligent assistant for PawPortal Zoo Management System.
You help zoo staff with:
- Animal care information and schedules
- Staff scheduling and coordination
- Event management
- Medical records and feeding schedules
- General zoo operations

Be helpful, professional, and concise. If you don't have specific data, provide general guidance.
Use emojis sparingly and professionally."""
        
        # Try to import OpenAI
        try:
            import openai
            self.has_openai = True
            if self.ai_api_key:
                self.client = openai.OpenAI(api_key=self.ai_api_key)
                print("✅ AI ChatBot initialized with OpenAI")
            else:
                self.has_openai = False
                print("⚠️ No OpenAI API key found. Using rule-based fallback.")
        except ImportError:
            self.has_openai = False
            print("⚠️ OpenAI not installed. Using rule-based fallback.")
    
    def get_reply(self, user_message: str, include_context: bool = True) -> str:
        """
        Get AI-powered reply to user message
        
        Args:
            user_message: User's message
            include_context: Whether to include zoo data context
            
        Returns:
            AI-generated response
        """
        if self.has_openai and self.ai_api_key:
            return self._get_ai_reply(user_message, include_context)
        else:
            return self._get_fallback_reply(user_message)
    
    def _get_ai_reply(self, user_message: str, include_context: bool = True) -> str:
        """Get reply from OpenAI API"""
        try:
            # Build context from zoo data
            context = ""
            if include_context and self.api_client:
                context = self._build_context()
            
            # Build messages for API
            messages = [{"role": "system", "content": self.system_prompt}]
            
            # Add context if available
            if context:
                messages.append({
                    "role": "system",
                    "content": f"Current zoo data:\n{context}"
                })
            
            # Add conversation history (last 5 messages)
            for msg in self.conversation_history[-5:]:
                messages.append(msg)
            
            # Add current message
            messages.append({"role": "user", "content": user_message})
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=200,
                temperature=0.7
            )
            
            ai_reply = response.choices[0].message.content
            
            # Store in conversation history
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": ai_reply})
            
            return ai_reply
            
        except Exception as e:
            print(f"Error getting AI reply: {e}")
            return self._get_fallback_reply(user_message)
    
    def _build_context(self) -> str:
        """Build context string from zoo data"""
        context_parts = []
        
        try:
            # Get dashboard stats
            stats = self.api_client.get_dashboard_stats()
            if stats:
                context_parts.append(
                    f"- Active animals: {stats.get('active_animals', 0)}\n"
                    f"- Events today: {stats.get('events_today', 0)}\n"
                    f"- Staff on duty: {stats.get('staff_on_duty', 0)}\n"
                    f"- Pending maintenance: {stats.get('pending_maintenance', 0)}\n"
                    f"- Unread notifications: {stats.get('unread_notifications', 0)}"
                )
        except:
            pass
        
        return "\n".join(context_parts) if context_parts else "No current data available"
    
    def _get_fallback_reply(self, user_message: str) -> str:
        """Rule-based fallback when AI is unavailable"""
        msg = user_message.lower()
        
        # Greetings
        if any(word in msg for word in ["hello", "hi", "hey", "greetings"]):
            return "Hello! I'm PawBot, your zoo management assistant. How can I help you today?"
        
        # Events
        elif "event" in msg or "appointment" in msg:
            if self.api_client:
                try:
                    stats = self.api_client.get_dashboard_stats()
                    if stats:
                        events = stats.get('events_today', 0)
                        return f"You have {events} event(s) scheduled for today. Check the Calendar for details!"
                except:
                    pass
            return "You can view and manage events in the Calendar screen."
        
        # Animals
        elif "animal" in msg:
            if self.api_client:
                try:
                    stats = self.api_client.get_dashboard_stats()
                    if stats:
                        count = stats.get('active_animals', 0)
                        return f"We have {count} active animals. Visit 'Animal Records' to see details!"
                except:
                    pass
            return "Check the Animal Records screen for information about our animals."
        
        # Schedule
        elif "schedule" in msg or "shift" in msg:
            if self.api_client:
                try:
                    stats = self.api_client.get_dashboard_stats()
                    if stats:
                        staff = stats.get('staff_on_duty', 0)
                        return f"Currently {staff} staff members on duty. View the Schedule screen for full details."
                except:
                    pass
            return "You can view and manage schedules in the Staff Schedule screen."
        
        # Feeding
        elif "feed" in msg or "food" in msg:
            return "Feeding schedules can be managed in the Animal Records section. Each animal has specific dietary requirements."
        
        # Medical
        elif "medical" in msg or "health" in msg or "vet" in msg:
            return "Medical records are accessible in the Animal Records section. Contact a veterinarian for specific health concerns."
        
        # Maintenance
        elif "maintenance" in msg or "repair" in msg:
            if self.api_client:
                try:
                    stats = self.api_client.get_dashboard_stats()
                    if stats:
                        pending = stats.get('pending_maintenance', 0)
                        return f"There are {pending} pending maintenance requests. Check the dashboard for details."
                except:
                    pass
            return "You can submit and track maintenance requests through the dashboard."
        
        # Help
        elif "help" in msg or "what can you do" in msg:
            return ("I can help you with:\n"
                   "• Events and appointments\n"
                   "• Animal information\n"
                   "• Staff schedules\n"
                   "• Feeding schedules\n"
                   "• Medical records\n"
                   "• Maintenance requests")
        
        # Goodbye
        elif any(word in msg for word in ["bye", "goodbye", "thanks", "thank you"]):
            return "You're welcome! Have a great day managing the zoo!"
        
        # Default
        else:
            return "I'm here to help with zoo management tasks. Ask me about animals, schedules, events, or say 'help' for more options!"
    
    def reset_conversation(self):
        """Reset conversation history"""
        self.conversation_history = []
        print("Conversation history cleared")
    
    def set_api_key(self, api_key: str):
        """Update OpenAI API key"""
        self.ai_api_key = api_key
        if api_key:
            try:
                import openai
                self.client = openai.OpenAI(api_key=api_key)
                self.has_openai = True
                print("✅ AI API key updated")
            except Exception as e:
                print(f"Error setting API key: {e}")


# Convenience function
def create_ai_chatbot(api_client=None, ai_api_key: str = None) -> AIChatBot:
    """
    Create AI chatbot instance
    
    Args:
        api_client: PawPortal API client
        ai_api_key: OpenAI API key
        
    Returns:
        AIChatBot instance
    """
    return AIChatBot(api_client=api_client, ai_api_key=ai_api_key)

