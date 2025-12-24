from kivy.clock import Clock
from kivy.properties import BooleanProperty, StringProperty
from kivymd.uix.screen import MDScreen
from kivymd.uix.snackbar import Snackbar
from kivymd.uix.label import MDLabel
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.dialog import MDDialog
from kivymd.app import MDApp
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivymd.uix.scrollview import MDScrollView
from kivy.app import App
from simple_calendar_widget import SimpleCalendarWidget
from add_event_form_simple import SimpleAddEventForm
from api_client import create_api_client
from theme import Colors, Typography, Spacing, ButtonStyles, LabelStyles
from animal_records_screen import AnimalRecordsScreen
class DashboardScreen(MDScreen):
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.calendar_db = None  # Will be set after login
        self.api_client = None  # API client for backend calls
        self.sidebar_buttons = {}  # Store references to buttons for role-based visibility
        self.active_button = None  # Track currently active button
        
        # Set background color using theme
        self.md_bg_color = Colors.DARKEST_GRAY
        
        # Main horizontal layout
        main_layout = MDBoxLayout(orientation='horizontal')
        
        # Left sidebar with navigation elements
        self.left_sidebar = MDBoxLayout(
            orientation='vertical',
            size_hint=(0.3, 1),  # 30% width
            padding=Spacing.PADDING_MEDIUM,
            spacing=Spacing.SPACING_LARGE,
            md_bg_color=Colors.DARK_GRAY
        )
        
        # Build sidebar buttons (will be added based on role)
        self.build_sidebar()
        
        # Runtime Rebels trademark at bottom of sidebar
        trademark_label = Label(
            text='Runtime Rebels™',
            font_name=Typography.FONT_NAME,
            font_size=Typography.CAPTION,
            color=Colors.MEDIUM_GRAY,
            halign='center',
            size_hint=(1, None),
            height='30dp'
        )
        trademark_label.bind(size=trademark_label.setter('text_size'))

        self.left_sidebar.add_widget(Widget())  # Spacer to push logout to bottom

        # Bottom button container with logout and close app buttons
        bottom_btn_container = MDBoxLayout(
            orientation='vertical',
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT * 2 + Spacing.SPACING_MEDIUM,
            spacing=Spacing.SPACING_MEDIUM
        )

        logout_btn = MDRaisedButton(
            text="Logout",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.RED,
            text_color=Colors.WHITE,
            on_release=lambda x: self.app.go("login")
        )

        close_app_btn = MDRaisedButton(
            text="Close App",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.MEDIUM_GRAY,
            text_color=Colors.WHITE,
            on_release=self._close_app
        )

        bottom_btn_container.add_widget(logout_btn)
        bottom_btn_container.add_widget(close_app_btn)

        self.left_sidebar.add_widget(bottom_btn_container)
        self.left_sidebar.add_widget(trademark_label)
        
        # Center content area - starts with welcome screen
        self.center_area = MDBoxLayout(
            orientation='vertical',
            size_hint=(0.7, 1),  # 70% width
            padding=30
        )
        
        # Build initial welcome view
        self.build_welcome_view()
        
        # Add both sections to main layout
        main_layout.add_widget(self.left_sidebar)
        main_layout.add_widget(self.center_area)
        
        # Add main layout to screen
        self.add_widget(main_layout)
    
    def build_sidebar(self):
        """Build sidebar buttons based on user role"""
        # Dashboard button (all users)
        dashboard_btn = MDRaisedButton(
            text='Dashboard',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            elevation=2,
            on_release=lambda x: self.set_active_button_and_action(dashboard_btn, self.clear_center)
        )
        self.left_sidebar.add_widget(dashboard_btn)
        self.sidebar_buttons['dashboard'] = dashboard_btn
        self.active_button = dashboard_btn  # Set as initially active

        # Profile button (all users)
        profile_btn = MDRaisedButton(
            text='Profile',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height='50dp',
            md_bg_color=(0.325, 0.478, 0.353, 1),  # #537A5A (dark green)
            text_color=(1, 1, 1, 1),
            elevation=2,
            on_release=lambda x: self.set_active_button_and_action(profile_btn, lambda btn: self.app.go("profile"))
        )
        
        self.left_sidebar.add_widget(profile_btn)
        self.sidebar_buttons['profile'] = profile_btn

        # Conversations button (all users)
        chat_btn = MDRaisedButton(
            text="Conversations",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.DARK_GREEN,
            text_color=Colors.WHITE,
            elevation=2,
            on_release=self.show_conversations
        )
        self.left_sidebar.add_widget(chat_btn)
        self.sidebar_buttons['chat'] = chat_btn

        # Calendar button (all users)
        calendar_btn = MDRaisedButton(
            text="View Calendar",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.DARK_GREEN,
            text_color=Colors.WHITE,
            elevation=2,
            on_release=self.show_calendar
        )
        self.left_sidebar.add_widget(calendar_btn)
        self.sidebar_buttons['calendar'] = calendar_btn

        # Enclosures button (facility_manager, admin, animal_handler)
        enclosures_btn = MDRaisedButton(
            text="View Enclosures",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.DARK_GREEN,
            text_color=Colors.WHITE,
            elevation=2,
            on_release=lambda x: self.app.go("view enclosures")
        )
        self.left_sidebar.add_widget(enclosures_btn)
        self.sidebar_buttons['enclosures'] = enclosures_btn

        # Animal Records button (veterinarian, animal_handler, admin)
        records_btn = MDRaisedButton(
            text="View Animal Records",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.DARK_GREEN,
            text_color=Colors.WHITE,
            elevation=2,
            on_release = lambda _ : self.app.go("animal records")
        )
        self.left_sidebar.add_widget(records_btn)
        self.sidebar_buttons['records'] = records_btn

        # Staff Schedule button (all users)
        schedule_btn = MDRaisedButton(
            text="View Staff Schedule",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.DARK_GREEN,
            text_color=Colors.WHITE,
            elevation=2,
            on_release=self.show_staff_schedule
        )
        self.left_sidebar.add_widget(schedule_btn)
        self.sidebar_buttons['schedule'] = schedule_btn
    
    def set_active_button_and_action(self, button, action_fn):
        """Set a button as active and execute its action"""
        # Reset previous active button to default dark green
        if self.active_button and self.active_button != button:
            self.active_button.md_bg_color = Colors.DARK_GREEN
            self.active_button.text_color = Colors.WHITE

        # Set new active button to light green
        button.md_bg_color = Colors.LIGHT_GREEN
        button.text_color = Colors.DARKEST_GRAY
        self.active_button = button

        # Execute the action
        if callable(action_fn):
            action_fn(button)

    def update_sidebar_for_role(self, role: str):
        """Show/hide sidebar buttons based on user role"""
        # Define which roles can access which features
        role_permissions = {
            'admin': ['dashboard', 'profile', 'chat', 'calendar', 'enclosures', 'records', 'schedule'],
            'veterinarian': ['dashboard', 'profile', 'chat', 'calendar', 'records', 'schedule'],
            'animal_handler': ['dashboard', 'profile', 'chat', 'calendar', 'enclosures', 'records', 'schedule'],
            'event_coordinator': ['dashboard', 'profile', 'chat', 'calendar', 'schedule'],
            'facility_manager': ['dashboard', 'profile', 'chat', 'calendar', 'enclosures', 'schedule'],
        }
        
        allowed_features = role_permissions.get(role, ['dashboard', 'profile', 'chat'])
        
        # Show/hide buttons based on permissions
        for feature, button in self.sidebar_buttons.items():
            if feature in allowed_features:
                button.disabled = False
                button.opacity = 1
            else:
                button.disabled = True
                button.opacity = 0.3
    
    def on_enter(self):
        """Called when screen is entered - initialize API client and update UI for role"""
        if self.app or App.get_running_app():
            app = self.app or App.get_running_app()
            if hasattr(app, 'auth_token') and app.auth_token:
                self.api_client = create_api_client(app)
                print(f"Dashboard: API client initialized for {getattr(app, 'curr_user', 'unknown')}")
                
                # FIXED: Set calendar_db from app if available
                if hasattr(app, 'calendar_db') and app.calendar_db:
                    self.calendar_db = app.calendar_db
                    print(f"Dashboard: calendar_db initialized")
                else:
                    print("WARNING: app.calendar_db not found or is None")
                
                # Update sidebar based on user role
                user_role = getattr(app, 'user_role', 'animal_handler')
                self.update_sidebar_for_role(user_role)
    
    def load_dashboard_stats(self):
        """Load dashboard statistics from API"""
        if not self.api_client:
            return
        
        stats = self.api_client.get_dashboard_stats()
        if stats:
            print(f"Dashboard stats loaded: {stats}")
            # Update stat cards with actual data
            if hasattr(self, 'stat_cards'):
                self.update_stat_card('Active Animals', str(stats.get('active_animals', 0)))
                self.update_stat_card('Events Today', str(stats.get('events_today', 0)))
                self.update_stat_card('Notifications', str(stats.get('unread_notifications', 0)))
                self.update_stat_card('Staff on Duty', str(stats.get('staff_on_duty', 0)))
        else:
            print("Failed to load dashboard stats")
    
    def update_stat_card(self, card_title: str, new_value: str):
        """Update a stat card with new value"""
        if hasattr(self, 'stat_cards') and card_title in self.stat_cards:
            card = self.stat_cards[card_title]
            if hasattr(card, 'value_label'):
                card.value_label.text = new_value
    
    def show_snackbar(self, message):
        """Show a snackbar message"""
        from kivymd.uix.label import MDLabel
        snackbar = Snackbar()
        snackbar.add_widget(MDLabel(text=message))
        snackbar.open()
    
    def build_welcome_view(self):
        """Build the initial welcome screen with PawPortal title, user info, and statistics"""
        # Title container
        title_container = MDBoxLayout(
            orientation='vertical',
            size_hint=(1, None),
            height='200dp',
            spacing=5,
            padding=[0, 20, 0, 0]
        )
        
        # PawPortal title
        title_label = Label(
            text='PawPortal',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_LARGE,
            color=Colors.LIGHT_GREEN,
            halign='center',
            valign='bottom',
            size_hint=(1, None),
            height='70dp'
        )
        title_label.bind(size=title_label.setter('text_size'))

        # Subtitle
        subtitle_label = Label(
            text='Pet Management Dashboard',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            color=Colors.LIGHT_GRAY,
            halign='center',
            valign='top',
            size_hint=(1, None),
            height='35dp'
        )
        subtitle_label.bind(size=subtitle_label.setter('text_size'))

        # User info
        app = self.app or App.get_running_app()
        username = getattr(app, 'curr_user', 'User')
        user_role = getattr(app, 'user_role', 'staff')
        role_display = user_role.replace('_', ' ').title()

        user_info_label = Label(
            text=f'Welcome, {username} | {role_display}',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            color=Colors.LIGHT_GREEN,
            halign='center',
            valign='top',
            size_hint=(1, None),
            height='50dp'
        )
        user_info_label.bind(size=user_info_label.setter('text_size'))
        
        # Add to container
        title_container.add_widget(title_label)
        title_container.add_widget(subtitle_label)
        title_container.add_widget(user_info_label)
        
        # Stats container (grid of stat cards)
        stats_container = MDBoxLayout(
            orientation='vertical',
            size_hint=(1, None),
            height='220dp',
            spacing=15,
            padding=[40, 20, 40, 20]
        )
        
        # Stats title
        stats_title = Label(
            text='Dashboard Overview',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            color=Colors.MEDIUM_GRAY,
            halign='left',
            valign='bottom',
            size_hint=(1, None),
            height='40dp'
        )
        stats_title.bind(size=stats_title.setter('text_size'))
        stats_container.add_widget(stats_title)
        
        # Grid for stats cards
        stats_grid = MDBoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height='150dp',
            spacing=15
        )
        
        # Create stat cards (will be populated with data)
        self.stat_cards = {}
        stat_items = [
            ('Active Animals', '0', Colors.LIGHT_GREEN),
            ('Events Today', '0', Colors.DARK_GREEN),
            ('Notifications', '0', Colors.MEDIUM_GRAY),
            ('Staff on Duty', '0', Colors.LIGHT_GREEN)
        ]
        
        for title, value, color in stat_items:
            card = self.create_stat_card(title, value, color)
            stats_grid.add_widget(card)
            self.stat_cards[title] = card
        
        stats_container.add_widget(stats_grid)

        # Quick Actions / Recent Activity section
        activity_container = MDBoxLayout(
            orientation='vertical',
            size_hint=(1, None),
            height='250dp',
            spacing=10,
            padding=[40, 20, 40, 20]
        )

        # Section title
        activity_title = Label(
            text='Quick Actions',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            color=Colors.MEDIUM_GRAY,
            halign='left',
            valign='bottom',
            size_hint=(1, None),
            height='40dp'
        )
        activity_title.bind(size=activity_title.setter('text_size'))
        activity_container.add_widget(activity_title)

        # Quick action buttons grid
        actions_grid = MDBoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height='180dp',
            spacing=Spacing.SPACING_LARGE
        )

        # Quick action items
        quick_actions = [
            ('Schedule Event', self.show_calendar, Colors.LIGHT_GREEN),
            ('View Animals', self.show_animal_records, Colors.DARK_GREEN),
            ('Staff Schedule', self.show_staff_schedule, Colors.MEDIUM_GRAY),
            ('Chat Support', self.show_chat, Colors.LIGHT_GREEN)
        ]

        for action_text, action_fn, color in quick_actions:
            action_card = self.create_quick_action_card(action_text, action_fn, color)
            actions_grid.add_widget(action_card)

        activity_container.add_widget(actions_grid)

        # Add to center area
        self.center_area.add_widget(title_container)
        self.center_area.add_widget(stats_container)
        self.center_area.add_widget(activity_container)
        self.center_area.add_widget(Widget())  # Spacer
    
    def create_quick_action_card(self, title: str, action_fn, color: tuple) -> MDBoxLayout:
        """Create a quick action card widget"""
        from kivy.graphics import Color, RoundedRectangle

        card = MDBoxLayout(
            orientation='vertical',
            size_hint=(1, 1),
            padding=15,
            spacing=5,
            md_bg_color=Colors.DARKEST_GRAY
        )

        # Add subtle accent background
        with card.canvas.before:
            Color(*color, 0.15)
            card.bg_rect = RoundedRectangle(
                pos=card.pos,
                size=card.size,
                radius=[12, 12, 12, 12]
            )

        card.bind(pos=lambda i, v: setattr(card.bg_rect, 'pos', v),
                 size=lambda i, v: setattr(card.bg_rect, 'size', v))

        # Action button
        action_btn = MDRaisedButton(
            text=title,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BUTTON_TEXT,
            size_hint=(1, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=color,
            text_color=Colors.WHITE if color[0] < 0.5 else Colors.DARKEST_GRAY,
            elevation=2,
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            on_release=action_fn
        )

        card.add_widget(Widget())  # Top spacer
        card.add_widget(action_btn)
        card.add_widget(Widget())  # Bottom spacer

        return card

    def create_stat_card(self, title: str, value: str, color: tuple) -> MDBoxLayout:
        """Create a stat card widget"""
        from kivy.graphics import Color, RoundedRectangle, Line

        card = MDBoxLayout(
            orientation='vertical',
            size_hint=(1, 1),
            padding=20,
            spacing=10
        )

        # Add dark semi-transparent background with border
        with card.canvas.before:
            # Dark background
            Color(*Colors.DARK_TRANSPARENT)
            card.bg_rect = RoundedRectangle(
                pos=card.pos,
                size=card.size,
                radius=[15, 15, 15, 15]
            )
            # Colored border
            Color(*color, 0.6)
            card.border = Line(
                rounded_rectangle=(card.pos[0], card.pos[1], card.size[0], card.size[1], 15),
                width=2
            )

        def update_graphics(instance, value):
            card.bg_rect.pos = instance.pos
            card.bg_rect.size = instance.size
            card.border.rounded_rectangle = (instance.pos[0], instance.pos[1],
                                            instance.size[0], instance.size[1], 15)

        card.bind(pos=update_graphics, size=update_graphics)

        # Value label (large number)
        value_label = Label(
            text=value,
            font_name=Typography.FONT_NAME,
            font_size=Typography.STAT_NUMBER,
            color=color,
            halign='center',
            valign='bottom',
            size_hint=(1, 0.6)
        )
        value_label.bind(size=value_label.setter('text_size'))
        card.value_label = value_label  # Store reference for updates

        # Title label
        title_label = Label(
            text=title,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            color=Colors.LIGHT_GRAY,
            halign='center',
            valign='top',
            size_hint=(1, 0.4)
        )
        title_label.bind(size=title_label.setter('text_size'))

        card.add_widget(value_label)
        card.add_widget(title_label)

        return card
    
    def show_calendar(self, instance):
        """Show calendar view"""
        # Clear current content
        self.center_area.clear_widgets()
        
        # Title
        title = Label(
            text='Calendar',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_MEDIUM,
            color=Colors.LIGHT_GREEN,
            halign='center',
            size_hint=(1, None),
            height='60dp'
        )
        title.bind(size=title.setter('text_size'))
        
        # Calendar widget
        self.calendar_widget = SimpleCalendarWidget(
            size_hint=(1, None),
            height='500dp'
        )
        # wire appointment indicator callback
        def _has_appts(date_str: str) -> bool:
            try:
                rows = self.app.calendar_db.get_appointments_on(date_str) if getattr(self.app, 'calendar_db', None) else []
                return len(rows) > 0
            except Exception:
                return False
        self.calendar_widget.has_appointments_fn = _has_appts
        # full fetch for dialog
        def _get_appts(date_str: str):
            return self.app.calendar_db.get_appointments_on(date_str) if getattr(self.app, 'calendar_db', None) else []
        self.calendar_widget.get_appointments_fn = _get_appts
        # Wire up edit and delete callbacks
        self.calendar_widget.on_edit_appointment_fn = self.show_edit_appointment_dialog
        self.calendar_widget.on_delete_appointment_fn = self.on_delete_appointment
        self.calendar_widget.update_calendar()
        # Bottom container for back button
        bottom_container = MDBoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height='60dp',
            padding=[10, 10, 0, 0]
        )
        
        # Back button - bottom left with "< Back" style
        back_btn = MDFlatButton(
            text='< Back',
            font_name='BebasNeue',
            font_size='16sp',
            theme_text_color="Custom",
            text_color=(0.605, 0.883, 0.616, 1),  # Light green
            size_hint=(None, None),
            size=('100dp', '40dp'),
            on_release=self.clear_center
        )

         # Add Event Button
        add_appointment = MDFlatButton(
            text = "New Event",
            font_name='BebasNeue',
            font_size = '16sp',
            theme_text_color="Custom",
            text_color=(0.605, 0.883, 0.616, 1),
            size_hint = (None, None),
            size = ('100dp', '40dp'),
            on_release = self.show_appointment_dialog
        )

        bottom_container.add_widget(back_btn)
        bottom_container.add_widget(Widget())  # Spacer to keep button on left
        bottom_container.add_widget(add_appointment)
        
        self.center_area.add_widget(title)
        self.center_area.add_widget(self.calendar_widget)
        self.center_area.add_widget(Widget())  # Spacer
        self.center_area.add_widget(bottom_container)

    def show_new_event_dialog(self, *args):
        """Show the new ADD EVENT form with full validation"""
        print("NEW EVENT BUTTON CLICKED!")
        
        from datetime import datetime
        from kivymd.uix.dialog import MDDialog
        
        # Initialize selected date/time
        self.selected_date = None
        self.selected_time = None
        
        # Date picker button
        self.date_button = MDRaisedButton(
            text="Select Date",
            pos_hint={'center_x': 0.5},
            on_release=self.show_date_picker
        )
        
        # Time picker button
        self.time_button = MDRaisedButton(
            text="Select Time",
            pos_hint={'center_x': 0.5},
            on_release=self.show_time_picker
        )
        
        self.description_field = MDTextField(
            hint_text="Description", 
            text_color_normal=(0,0,0,1), 
            text_color_focus=(0,0,0,1)
        )
        self.animal_name_field = MDTextField(
            hint_text="Animal Name", 
            text_color_normal=(0,0,0,1), 
            text_color_focus=(0,0,0,1)
        )
        self.animal_type_field = MDTextField(
            hint_text="Animal Type", 
            text_color_normal=(0,0,0,1), 
            text_color_focus=(0,0,0,1)
        )
        
        # Create content container
        content = MDBoxLayout(
            orientation="vertical", 
            spacing="12dp", 
            size_hint_y=None, 
            height="400dp"
        )
        
        # Add widgets to content
        content.add_widget(Widget(size_hint_y=None, height=20))
        content.add_widget(self.date_button)
        content.add_widget(self.time_button)
        content.add_widget(self.description_field)
        content.add_widget(self.animal_name_field)
        content.add_widget(self.animal_type_field)
        
        # Create dialog
        self.add_appointment_dialog = MDDialog(
            title="Add New Event",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    on_release=lambda x: self.add_appointment_dialog.dismiss()
                ),
                MDRaisedButton(
                    text="ADD EVENT",
                    on_release=self.on_submit_appointment
                ),
            ],
        )
        self.add_appointment_dialog.open()
        print("Dialog opened!")
        
    def show_appointment_dialog(self, *args):
        """Show modern appointment creation dialog"""
        from datetime import datetime
        from kivy.graphics import Color, RoundedRectangle

        # Initialize selected date/time with current values
        self.selected_date = None
        self.selected_time = None

        # Main content container with dark background
        content = MDBoxLayout(
            orientation="vertical",
            spacing=Spacing.SPACING_LARGE,
            padding=[Spacing.PADDING_MEDIUM, Spacing.PADDING_SMALL, Spacing.PADDING_MEDIUM, Spacing.PADDING_SMALL],
            size_hint_y=None,
            height='480dp'
        )

        # Add background to content
        with content.canvas.before:
            Color(*Colors.DARKEST_GRAY)
            content.bg_rect = RoundedRectangle(
                pos=content.pos,
                size=content.size,
                radius=[10]
            )
        content.bind(pos=lambda i, v: setattr(content.bg_rect, 'pos', v),
                    size=lambda i, v: setattr(content.bg_rect, 'size', v))

        # Title section
        title_label = Label(
            text='Create New Event',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            color=Colors.LIGHT_GREEN,
            halign='left',
            valign='middle',
            size_hint=(1, None),
            height='40dp'
        )
        title_label.bind(size=title_label.setter('text_size'))
        content.add_widget(title_label)

        # Subtitle
        subtitle_label = Label(
            text='Fill in the details below to schedule an event',
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='top',
            size_hint=(1, None),
            height='30dp'
        )
        subtitle_label.bind(size=subtitle_label.setter('text_size'))
        content.add_widget(subtitle_label)

        # Date & Time section
        datetime_container = MDBoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height='60dp',
            spacing=Spacing.SPACING_MEDIUM
        )

        # Date picker button
        self.date_button = MDRaisedButton(
            text="Select Date",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint=(0.5, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.DARK_GREEN,
            text_color=Colors.WHITE,
            on_release=self.show_date_picker
        )

        # Time picker button
        self.time_button = MDRaisedButton(
            text="Select Time",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint=(0.5, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.DARK_GREEN,
            text_color=Colors.WHITE,
            on_release=self.show_time_picker
        )

        datetime_container.add_widget(self.date_button)
        datetime_container.add_widget(self.time_button)
        content.add_widget(datetime_container)

        # Description field
        self.description_field = MDTextField(
            hint_text="Description (e.g., Veterinary checkup)",
            font_name=Typography.FONT_NAME,
            size_hint=(1, None),
            height=Spacing.TEXTFIELD_HEIGHT,
            mode="rectangle",
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            text_color_normal=Colors.WHITE,
            text_color_focus=Colors.WHITE,
            hint_text_color_normal=Colors.LIGHT_GRAY,
            hint_text_color_focus=Colors.LIGHT_GRAY
        )
        content.add_widget(self.description_field)

        # Animal name field
        self.animal_name_field = MDTextField(
            hint_text="Animal Name (e.g., Max)",
            font_name=Typography.FONT_NAME,
            size_hint=(1, None),
            height=Spacing.TEXTFIELD_HEIGHT,
            mode="rectangle",
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            text_color_normal=Colors.WHITE,
            text_color_focus=Colors.WHITE,
            hint_text_color_normal=Colors.LIGHT_GRAY,
            hint_text_color_focus=Colors.LIGHT_GRAY
        )
        content.add_widget(self.animal_name_field)

        # Animal type field
        self.animal_type_field = MDTextField(
            hint_text="Animal Type (e.g., Dog, Cat)",
            font_name=Typography.FONT_NAME,
            size_hint=(1, None),
            height=Spacing.TEXTFIELD_HEIGHT,
            mode="rectangle",
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            text_color_normal=Colors.WHITE,
            text_color_focus=Colors.WHITE,
            hint_text_color_normal=Colors.LIGHT_GRAY,
            hint_text_color_focus=Colors.LIGHT_GRAY
        )
        content.add_widget(self.animal_type_field)

        # Error/status message label
        self.appointment_status_label = Label(
            text='',
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            color=Colors.RED,
            halign='left',
            valign='middle',
            size_hint=(1, None),
            height='30dp'
        )
        self.appointment_status_label.bind(size=self.appointment_status_label.setter('text_size'))
        content.add_widget(self.appointment_status_label)

        # Spacer
        content.add_widget(Widget(size_hint_y=None, height='10dp'))

        # Custom button container at bottom
        button_container = MDBoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height='50dp',
            spacing=Spacing.SPACING_MEDIUM,
            padding=[0, 0, 0, 0]
        )

        # Spacer to push buttons to the right
        button_container.add_widget(Widget(size_hint_x=1))

        # Cancel button
        cancel_btn = MDFlatButton(
            text="CANCEL",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.MEDIUM_GRAY,
            size_hint=(None, None),
            size=('120dp', '40dp'),
            on_release=lambda x: self.add_appointment_dialog.dismiss()
        )
        button_container.add_widget(cancel_btn)

        # Create button
        create_btn = MDRaisedButton(
            text="CREATE EVENT",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            size_hint=(None, None),
            size=('180dp', '40dp'),
            on_release=self.on_submit_appointment
        )
        button_container.add_widget(create_btn)

        # Add padding on right to move buttons away from edge
        button_container.add_widget(Widget(size_hint=(None, 1), width='20dp'))

        # Add button container to content
        content.add_widget(button_container)

        # Create dialog with custom styling (no default buttons)
        self.add_appointment_dialog = MDDialog(
            type="custom",
            content_cls=content,
            size_hint=(0.6, None),
            height='560dp',  # Slightly taller to accommodate custom buttons
            md_bg_color=Colors.DARK_GRAY
        )
        self.add_appointment_dialog.open()
        
    def show_date_picker(self, *args):
        """Open date picker dialog"""
        from kivymd.uix.pickers import MDDatePicker
        from datetime import datetime
        
        date_dialog = MDDatePicker()
        date_dialog.bind(on_save=self.on_date_selected)
        date_dialog.open()
    
    def on_date_selected(self, instance, value, date_range):
        """Handle date selection"""
        self.selected_date = value.strftime('%Y-%m-%d')
        self.date_button.text = f"📅 {self.selected_date}"
        self.date_button.md_bg_color = Colors.LIGHT_GREEN
        self.date_button.text_color = Colors.DARKEST_GRAY
    
    def show_time_picker(self, *args):
        """Open time picker dialog"""
        from kivymd.uix.pickers import MDTimePicker
        
        time_dialog = MDTimePicker()
        time_dialog.bind(on_save=self.on_time_selected)
        time_dialog.open()
    
    def on_time_selected(self, instance, time):
        """Handle time selection"""
        self.selected_time = f"{time.hour:02d}:{time.minute:02d}"
        self.time_button.text = f"🕐 {self.selected_time}"
        self.time_button.md_bg_color = Colors.LIGHT_GREEN
        self.time_button.text_color = Colors.DARKEST_GRAY
    
    def on_submit_appointment(self, *_):
        """Handle appointment submission with improved validation"""
        date = self.selected_date
        time = self.selected_time
        description = (self.description_field.text or '').strip()
        animal_name = (self.animal_name_field.text or '').strip()
        animal_type = (self.animal_type_field.text or '').strip()
        username = getattr(self.app, 'curr_user', '')

        # Clear previous error messages
        self.appointment_status_label.text = ''

        # Basic validation with better error messages
        if not date:
            self.appointment_status_label.text = "⚠ Please select a date"
            return
        if not time:
            self.appointment_status_label.text = "⚠ Please select a time"
            return
        if not description:
            self.appointment_status_label.text = "⚠ Description is required"
            return
        if not animal_name:
            self.appointment_status_label.text = "⚠ Animal name is required"
            return
        if not animal_type:
            self.appointment_status_label.text = "⚠ Animal type is required"
            return

        # Call backend
        success = False
        try:
            success = self.app.calendar_db.add_appointment(username, date, time, description, animal_name, animal_type)
        except Exception as e:
            success = False
            print(f"Error adding appointment: {e}")

        if success:
            self.show_snackbar("✓ Event created successfully!")
            self.add_appointment_dialog.dismiss()
            # Clear fields
            self.selected_date = None
            self.selected_time = None
            # Refresh calendar to show indicator
            if getattr(self, 'calendar_widget', None):
                self.calendar_widget.update_calendar()
        else:
            self.appointment_status_label.text = "⚠ An event already exists for this time"

    def show_edit_appointment_dialog(self, appointment_id: int):
        """Show dialog to edit an existing appointment"""
        # Get appointment details
        try:
            appt = self.app.calendar_db.get_appointment_by_id(appointment_id)
            if not appt:
                self.show_snackbar("✗ Event not found")
                return

            appt_id, username, date, time, description, animal_name, animal_type = appt
        except Exception as e:
            self.show_snackbar(f"✗ Error loading event: {e}")
            return

        # Initialize fields with current values
        self.selected_date = date
        self.selected_time = time
        self.editing_appointment_id = appointment_id

        # Main content container
        content = MDBoxLayout(
            orientation="vertical",
            spacing=Spacing.SPACING_LARGE,
            padding=[Spacing.PADDING_MEDIUM, Spacing.PADDING_SMALL, Spacing.PADDING_MEDIUM, Spacing.PADDING_SMALL],
            size_hint_y=None,
            height='480dp'
        )

        # Add background to content
        from kivy.graphics import Color, RoundedRectangle
        with content.canvas.before:
            Color(*Colors.DARKEST_GRAY)
            content.bg_rect = RoundedRectangle(
                pos=content.pos,
                size=content.size,
                radius=[10]
            )
        content.bind(pos=lambda i, v: setattr(content.bg_rect, 'pos', v),
                    size=lambda i, v: setattr(content.bg_rect, 'size', v))

        # Title section
        title_label = Label(
            text='Edit Event',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            color=Colors.LIGHT_GREEN,
            halign='left',
            valign='middle',
            size_hint=(1, None),
            height='40dp'
        )
        title_label.bind(size=title_label.setter('text_size'))
        content.add_widget(title_label)

        # Subtitle
        subtitle_label = Label(
            text='Modify the event details below',
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            color=Colors.LIGHT_GRAY,
            halign='left',
            valign='top',
            size_hint=(1, None),
            height='30dp'
        )
        subtitle_label.bind(size=subtitle_label.setter('text_size'))
        content.add_widget(subtitle_label)

        # Date & Time section
        datetime_container = MDBoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height='60dp',
            spacing=Spacing.SPACING_MEDIUM
        )

        # Date picker button
        self.edit_date_button = MDRaisedButton(
            text=f"📅 {date}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint=(0.5, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            on_release=self.show_edit_date_picker
        )

        # Time picker button
        self.edit_time_button = MDRaisedButton(
            text=f"🕐 {time}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint=(0.5, None),
            height=Spacing.BUTTON_HEIGHT,
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            on_release=self.show_edit_time_picker
        )

        datetime_container.add_widget(self.edit_date_button)
        datetime_container.add_widget(self.edit_time_button)
        content.add_widget(datetime_container)

        # Description field
        self.edit_description_field = MDTextField(
            text=description,
            hint_text="Description",
            font_name=Typography.FONT_NAME,
            size_hint=(1, None),
            height=Spacing.TEXTFIELD_HEIGHT,
            mode="rectangle",
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            text_color_normal=Colors.WHITE,
            text_color_focus=Colors.WHITE,
            hint_text_color_normal=Colors.LIGHT_GRAY,
            hint_text_color_focus=Colors.LIGHT_GRAY
        )
        content.add_widget(self.edit_description_field)

        # Animal name field
        self.edit_animal_name_field = MDTextField(
            text=animal_name,
            hint_text="Animal Name",
            font_name=Typography.FONT_NAME,
            size_hint=(1, None),
            height=Spacing.TEXTFIELD_HEIGHT,
            mode="rectangle",
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            text_color_normal=Colors.WHITE,
            text_color_focus=Colors.WHITE,
            hint_text_color_normal=Colors.LIGHT_GRAY,
            hint_text_color_focus=Colors.LIGHT_GRAY
        )
        content.add_widget(self.edit_animal_name_field)

        # Animal type field
        self.edit_animal_type_field = MDTextField(
            text=animal_type,
            hint_text="Animal Type",
            font_name=Typography.FONT_NAME,
            size_hint=(1, None),
            height=Spacing.TEXTFIELD_HEIGHT,
            mode="rectangle",
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            text_color_normal=Colors.WHITE,
            text_color_focus=Colors.WHITE,
            hint_text_color_normal=Colors.LIGHT_GRAY,
            hint_text_color_focus=Colors.LIGHT_GRAY
        )
        content.add_widget(self.edit_animal_type_field)

        # Error/status message label
        self.edit_status_label = Label(
            text='',
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            color=Colors.RED,
            halign='left',
            valign='middle',
            size_hint=(1, None),
            height='30dp'
        )
        self.edit_status_label.bind(size=self.edit_status_label.setter('text_size'))
        content.add_widget(self.edit_status_label)

        # Spacer
        content.add_widget(Widget(size_hint_y=None, height='10dp'))

        # Button container
        button_container = MDBoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height='50dp',
            spacing=Spacing.SPACING_MEDIUM,
            padding=[0, 0, 0, 0]
        )

        # Spacer to push buttons
        button_container.add_widget(Widget(size_hint_x=1))

        # Cancel button
        cancel_btn = MDRaisedButton(
            text="CANCEL",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            md_bg_color=Colors.DARK_GREEN,
            text_color=Colors.WHITE,
            size_hint=(None, None),
            size=('120dp', '50dp'),
            elevation=2,
            on_release=lambda x: self.edit_appointment_dialog.dismiss()
        )
        button_container.add_widget(cancel_btn)

        # Update button
        update_btn = MDRaisedButton(
            text="UPDATE EVENT",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            size_hint=(None, None),
            size=('180dp', '50dp'),
            elevation=2,
            on_release=self.on_submit_edit_appointment
        )
        button_container.add_widget(update_btn)

        # Add padding on right
        button_container.add_widget(Widget(size_hint=(None, 1), width='20dp'))

        # Add button container to content
        content.add_widget(button_container)

        # Create dialog
        self.edit_appointment_dialog = MDDialog(
            type="custom",
            content_cls=content,
            size_hint=(0.6, None),
            height='560dp',
            md_bg_color=Colors.DARK_GRAY
        )
        self.edit_appointment_dialog.open()

    def show_edit_date_picker(self, *args):
        """Open date picker for edit dialog"""
        from kivymd.uix.pickers import MDDatePicker
        from datetime import datetime

        date_dialog = MDDatePicker()
        date_dialog.bind(on_save=self.on_edit_date_selected)
        date_dialog.open()

    def on_edit_date_selected(self, instance, value, date_range):
        """Handle date selection in edit dialog"""
        self.selected_date = value.strftime('%Y-%m-%d')
        self.edit_date_button.text = f"📅 {self.selected_date}"
        self.edit_date_button.md_bg_color = Colors.DARK_GREEN
        self.edit_date_button.text_color = Colors.WHITE

    def show_edit_time_picker(self, *args):
        """Open time picker for edit dialog"""
        from kivymd.uix.pickers import MDTimePicker

        time_dialog = MDTimePicker()
        time_dialog.bind(on_save=self.on_edit_time_selected)
        time_dialog.open()

    def on_edit_time_selected(self, instance, time):
        """Handle time selection in edit dialog"""
        self.selected_time = f"{time.hour:02d}:{time.minute:02d}"
        self.edit_time_button.text = f"🕐 {self.selected_time}"
        self.edit_time_button.md_bg_color = Colors.DARK_GREEN
        self.edit_time_button.text_color = Colors.WHITE

    def on_submit_edit_appointment(self, *_):
        """Handle edit appointment submission"""
        date = self.selected_date
        time = self.selected_time
        description = (self.edit_description_field.text or '').strip()
        animal_name = (self.edit_animal_name_field.text or '').strip()
        animal_type = (self.edit_animal_type_field.text or '').strip()

        # Clear previous error messages
        self.edit_status_label.text = ''

        # Validation
        if not date:
            self.edit_status_label.text = "⚠ Please select a date"
            return
        if not time:
            self.edit_status_label.text = "⚠ Please select a time"
            return
        if not description:
            self.edit_status_label.text = "⚠ Description is required"
            return
        if not animal_name:
            self.edit_status_label.text = "⚠ Animal name is required"
            return
        if not animal_type:
            self.edit_status_label.text = "⚠ Animal type is required"
            return

        # Update in backend
        try:
            self.app.calendar_db.update_appointment(
                self.editing_appointment_id,
                date, time, description, animal_name, animal_type
            )
            self.show_snackbar("✓ Event updated successfully!")
            self.edit_appointment_dialog.dismiss()
            # Refresh calendar
            if getattr(self, 'calendar_widget', None):
                self.calendar_widget.update_calendar()
        except Exception as e:
            self.edit_status_label.text = f"✗ Error: {str(e)[:30]}"

    def on_delete_appointment(self, appointment_id: int):
        """Handle appointment deletion"""
        from kivymd.uix.dialog import MDDialog
        from kivymd.uix.button import MDFlatButton, MDRaisedButton

        def confirm_delete(_):
            try:
                self.app.calendar_db.delete_appointment(appointment_id)
                self.show_snackbar("✓ Event deleted successfully!")
                dialog.dismiss()
                # Refresh calendar
                if getattr(self, 'calendar_widget', None):
                    self.calendar_widget.update_calendar()
            except Exception as e:
                self.show_snackbar(f"✗ Error deleting event: {e}")
                dialog.dismiss()

        def cancel_delete(_):
            dialog.dismiss()

        # Create confirmation dialog
        dialog = MDDialog(
            title="Delete Event",
            text="Are you sure you want to delete this event? This action cannot be undone.",
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    theme_text_color="Custom",
                    text_color=Colors.MEDIUM_GRAY,
                    on_release=cancel_delete
                ),
                MDRaisedButton(
                    text="DELETE",
                    md_bg_color=Colors.RED,
                    text_color=Colors.WHITE,
                    on_release=confirm_delete
                )
            ]
        )
        dialog.open()

    def clear_center(self, instance):
        """Return to the welcome screen"""
        self.center_area.clear_widgets()
        self.build_welcome_view()
        
    def show_conversations(self, instance):
        """Navigate to the conversations list screen."""
        print("Conversations button clicked!")
        if self.app:
            print("Navigating to conversations screen")
            self.app.go('conversations')
        else:
            print("No app reference!")

    def show_chat(self, instance):
        """Navigate to the chat screen."""
        print("Chat button clicked!")
        if self.app:
            print("Navigating to chat screen")
            self.app.go('chat')
        else:
            print("No app reference!")

    # def show_chat(self, instance):
    #     """Show the chat view inside the dashboard center area."""
    #     # Clear any existing content
    #     self.center_area.clear_widgets()

    #     # Title
    #     title = Label(
    #         text='Chat',
    #         font_size='36sp',
    #         color=(0.605, 0.883, 0.616, 1),
    #         halign='center',
    #         size_hint=(1, None),
    #         height='60dp'
    #     )
    #     title.bind(size=title.setter('text_size'))

    #     # Scrollable message area
    #     scroll = MDScrollView(size_hint=(1, 0.8))
    #     self.messages_box = MDBoxLayout(
    #         orientation="vertical",
    #         size_hint_y=None,
    #         height=0,
    #         spacing="10dp",
    #         padding=[10, 10, 10, 10]
    #     )
    #     self.messages_box.bind(minimum_height=self.messages_box.setter("height"))
    #     scroll.add_widget(self.messages_box)

    #     # Input area
    #     input_area = MDBoxLayout(
    #         orientation="horizontal",
    #         size_hint=(1, None),
    #         height="60dp",
    #         padding=[10, 0, 10, 0],
    #         spacing="10dp"
    #     )

    #     msg_input = MDTextField(
    #         hint_text="Type a message...",
    #         multiline=False,
    #         size_hint_x=0.8
    #     )

    #     send_btn = MDFlatButton(
    #         text="Send",
    #         font_size="16sp",
    #         theme_text_color="Custom",
    #         text_color=(0.605, 0.883, 0.616, 1)
    #     )

    #     # Send message logic
    #     def _send_message(_):
    #         text = msg_input.text.strip()
    #         if not text:
    #             return
    #         self.messages_box.add_widget(
    #             MDLabel(
    #                 text=f"You: {text}",
    #                 halign="left",
    #                 theme_text_color="Custom",
    #                 text_color = (1,1,1,1),
    #                 size_hint_y=None,
    #                 height=40
    #             )
    #         )
    #         msg_input.text = ""

    #     send_btn.bind(on_release=_send_message)

    #     input_area.add_widget(msg_input)
    #     input_area.add_widget(send_btn)

    #     # Bottom container
    #     bottom_container = MDBoxLayout(
    #         orientation="horizontal",
    #         size_hint=(1, None),
    #         height="60dp",
    #         padding=[10, 10, 0, 0]
    #     )

    #     back_btn = MDFlatButton(
    #         text="< Back",
    #         font_size="16sp",
    #         theme_text_color="Custom",
    #         text_color=(0.605, 0.883, 0.616, 1),
    #         size_hint=(None, None),
    #         size=("100dp", "40dp"),
    #         on_release=self.clear_center
    #     )

    #     bottom_container.add_widget(back_btn)
    #     bottom_container.add_widget(Widget())

    #     # Assemble everything
    #     self.center_area.add_widget(title)
    #     self.center_area.add_widget(scroll)
    #     self.center_area.add_widget(input_area)
    #     self.center_area.add_widget(bottom_container)
    
    def show_staff_schedule(self, instance):
        """Navigate to the schedule screen."""
        print("Schedule button clicked!")
        if self.app:
            print("Navigating to schedule screen")
            self.app.go("staff schedule")
        else:
            print("No app reference!")
    
    def show_animal_records(self, instance):
        """Show animal records view"""
        # Clear current content
        self.center_area.clear_widgets()
        
        # Title
        title = Label(
            text='Animal Records',
            font_name='BebasNeue',
            font_size='36sp',
            color=(0.605, 0.883, 0.616, 1),
            halign='center',
            size_hint=(1, None),
            height='60dp'
        )
        title.bind(size=title.setter('text_size'))
        
        # Info label
        info_label = Label(
            text='View and manage animal medical records',
            font_name='BebasNeue',
            font_size='16sp',
            color=(0.565, 0.584, 0.565, 1),
            halign='center',
            size_hint=(1, None),
            height='40dp'
        )
        info_label.bind(size=info_label.setter('text_size'))
        
        # Bottom container for back button
        bottom_container = MDBoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height='60dp',
            padding=[10, 10, 0, 0]
        )
        
        back_btn = MDFlatButton(
            text='< Back',
            font_name='BebasNeue',
            font_size='16sp',
            theme_text_color="Custom",
            text_color=(0.605, 0.883, 0.616, 1),
            size_hint=(None, None),
            size=('100dp', '40dp'),
            on_release=self.clear_center
        )
        
        bottom_container.add_widget(back_btn)
        bottom_container.add_widget(Widget())
        
        self.center_area.add_widget(title)
        self.center_area.add_widget(info_label)
        self.center_area.add_widget(Widget())  # Spacer
        self.center_area.add_widget(bottom_container)

    def _close_app(self):
        """Close the application"""
        from kivy.app import App
        App.get_running_app().stop()

class DashboardApp(MDApp):
    def build(self):
        # Set theme to match color palette
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "Green"
        
        return DashboardScreen()

if __name__ == '__main__':
    DashboardApp().run()