import os
os.environ["KIVY_TEXT"] = "pil"  # force PIL provider before any kivy import

from fonts import FONT_NAME

# import libraries and other files that we are using
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.core.window import Window
from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager

# Set window size
Window.size = (1400, 850)

#import other files
from login_window import LoginScreen
from register_window import RegisterScreen
from dashboard_screen import DashboardScreen
from chat_screen import ChatScreen, ConversationsListScreen  # Add this import
from schedule_screen import ScheduleScreen  # Add this import
from view_enclosures_screen import ViewEnclosuresScreen
from profile_screen import ProfileScreen
from animal_records_screen import AnimalRecordsScreen  # Import the AnimalRecordsScreen

# main app class
class PawPortal(MDApp):

    #track the current user
    curr_user = StringProperty("") # unknown user for now

    """
    This is called once to build the UI
    """
    def build(self):
        sm = MDScreenManager()
        # Create screens with a reference to this app instance
        login_screen = LoginScreen(name = "login", app=self)
        register_screen = RegisterScreen(name = "register", app=self)
        dashboard_screen = DashboardScreen(name = "dashboard", app=self)
        chat_screen = ChatScreen(name = "chat", app=self)  # Add this line
        conversations_screen = ConversationsListScreen(name = "conversations", app=self)  # Add this line
        scheduling_screen = ScheduleScreen(name = "staff schedule", app=self)  # Add this line
        view_enclosures_screen = ViewEnclosuresScreen(name="view enclosures", app=self)
        profile_screen = ProfileScreen(name="profile", app=self)
        animal_records_screen = AnimalRecordsScreen(name="animal records", app=self)

        # Keep a reference for cross-wiring after login
        self.dashboard_screen = dashboard_screen
        self.chat_screen = chat_screen
        self.conversations_screen = conversations_screen

        # Wire chat screen reference to conversations screen
        conversations_screen.chat_screen = chat_screen

        sm.add_widget(login_screen)
        sm.add_widget(register_screen)
        sm.add_widget(dashboard_screen)
        sm.add_widget(chat_screen)  # Add this line
        sm.add_widget(conversations_screen)  # Add this line
        sm.add_widget(scheduling_screen)  # Add this line
        sm.add_widget(view_enclosures_screen)
        sm.add_widget(profile_screen)
        sm.add_widget(animal_records_screen)  # Add this line
        
        sm.current = "login"
        return sm
    
    def go(self, screen_name: str):
        if self.root:
            self.root.current = screen_name

    

if __name__ == "__main__":
    PawPortal().run()