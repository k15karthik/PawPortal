# login_window.py
from pathlib import Path
import os
import requests

from kivy.app import App
from kivy.graphics import Color, Rectangle, RoundedRectangle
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
from theme import Colors, Typography, Spacing, ButtonStyles

# Your DB config
from backend.database_config import DatabaseConfig


class LoginScreen(MDScreen):
    """
    Two-column login screen with branding on left, form on right
    """
    username = StringProperty("")
    password = StringProperty("")
    signing_in = BooleanProperty(False)

    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app

        # ---------- Background color ----------
        self.md_bg_color = Colors.DARKEST_GRAY

        # ---------- Main horizontal layout (two columns) ----------
        main_layout = MDBoxLayout(orientation='horizontal')
        self.add_widget(main_layout)

        # ========== LEFT COLUMN - Branding ==========
        left_column = MDBoxLayout(
            orientation='vertical',
            size_hint=(0.5, 1),
            padding=dp(60),
            spacing=Spacing.SPACING_XLARGE
        )

        # Decorative background for left column
        with left_column.canvas.before:
            Color(*Colors.DARK_GRAY)
            self._left_bg = Rectangle(pos=left_column.pos, size=left_column.size)
        left_column.bind(pos=self._update_left_bg, size=self._update_left_bg)

        # Logo
        logo_container = AnchorLayout(
            anchor_x='left',
            anchor_y='top',
            size_hint=(1, None),
            height=dp(180)
        )
        logo_path = Path(__file__).with_name("assets") / "pawportal_logo.png"
        logo = Image(
            source=str(logo_path),
            allow_stretch=True,
            keep_ratio=True,
            size_hint=(None, None),
            size=(dp(160), dp(160))
        )
        logo_container.add_widget(logo)
        left_column.add_widget(logo_container)

        # Spacer
        left_column.add_widget(Widget(size_hint_y=0.15))

        # Main title
        title = Label(
            text='Welcome to\nPawPortal',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_LARGE,
            color=Colors.LIGHT_GREEN,
            halign='left',
            valign='middle',
            size_hint=(1, None),
            height=dp(120)
        )
        title.bind(size=title.setter('text_size'))
        left_column.add_widget(title)

        # Subtitle
        subtitle = Label(
            text='Streamline your pet care management\nwith our comprehensive staff portal',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='top',
            size_hint=(1, None),
            height=dp(80)
        )
        subtitle.bind(size=subtitle.setter('text_size'))
        left_column.add_widget(subtitle)

        # Bottom spacer
        left_column.add_widget(Widget(size_hint_y=0.5))

        # Trademark
        trademark = Label(
            text='RUNTIME REBELS™',
            font_name=Typography.FONT_NAME,
            font_size=Typography.CAPTION,
            color=(0.565, 0.584, 0.565, 0.6),
            halign='left',
            valign='bottom',
            size_hint=(1, None),
            height=dp(30)
        )
        trademark.bind(size=trademark.setter('text_size'))
        left_column.add_widget(trademark)

        # ========== RIGHT COLUMN - Login Form ========== 
        right_column = MDBoxLayout(
            orientation='vertical',
            size_hint=(0.5, 1),
            padding=dp(80),
            spacing=dp(0)
        )

        # Spacer to center form
        right_column.add_widget(Widget(size_hint_y=0.25))

        # Form container
        form_container = MDBoxLayout(
            orientation='vertical',
            size_hint=(1, None),
            height=dp(380),
            spacing=dp(18)
        )

        # Form title
        form_title = Label(
            text='STAFF LOGIN',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_MEDIUM,
            color=Colors.LIGHT_GREEN,
            halign='left',
            valign='middle',
            size_hint=(1, None),
            height=dp(45)
        )
        form_title.bind(size=form_title.setter('text_size'))
        form_container.add_widget(form_title)

        # Subtitle
        form_subtitle = Label(
            text='Enter your credentials to access the portal',
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='top',
            size_hint=(1, None),
            height=dp(25)
        )
        form_subtitle.bind(size=form_subtitle.setter('text_size'))
        form_container.add_widget(form_subtitle)

        # Spacer
        form_container.add_widget(Widget(size_hint_y=None, height=dp(10)))

        # Username field
        username_label = Label(
            text='Username',
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='bottom',
            size_hint=(1, None),
            height=dp(20)
        )
        username_label.bind(size=username_label.setter('text_size'))
        form_container.add_widget(username_label)

        self.username_field = MDTextField(
            hint_text="Enter your username",
            mode="rectangle",
            size_hint=(1, None),
            height=dp(56),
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
        form_container.add_widget(self.username_field)

        # Password field
        password_label = Label(
            text='Password',
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='bottom',
            size_hint=(1, None),
            height=dp(20)
        )
        password_label.bind(size=password_label.setter('text_size'))
        form_container.add_widget(password_label)

        self.password_field = MDTextField(
            hint_text="Enter your password",
            mode="rectangle",
            password=True,
            size_hint=(1, None),
            height=dp(56),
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
        form_container.add_widget(self.password_field)

        # Demo credentials hint
        demo_hint = Label(
            text='Demo credentials: admin / admin123',
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            color=Colors.MEDIUM_GRAY,
            halign='left',
            valign='middle',
            size_hint=(1, None),
            height=dp(20)
        )
        demo_hint.bind(size=demo_hint.setter('text_size'))
        form_container.add_widget(demo_hint)

        # Register link
        register_link_container = MDBoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height=dp(30),
            spacing=dp(5)
        )

        no_account_label = Label(
            text="Don't have an account?",
            font_name=Typography.FONT_NAME,
            font_size='13sp',
            color=Colors.MEDIUM_GRAY,
            halign='right',
            valign='middle',
            size_hint=(0.6, 1)
        )
        no_account_label.bind(size=no_account_label.setter('text_size'))

        register_btn_link = MDFlatButton(
            text='Register',
            font_name=Typography.FONT_NAME,
            font_size='13sp',
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            size_hint=(0.4, 1),
            on_release=lambda x: self.app.go("register") if self.app else None
        )

        register_link_container.add_widget(no_account_label)
        register_link_container.add_widget(register_btn_link)
        form_container.add_widget(register_link_container)

        # Small spacer before button
        form_container.add_widget(Widget(size_hint_y=None, height=dp(10)))

        # Login button
        self.login_btn = MDRaisedButton(
            text="LOGIN",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.DARK_GREEN,
            text_color=Colors.WHITE,
            disabled=True,
            elevation=2
        )
        form_container.add_widget(self.login_btn)

        # Close App button
        close_btn = MDRaisedButton(
            text="CLOSE APP",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.RED,
            text_color=Colors.WHITE,
            elevation=2,
            on_release=self._close_app
        )
        form_container.add_widget(close_btn)

        right_column.add_widget(form_container)
        right_column.add_widget(Widget(size_hint_y=0.25))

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

        # Add columns to main layout
        main_layout.add_widget(left_column)
        main_layout.add_widget(right_column)

        # ---------- Field bindings ----------
        def _toggle_btn(*_):
            has_text = bool(self.username_field.text and self.password_field.text)
            self.login_btn.disabled = not has_text
            if has_text:
                self.login_btn.md_bg_color = Colors.LIGHT_GREEN
                self.login_btn.text_color = Colors.DARKEST_GRAY
            else:
                self.login_btn.md_bg_color = Colors.DARK_GREEN
                self.login_btn.text_color = Colors.WHITE

        self.username_field.bind(text=_toggle_btn)
        self.password_field.bind(text=_toggle_btn)
        self.password_field.bind(on_text_validate=lambda *_: self._do_login())
        self.login_btn.bind(on_release=lambda *_: self._do_login())

        # ---------- Backend config ----------
        self.api_base = os.getenv("PAW_API_BASE", "http://34.225.66.230").strip()
        self.db_config = DatabaseConfig()
        if not self.api_base:
            self.db_config.create_users_table()

    def _update_left_bg(self, instance, value):
        self._left_bg.pos = instance.pos
        self._left_bg.size = instance.size

    def _set_busy(self, busy: bool):
        self.signing_in = busy
        self.spinner.active = busy
        self.spinner.opacity = 1 if busy else 0
        has_text = bool(self.username_field.text and self.password_field.text)
        self.login_btn.disabled = busy or not has_text
        if busy or not has_text:
            self.login_btn.md_bg_color = Colors.DARK_GREEN
            self.login_btn.text_color = Colors.WHITE
        else:
            self.login_btn.md_bg_color = Colors.LIGHT_GREEN
            self.login_btn.text_color = Colors.DARKEST_GRAY

    def show_error_message(self, message: str):
        from kivymd.uix.label import MDLabel
        snackbar = Snackbar(
            snackbar_x="10dp",
            snackbar_y="10dp",
            size_hint_x=(self.width - 20) / self.width,
            bg_color=(0.8, 0.2, 0.2, 0.9)
        )
        snackbar.add_widget(MDLabel(text=message, font_name="BebasNeue"))
        snackbar.open()

    def _do_login(self):
        username = self.username_field.text
        password = self.password_field.text
        self.try_login(username, password)

    def try_login(self, username, password):
        self._set_busy(True)

        if self.api_base:
            url = f"{self.api_base.rstrip('/')}/api/auth/login"
            try:
                resp = requests.post(url, json={"username": username, "password": password}, timeout=10)
                if resp.status_code == 200:
                    data = resp.json()
                    token = data.get("access_token")
                    user_data = data.get("user", {})
                    authenticated_username = user_data.get("username", username)
                    user_id = user_data.get("user_id")
                    user_role = user_data.get("role")
                    
                    self.username = authenticated_username
                    self.password = password
                    print(f"Login successful for user: {authenticated_username} (ID: {user_id}, Role: {user_role})")
                    
                    if self.app:
                        app = self.app
                    else:
                        app = App.get_running_app()
                    
                    app.curr_user = authenticated_username
                    app.auth_token = token
                    app.user_id = user_id
                    app.user_role = user_role
                    app.user_data = user_data
                    app.api_base = self.api_base
                    
                    from dashboard_backend import DashBoardBackend
                    app.calendar_db = DashBoardBackend()
                    
                    if hasattr(app, 'dashboard_screen'):
                        app.dashboard_screen.calendar_db = app.calendar_db
                    
                    self._set_busy(False)
                    app.go("dashboard")
                    return True
                    
                elif resp.status_code == 401:
                    print("Login failed - invalid credentials (API)")
                    self._set_busy(False)
                    self.show_error_message("Invalid username or password")
                    return False
                else:
                    print(f"Login failed - API error {resp.status_code}")
                    self._set_busy(False)
                    self.show_error_message("Login service unavailable")
                    return False
            except requests.RequestException as e:
                print(f"Login failed - network error to API: {e}")
                self._set_busy(False)
                self.show_error_message("Network error. Check connection.")
                return False

        success, user_data = self.db_config.authenticate_user(username, password)
        if success:
            self.username = user_data.get("username") if isinstance(user_data, dict) else username
            self.password = password
            print(f"Login successful for user: {self.username} (Direct DB)")
            
            app = App.get_running_app()
            app.curr_user = self.username
            if isinstance(user_data, dict):
                app.user_id = user_data.get("user_id")
                app.user_role = user_data.get("role")
                app.user_data = user_data
            
            self._set_busy(False)
            app.go("dashboard")
            return True

        print("Login failed - invalid credentials")
        self._set_busy(False)
        self.show_error_message("Invalid username or password")
        return False

    def _close_app(self):
        """Close the application"""
        from kivy.app import App
        App.get_running_app().stop()