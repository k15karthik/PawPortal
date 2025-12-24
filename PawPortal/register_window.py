from pathlib import Path
import os
import requests

from kivy.app import App
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from fonts import FONT_NAME

from kivy.properties import BooleanProperty, StringProperty
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.uix.label import Label
from kivymd.uix.textfield import MDTextField
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.spinner import MDSpinner
from kivymd.uix.snackbar import Snackbar
from kivymd.uix.menu import MDDropdownMenu
from theme import Colors, Typography, Spacing


class RegisterScreen(MDScreen):
    """
    Centered registration form screen with underline-style inputs
    """
    username = StringProperty("")
    password = StringProperty("")
    registering = BooleanProperty(False)

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.role_menu = None
        self.selected_role = "animal_handler"  # Default role

        # Background color
        self.md_bg_color = Colors.DARKEST_GRAY

        # Main scrollable layout
        from kivymd.uix.scrollview import MDScrollView
        main_scroll = MDScrollView(do_scroll_x=False)
        self.add_widget(main_scroll)

        # Main vertical layout - centered form
        main_layout = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=Spacing.SPACING_LARGE,
            padding=[dp(40), dp(30)]
        )
        main_layout.bind(minimum_height=main_layout.setter('height'))
        main_scroll.add_widget(main_layout)

        # Top spacer
        main_layout.add_widget(Widget(size_hint_y=None, height=dp(20)))

        # Title
        title = Label(
            text='CREATE AN ACCOUNT',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_LARGE,
            color=Colors.LIGHT_GREEN,
            halign='center',
            valign='middle',
            size_hint=(1, None),
            height=dp(45)
        )
        title.bind(size=title.setter('text_size'))
        main_layout.add_widget(title)

        # Subtitle
        subtitle = Label(
            text='Complete all fields to create your staff account',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            color=Colors.LIGHT_GRAY,
            halign='center',
            valign='middle',
            size_hint=(1, None),
            height=dp(30)
        )
        subtitle.bind(size=subtitle.setter('text_size'))
        main_layout.add_widget(subtitle)

        # Spacer
        main_layout.add_widget(Widget(size_hint_y=None, height=dp(15)))

        # Username field
        username_label = Label(
            text='USERNAME',
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='bottom',
            size_hint=(1, None),
            height=dp(14)
        )
        username_label.bind(size=username_label.setter('text_size'))
        main_layout.add_widget(username_label)

        self.username_field = MDTextField(
            hint_text="",
            mode="rectangle",
            size_hint=(1, None),
            height=dp(40),
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            text_color_normal=Colors.LIGHT_GRAY,
            text_color_focus=Colors.WHITE,
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            hint_text_color_normal=Colors.MEDIUM_GRAY,
            hint_text_color_focus=Colors.LIGHT_GRAY,
            text=""
        )
        main_layout.add_widget(self.username_field)

        # Email field
        email_label = Label(
            text='EMAIL',
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='bottom',
            size_hint=(1, None),
            height=dp(14)
        )
        email_label.bind(size=email_label.setter('text_size'))
        main_layout.add_widget(email_label)

        self.email_field = MDTextField(
            hint_text="",
            mode="rectangle",
            size_hint=(1, None),
            height=dp(40),
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            text_color_normal=Colors.LIGHT_GRAY,
            text_color_focus=Colors.WHITE,
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            hint_text_color_normal=Colors.MEDIUM_GRAY,
            hint_text_color_focus=Colors.LIGHT_GRAY,
            text=""
        )
        main_layout.add_widget(self.email_field)

        # First name field
        first_name_label = Label(
            text='FIRST NAME',
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='bottom',
            size_hint=(1, None),
            height=dp(14)
        )
        first_name_label.bind(size=first_name_label.setter('text_size'))
        main_layout.add_widget(first_name_label)

        self.first_name_field = MDTextField(
            hint_text="",
            mode="rectangle",
            size_hint=(1, None),
            height=dp(40),
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            text_color_normal=Colors.LIGHT_GRAY,
            text_color_focus=Colors.WHITE,
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            hint_text_color_normal=Colors.MEDIUM_GRAY,
            hint_text_color_focus=Colors.LIGHT_GRAY,
            text=""
        )
        main_layout.add_widget(self.first_name_field)

        # Last name field
        last_name_label = Label(
            text='LAST NAME',
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='bottom',
            size_hint=(1, None),
            height=dp(14)
        )
        last_name_label.bind(size=last_name_label.setter('text_size'))
        main_layout.add_widget(last_name_label)

        self.last_name_field = MDTextField(
            hint_text="",
            mode="rectangle",
            size_hint=(1, None),
            height=dp(40),
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            text_color_normal=Colors.LIGHT_GRAY,
            text_color_focus=Colors.WHITE,
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            hint_text_color_normal=Colors.MEDIUM_GRAY,
            hint_text_color_focus=Colors.LIGHT_GRAY,
            text=""
        )
        main_layout.add_widget(self.last_name_field)

        # Password field
        password_label = Label(
            text='PASSWORD',
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='bottom',
            size_hint=(1, None),
            height=dp(14)
        )
        password_label.bind(size=password_label.setter('text_size'))
        main_layout.add_widget(password_label)

        self.password_field = MDTextField(
            hint_text="",
            mode="rectangle",
            password=True,
            size_hint=(1, None),
            height=dp(40),
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            text_color_normal=Colors.LIGHT_GRAY,
            text_color_focus=Colors.WHITE,
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            hint_text_color_normal=Colors.MEDIUM_GRAY,
            hint_text_color_focus=Colors.LIGHT_GRAY,
            text=""
        )
        main_layout.add_widget(self.password_field)

        # Role selection
        role_label = Label(
            text='ROLE',
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='bottom',
            size_hint=(1, None),
            height=dp(14)
        )
        role_label.bind(size=role_label.setter('text_size'))
        main_layout.add_widget(role_label)

        self.role_button = MDRaisedButton(
            text="Animal Handler",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint=(1, None),
            height=dp(40),
            md_bg_color=Colors.MEDIUM_GRAY,
            text_color=Colors.WHITE,
            on_release=self.open_role_menu
        )
        main_layout.add_widget(self.role_button)

        # Spacer before button
        main_layout.add_widget(Widget(size_hint_y=None, height=dp(10)))

        # Register button
        self.register_btn = MDRaisedButton(
            text="CREATE ACCOUNT",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.DARK_GREEN,
            text_color=Colors.WHITE,
            disabled=True
        )
        self.register_btn.bind(on_release=lambda *_: self._do_register())
        main_layout.add_widget(self.register_btn)

        # Login link
        login_link_container = MDBoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height=dp(30),
            spacing=dp(5)
        )

        already_label = Label(
            text='Already have an account?',
            font_name=Typography.FONT_NAME,
            font_size='13sp',
            color=Colors.MEDIUM_GRAY,
            halign='center',
            valign='middle',
            size_hint=(1, 1)
        )
        already_label.bind(size=already_label.setter('text_size'))

        login_btn = MDFlatButton(
            text='Login',
            font_name=Typography.FONT_NAME,
            font_size='13sp',
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            size_hint=(None, 1),
            width=dp(60),
            on_release=lambda x: self.app.go("login") if self.app else None
        )

        login_link_container.add_widget(already_label)
        login_link_container.add_widget(login_btn)
        main_layout.add_widget(login_link_container)

        # Bottom spacer
        main_layout.add_widget(Widget(size_hint_y=None, height=dp(20)))

        # Spinner overlay
        self.spinner = MDSpinner(
            size_hint=(None, None),
            size=(dp(46), dp(46)),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            active=False,
            opacity=0,
            color=Colors.LIGHT_GREEN
        )
        spinner_anchor = AnchorLayout(anchor_x="center", anchor_y="center")
        spinner_anchor.add_widget(self.spinner)
        self.add_widget(spinner_anchor)

        # Field bindings
        def _toggle_btn(*_):
            has_text = bool(
                self.username_field.text and
                self.password_field.text and
                self.email_field.text and
                self.first_name_field.text and
                self.last_name_field.text
            )
            self.register_btn.disabled = not has_text
            if has_text:
                self.register_btn.md_bg_color = Colors.LIGHT_GREEN
                self.register_btn.text_color = Colors.DARKEST_GRAY
            else:
                self.register_btn.md_bg_color = Colors.DARK_GREEN
                self.register_btn.text_color = Colors.WHITE

        self.username_field.bind(text=_toggle_btn)
        self.password_field.bind(text=_toggle_btn)
        self.email_field.bind(text=_toggle_btn)
        self.first_name_field.bind(text=_toggle_btn)
        self.last_name_field.bind(text=_toggle_btn)

        # Backend config
        self.api_base = os.getenv("PAW_API_BASE", "http://34.225.66.230").strip()

        # Create role menu
        self._create_role_menu()

    def _create_role_menu(self):
        """Create dropdown menu for role selection"""
        roles = [
            ("Animal Handler", "animal_handler"),
            ("Veterinarian", "veterinarian"),
            ("Event Coordinator", "event_coordinator"),
            ("Facility Manager", "facility_manager"),
            ("Admin", "admin")
        ]

        menu_items = [
            {
                "text": role_name,
                "viewclass": "OneLineListItem",
                "on_release": lambda x=role_value, y=role_name: self.select_role(x, y)
            } for role_name, role_value in roles
        ]

        self.role_menu = MDDropdownMenu(
            caller=self.role_button,
            items=menu_items,
            width_mult=4
        )

    def open_role_menu(self, instance):
        """Open the role selection menu"""
        if self.role_menu:
            self.role_menu.open()

    def select_role(self, role_value, role_name):
        """Handle role selection"""
        self.selected_role = role_value
        self.role_button.text = role_name
        if self.role_menu:
            self.role_menu.dismiss()

    def _set_busy(self, busy: bool):
        self.registering = busy
        self.spinner.active = busy
        self.spinner.opacity = 1 if busy else 0
        has_text = bool(
            self.username_field.text and
            self.password_field.text and
            self.email_field.text and
            self.first_name_field.text and
            self.last_name_field.text
        )
        self.register_btn.disabled = busy or not has_text
        if busy or not has_text:
            self.register_btn.md_bg_color = Colors.DARK_GREEN
            self.register_btn.text_color = Colors.WHITE
        else:
            self.register_btn.md_bg_color = Colors.LIGHT_GREEN
            self.register_btn.text_color = Colors.DARKEST_GRAY

    def show_error_message(self, message: str):
        from kivymd.uix.label import MDLabel
        snackbar = Snackbar(
            snackbar_x="10dp",
            snackbar_y="10dp",
            size_hint_x=(self.width - 20) / self.width,
            bg_color=(0.8, 0.2, 0.2, 0.9)
        )
        snackbar.add_widget(MDLabel(text=message, font_name=Typography.FONT_NAME))
        snackbar.open()

    def show_success_message(self, message: str):
        from kivymd.uix.label import MDLabel
        snackbar = Snackbar(
            snackbar_x="10dp",
            snackbar_y="10dp",
            size_hint_x=(self.width - 20) / self.width,
            bg_color=(0.2, 0.7, 0.2, 0.9)
        )
        snackbar.add_widget(MDLabel(text=message, font_name=Typography.FONT_NAME))
        snackbar.open()

    def _do_register(self):
        username = self.username_field.text
        password = self.password_field.text
        email = self.email_field.text
        first_name = self.first_name_field.text
        last_name = self.last_name_field.text
        role = self.selected_role

        self.try_register(username, password, email, first_name, last_name, role)

    def try_register(self, username, password, email, first_name, last_name, role):
        self._set_busy(True)

        if self.api_base:
            url = f"{self.api_base.rstrip('/')}/api/auth/register"
            try:
                resp = requests.post(url, json={
                    "username": username,
                    "password": password,
                    "email": email,
                    "first_name": first_name,
                    "last_name": last_name,
                    "role": role
                }, timeout=10)

                if resp.status_code == 201:
                    print(f"Registration successful for user: {username}")
                    self._set_busy(False)
                    self.show_success_message("Account created successfully! Please login.")
                    # Navigate to login after short delay
                    from kivy.clock import Clock
                    Clock.schedule_once(lambda dt: self.app.go("login") if self.app else None, 2)
                    return True

                elif resp.status_code == 409:
                    print("Registration failed - username already exists")
                    self._set_busy(False)
                    self.show_error_message("Username already exists")
                    return False
                else:
                    error_detail = resp.text if hasattr(resp, 'text') else "Unknown error"
                    print(f"Registration failed - API error {resp.status_code}: {error_detail}")
                    self._set_busy(False)
                    self.show_error_message(f"Registration failed (API {resp.status_code})")
                    return False
            except requests.RequestException as e:
                print(f"Registration failed - network error: {e}")
                self._set_busy(False)
                print("Falling back to local database registration...")
                # Fall through to local DB registration
        else:
            print(f"No API base configured, using local database")

        # Fallback to local DB
        try:
            from backend.database_config import DatabaseConfig
            db_config = DatabaseConfig()
            success, message = db_config.register_user(
                username, password, email, first_name, last_name, role
            )

            if success:
                print(f"Registration successful for user: {username} (Direct DB)")
                self._set_busy(False)
                self.show_success_message("Account created successfully! Please login.")
                from kivy.clock import Clock
                Clock.schedule_once(lambda dt: self.app.go("login") if self.app else None, 2)
                return True

            # Handle specific error messages
            error_messages = {
                "username_exists": "Username already exists. Please choose another.",
                "email_exists": "Email already registered. Please use another.",
                "duplicate_entry": "This username or email is already in use.",
                "connection_failed": "Database connection failed. Please check your connection.",
                "error": "Registration failed. Please try again."
            }

            error_msg = error_messages.get(message, f"Registration failed: {message}")
            print(f"Registration failed: {error_msg}")
            self._set_busy(False)
            self.show_error_message(error_msg)
            return False

        except Exception as e:
            print(f"Unexpected error during registration: {e}")
            self._set_busy(False)
            self.show_error_message(f"Unexpected error: {str(e)}")
            return False
