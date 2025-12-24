from kivy.metrics import dp
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, Rectangle, Ellipse

from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.snackbar import Snackbar

from api_client import create_api_client


class ProfileScreen(MDScreen):
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.is_editing = False
        self.field_widgets = {}
        self.api_client = None

        # Theme colors (match Dashboard)
        self._bg = (0.10, 0.12, 0.12, 1)
        self._sidebar = (0.14, 0.16, 0.16, 1)
        self._accent = (0.605, 0.883, 0.616, 1)
        self._text_light = (1, 1, 1, 1)
        self._text_muted = (0.8, 0.8, 0.8, 1)
        self._divider = (0.605, 0.883, 0.616, 0.4)

        # User info
        self.user_data = {
            "First Name": "Admin",
            "Last Name": "User",
            "Email": "admin_user@pawportal.com",
            "Phone": "+1 (312) 555-4821",
            "Department": "Animal Care",
            "Role": "Caretaker",
        }

        self.md_bg_color = self._bg
        self.build_ui()
    
    def on_enter(self):
        """Called when screen is entered - load user data from API"""
        if self.app and hasattr(self.app, 'auth_token') and self.app.auth_token:
            self.api_client = create_api_client(self.app)
            self.load_user_data()
    
    def load_user_data(self):
        """Load user data from API"""
        if not self.api_client:
            return
        
        try:
            user_info = self.api_client.get_current_user()
            
            if user_info:
                # Update user_data with API response
                self.user_data = {
                    "First Name": user_info.get('first_name', 'N/A'),
                    "Last Name": user_info.get('last_name', 'N/A'),
                    "Email": user_info.get('email', 'N/A'),
                    "Phone": user_info.get('phone_number', 'N/A') or 'Not set',
                    "Department": user_info.get('department', 'N/A') or 'Not set',
                    "Role": user_info.get('role', 'staff').replace('_', ' ').title(),
                }
                
                # Rebuild UI with fresh data
                self.build_ui()
                print(f"Loaded profile data for {user_info.get('username')}")
        except Exception as e:
            print(f"Error loading profile data: {e}")
            self.show_snackbar(f"Error loading profile: {str(e)[:50]}")
    
    def show_snackbar(self, message):
        """Show a snackbar message"""
        snackbar = Snackbar(text=message, duration=2)
        snackbar.open()

    # ---------------------------------------------------------
    def build_ui(self):
        self.clear_widgets()
        main_layout = MDBoxLayout(orientation="horizontal")

        # ---------- Sidebar ----------
        left_sidebar = MDBoxLayout(
            orientation="vertical",
            size_hint=(0.3, 1),
            padding=dp(20),
            spacing=dp(15),
            md_bg_color=self._sidebar,
        )

        buttons = [
            ("Dashboard", "dashboard"),
            ("Profile", "profile"),
            ("Chat With Staff", "chat"),
            ("View Calendar", "calendar"),
            ("View Enclosures", "view enclosures"),
            ("View Animal Records", "records"),
            ("View Staff Schedule", "staff schedule"),
        ]
        for text, screen in buttons:
            btn = MDRaisedButton(
                text=text,
                font_name="BebasNeue",
                font_size="18sp",
                size_hint=(1, None),
                height=dp(50),
                md_bg_color=(0.325, 0.478, 0.353, 1),
                text_color=self._text_light,
                on_release=lambda _, s=screen: self.app.go(s),
            )
            left_sidebar.add_widget(btn)

        left_sidebar.add_widget(Widget())

        logout_btn = MDRaisedButton(
            text="Logout",
            font_name="BebasNeue",
            font_size="18sp",
            size_hint=(1, None),
            height=dp(50),
            md_bg_color=(0.8, 0.2, 0.2, 1),
            text_color=self._text_light,
            on_release=lambda _: self.app.go("login"),
        )
        left_sidebar.add_widget(logout_btn)

        # ---------- Right content ----------
        scroll = ScrollView(size_hint=(0.7, 1))
        content = MDBoxLayout(
            orientation="vertical",
            padding=[dp(30), dp(20), dp(30), dp(20)],
            spacing=dp(10),
            size_hint_y=None,
        )
        content.bind(minimum_height=content.setter("height"))

        # ========== CENTERED HEADER SECTION ==========
        header = MDBoxLayout(
            orientation="vertical",
            size_hint=(1, None),
            height=dp(250),
            spacing=dp(15),
            padding=[0, dp(20), 0, 0],
        )

        # Circular Profile Photo (centered, no upload button)
        photo_container = MDBoxLayout(
            size_hint=(None, None),
            size=(dp(160), dp(160)),
            pos_hint={"center_x": 0.5},
        )
        
        # Create circular placeholder with canvas
        profile_circle = Widget(size_hint=(1, 1))
        with profile_circle.canvas.before:
            Color(0.6, 0.6, 0.6, 1)  # Gray color
            from kivy.graphics import Ellipse
            ellipse = Ellipse(pos=profile_circle.pos, size=profile_circle.size)
            profile_circle.bind(
                pos=lambda instance, value: setattr(ellipse, 'pos', value),
                size=lambda instance, value: setattr(ellipse, 'size', value)
            )
        
        photo_container.add_widget(profile_circle)
        header.add_widget(photo_container)

        # Username Label (centered)
        username_label = MDLabel(
            text=f"Username: {getattr(self.app, 'username', 'admin_user')}",
            font_name="BebasNeue",
            font_size="18sp",
            theme_text_color="Custom",
            text_color=self._accent,
            halign="center",
            size_hint=(1, None),
            height=dp(30),
        )
        header.add_widget(username_label)

        # Add spacing before divider
        header.add_widget(Widget(size_hint=(1, None), height=dp(10)))

        content.add_widget(header)

        # Divider (80% width, centered)
        divider_container = MDBoxLayout(
            size_hint=(0.8, None),
            height=dp(1),
            pos_hint={"center_x": 0.5},
        )
        with divider_container.canvas.before:
            Color(*self._divider)
            Rectangle(pos=divider_container.pos, size=divider_container.size)
        divider_container.bind(
            pos=lambda _, pos: setattr(divider_container.canvas.before.children[-1], 'pos', pos),
            size=lambda _, size: setattr(divider_container.canvas.before.children[-1], 'size', size)
        )
        content.add_widget(divider_container)

        # Section title (centered)
        content.add_widget(
            MDLabel(
                text="Profile Information",
                font_name="BebasNeue",
                font_size="24sp",
                theme_text_color="Custom",
                text_color=self._text_muted,
                halign="center",
                size_hint_y=None,
                height=dp(40),
            )
        )
        # ========== END CENTERED HEADER SECTION ==========

        # Fields
        self.field_layout = MDBoxLayout(
            orientation="vertical",
            spacing=dp(10),
            size_hint_y=None,
        )
        self.field_layout.bind(minimum_height=self.field_layout.setter("height"))
        self.populate_fields()
        content.add_widget(self.field_layout)

        # Centered buttons
        self.button_row = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(60),
            spacing=dp(20),
            padding=[0, dp(10), 0, 0],
        )

        self.edit_btn = MDRaisedButton(
            text="Edit Profile",
            font_name="BebasNeue",
            font_size="18sp",
            md_bg_color=self._accent,
            text_color=(0.15, 0.18, 0.18, 1),
            on_release=self.toggle_edit_mode,
        )

        self.back_btn = MDFlatButton(
            text="< Back",
            font_name="BebasNeue",
            font_size="16sp",
            theme_text_color="Custom",
            text_color=self._accent,
            on_release=lambda _: self.app.go("dashboard"),
        )

        self.button_row.add_widget(Widget())
        self.button_row.add_widget(self.back_btn)
        self.button_row.add_widget(self.edit_btn)
        self.button_row.add_widget(Widget())

        content.add_widget(self.button_row)
        scroll.add_widget(content)

        main_layout.add_widget(left_sidebar)
        main_layout.add_widget(scroll)
        self.add_widget(main_layout)

    # ---------------------------------------------------------
    def populate_fields(self):
        """Render all profile fields with subtle green dividers."""
        self.field_layout.clear_widgets()
        self.field_widgets.clear()

        items = list(self.user_data.items())
        for i, (label, value) in enumerate(items):
            field_box = MDBoxLayout(
                orientation="vertical",
                size_hint_y=None,
                height=dp(75),
                spacing=dp(6),
            )

            label_widget = MDLabel(
                text=label,
                font_name="BebasNeue",
                font_size="18sp",
                theme_text_color="Custom",
                text_color=self._accent,
                halign="left",
            )
            field_box.add_widget(label_widget)

            if self.is_editing:
                field = MDTextField(
                    text=value,
                    font_name="BebasNeue",
                    size_hint_x=1,
                    mode="rectangle",
                    line_color_normal=self._divider,
                    line_color_focus=self._accent,
                    text_color_normal=self._text_light,
                    text_color_focus=self._text_light,
                )
                self.field_widgets[label] = field
                field_box.add_widget(field)
            else:
                val_widget = MDLabel(
                    text=value,
                    font_name="BebasNeue",
                    font_size="18sp",
                    theme_text_color="Custom",
                    text_color=self._text_light,
                    halign="left",
                )
                self.field_widgets[label] = val_widget
                field_box.add_widget(val_widget)

            self.field_layout.add_widget(field_box)

    # ---------------------------------------------------------
    def toggle_edit_mode(self, *args):
        """Toggle between view and edit mode."""
        if not self.is_editing:
            # Entering edit mode
            self.is_editing = True
            self.edit_btn.text = "Save Changes"
            
        else:
            # Leaving edit mode (Save Changes was clicked)
            self.save_changes()
            
            # Reset state back to view mode
            self.is_editing = False
            self.edit_btn.text = "Edit Profile"

        # Always refresh the fields after mode change
        self.populate_fields()

    def save_changes(self):
        """Commit edited text fields into user_data."""
        # Save text fields
        for label, widget in self.field_widgets.items():
            if isinstance(widget, MDTextField):
                self.user_data[label] = widget.text.strip()
        
        self.show_snackbar("Profile updated!")