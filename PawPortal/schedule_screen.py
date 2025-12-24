from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.textfield import MDTextField
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.metrics import dp
from kivy.uix.textinput import TextInput
from kivy.app import App
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.popup import Popup
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line
from staffschedule_backend import ScheduleBackend
from theme import Colors, Typography, Spacing


class ScheduleScreen(MDScreen):
    """
    Schedule GUI screen
    - top bar as title
    - data field + option date picker hook 
    - scrollable list of rows showing the staff, role, location, shift
    - add floating add button for new entries to update the schedule
        -> eventually this will be only for administration use, just adding it for everyone now
    """ 
    def __init__ (self, app = None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.api_client = None
        self.user_role = "staff"  # Default role
        self.backend = ScheduleBackend()
        
        # Initialize the csv file for the scheduling
        self.md_bg_color = Colors.DARKEST_GRAY
        # * call the function to build the screen layout
        self.build_ui()
        self.display_current_schedule()
    
    def on_enter(self):
        """Called when screen is entered"""
        # Initialize API client and get user role
        if self.app and hasattr(self.app, 'auth_token') and self.app.auth_token:
            from api_client import create_api_client
            try:
                self.api_client = create_api_client(self.app)
                # Get user info to determine role
                user_info = self.api_client.get_current_user()
                if user_info:
                    self.user_role = user_info.get('role', 'staff')
                    print(f"User role: {self.user_role}")
                
                # Re-initialize backend with API client and role
                self.backend = ScheduleBackend(
                    filename=self.backend.filename,
                    api_client=self.api_client,
                    user_role=self.user_role
                )
            except Exception as e:
                print(f"Error initializing API: {e}")
        
        # Update add button based on actual permissions
        self.update_add_button()
        
        # Refresh schedule display
        self.display_current_schedule()

    def build_ui(self):
        # Main vertical layout
        root = MDBoxLayout(
            orientation="vertical",
            spacing=0,
            padding=0
        )

        # Header with back button and title
        header = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=Spacing.TOOLBAR_HEIGHT,
            padding=[Spacing.SPACING_LARGE, Spacing.SPACING_SMALL],
            spacing=Spacing.SPACING_LARGE,
            md_bg_color=Colors.DARKEST_GRAY
        )

        # Back button with styled container
        back_btn_container = MDBoxLayout(
            size_hint=(None, None),
            size=(dp(100), dp(45)),
            padding=[dp(5), dp(5)]
        )

        with back_btn_container.canvas.before:
            Color(*Colors.LIGHT_GREEN)
            back_bubble = RoundedRectangle(
                pos=back_btn_container.pos,
                size=back_btn_container.size,
                radius=[dp(22)]
            )

        def update_back_bubble(instance, value):
            back_bubble.pos = instance.pos
            back_bubble.size = instance.size

        back_btn_container.bind(
            pos=update_back_bubble,
            size=update_back_bubble
        )

        back_btn = MDFlatButton(
            text='< BACK',
            font_size=Typography.BODY_MEDIUM,
            font_name=Typography.FONT_NAME,
            theme_text_color="Custom",
            text_color=Colors.DARKEST_GRAY,
            size_hint=(1, 1),
            on_release=lambda x: App.get_running_app().go('dashboard')
        )
        back_btn_container.add_widget(back_btn)

        # Title
        title = MDLabel(
            text='STAFF SCHEDULE',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_LARGE,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            halign='center',
            size_hint_x=1
        )

        # Refresh button
        refresh_btn = MDRaisedButton(
            text='REFRESH',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint=(None, None),
            size=(dp(100), dp(45)),
            md_bg_color=Colors.MEDIUM_GRAY,
            text_color=Colors.WHITE,
            on_release=lambda x: self.display_current_schedule()
        )

        header.add_widget(back_btn_container)
        header.add_widget(title)
        header.add_widget(refresh_btn)

        root.add_widget(header)

        # Filter controls section
        controls = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(80),
            padding=[Spacing.SPACING_LARGE, Spacing.SPACING_MEDIUM],
            spacing=Spacing.SPACING_MEDIUM,
            md_bg_color=Colors.DARKEST_GRAY
        )

        # Date filter field
        self.date_input = MDTextField(
            hint_text="Filter by Date (YYYY-MM-DD)",
            size_hint_x=0.4,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            mode="rectangle",
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN
        )
        controls.add_widget(self.date_input)

        # Staff search field
        self.search_staff = MDTextField(
            hint_text="Search Staff by Name",
            size_hint_x=0.4,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            mode="rectangle",
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN
        )
        controls.add_widget(self.search_staff)

        # Apply filter button
        apply_filter_btn = MDRaisedButton(
            text="FILTER",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            size_hint=(None, None),
            size=(dp(140), dp(48)),
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            on_release=self.apply_filters
        )
        controls.add_widget(apply_filter_btn)

        root.add_widget(controls) 

        # Table header with improved styling
        table_header = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(50),
            padding=[Spacing.SPACING_LARGE, dp(8)],
            spacing=dp(8),
            md_bg_color=Colors.DARK_GRAY
        )

        # Add divider line
        with table_header.canvas.after:
            Color(*Colors.LIGHT_GREEN)
            table_header.divider = Line(
                points=[0, 0, 1400, 0],
                width=2
            )

        def update_divider(instance, value):
            table_header.divider.points = [
                instance.x,
                instance.y,
                instance.x + instance.width,
                instance.y
            ]

        table_header.bind(pos=update_divider, size=update_divider)

        header_columns = ['Name', 'Role', 'Animal', 'Location', 'Date', 'Shift Start', 'Shift End']
        for col in header_columns:
            lbl = MDLabel(
                text=col,
                font_name=Typography.FONT_NAME,
                font_size=Typography.BODY_MEDIUM,
                theme_text_color="Custom",
                text_color=Colors.LIGHT_GREEN,
                bold=True,
                halign='left',
                padding=[dp(5), 0]
            )
            table_header.add_widget(lbl)

        root.add_widget(table_header)

        # Scrollable schedule entries
        self.scroll = MDScrollView()
        self.grid = GridLayout(
            cols=1,
            size_hint_y=None,
            spacing=dp(4),
            padding=[Spacing.SPACING_LARGE, Spacing.SPACING_SMALL, Spacing.SPACING_LARGE, Spacing.SPACING_SMALL]
        )
        self.grid.bind(minimum_height=self.grid.setter("height"))
        self.scroll.add_widget(self.grid)
        root.add_widget(self.scroll)

        # Add button at bottom (will be updated in on_enter based on permissions)
        self.bottom_container = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(75),
            padding=[Spacing.SPACING_LARGE, Spacing.SPACING_MEDIUM],
            md_bg_color=Colors.DARKEST_GRAY
        )

        # Placeholder - will be replaced in update_add_button()
        self.add_btn_widget = Widget()
        
        self.bottom_container.add_widget(Widget(size_hint_x=1))  # Spacer
        self.bottom_container.add_widget(self.add_btn_widget)
        self.bottom_container.add_widget(Widget(size_hint_x=1))  # Spacer

        root.add_widget(self.bottom_container)
        self.add_widget(root)
    
    def update_add_button(self):
        """Update the add button based on current user permissions"""
        # Clear the bottom container
        self.bottom_container.clear_widgets()
        
        # Create new widget based on permissions
        if self.backend and self.backend.can_edit():
            add_btn_widget = MDRaisedButton(
                text="ADD SCHEDULE",
                font_name=Typography.FONT_NAME,
                font_size=Typography.BODY_MEDIUM,
                size_hint=(None, None),
                size=(dp(220), dp(50)),
                md_bg_color=Colors.LIGHT_GREEN,
                text_color=Colors.DARKEST_GRAY,
                on_release=self.open_add_popup
            )
        else:
            add_btn_widget = MDLabel(
                text="View-only mode (Insufficient permissions)",
                font_name=Typography.FONT_NAME,
                font_size=Typography.BODY_SMALL,
                theme_text_color="Custom",
                text_color=Colors.LIGHT_GRAY,
                halign='center',
                size_hint=(None, None),
                size=(dp(300), dp(50))
            )
        
        # Rebuild bottom container properly using add_widget()
        self.bottom_container.add_widget(Widget(size_hint_x=1))  # Left spacer
        self.bottom_container.add_widget(add_btn_widget)
        self.bottom_container.add_widget(Widget(size_hint_x=1))  # Right spacer
        
        # Store reference
        self.add_btn_widget = add_btn_widget
    
        
    def open_add_popup(self, *args):
        """Open improved add schedule dialog"""
        content = MDBoxLayout(
            orientation="vertical",
            spacing=dp(12),
            padding=[dp(20), dp(15)]
        )

        # Title
        title_label = MDLabel(
            text="Add New Schedule Entry",
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            halign='left',
            size_hint_y=None,
            height=dp(40),
            padding=[dp(5), dp(5)]
        )
        content.add_widget(title_label)

        # Styled text fields
        name_input = MDTextField(
            hint_text="Staff Name",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint_y=None,
            height=dp(45)
        )
        role_input = MDTextField(
            hint_text="Role (e.g., Zookeeper, Veterinarian)",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint_y=None,
            height=dp(45)
        )
        animal_input = MDTextField(
            hint_text="Animal Assignment",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint_y=None,
            height=dp(45)
        )
        location_input = MDTextField(
            hint_text="Enclosure Location",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint_y=None,
            height=dp(45)
        )
        date_input = MDTextField(
            hint_text="Date (YYYY-MM-DD)",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint_y=None,
            height=dp(45)
        )
        shiftstart_input = MDTextField(
            hint_text="Start Time (e.g., 08:00)",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint_y=None,
            height=dp(45)
        )
        shiftend_input = MDTextField(
            hint_text="End Time (e.g., 16:00)",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint_y=None,
            height=dp(45)
        )

        # Status label
        status_label = MDLabel(
            text="",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.RED,
            halign='center',
            size_hint_y=None,
            height=dp(30)
        )

        def submit_add(_):
            name = name_input.text.strip()
            role = role_input.text.strip()
            animal = animal_input.text.strip()
            location = location_input.text.strip()
            date = date_input.text.strip()
            start = shiftstart_input.text.strip()
            end = shiftend_input.text.strip()

            if name and role and animal and location and date and start and end:
                success = self.backend.add_entry(name, role, animal, location, date, start, end)

                if success:
                    self.display_current_schedule()
                    popup.dismiss()
                else:
                    status_label.text = "⚠️ That entry already exists!"
            else:
                status_label.text = "⚠️ All fields are required."

        # Buttons container
        button_box = MDBoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(50),
            spacing=dp(10)
        )

        cancel_btn = MDFlatButton(
            text="CANCEL",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GRAY,
            on_release=lambda x: popup.dismiss()
        )

        submit_button = MDRaisedButton(
            text="ADD SCHEDULE",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            on_release=submit_add
        )

        button_box.add_widget(cancel_btn)
        button_box.add_widget(Widget())  # Spacer
        button_box.add_widget(submit_button)

        # Add all fields to content
        content.add_widget(name_input)
        content.add_widget(role_input)
        content.add_widget(animal_input)
        content.add_widget(location_input)
        content.add_widget(date_input)
        content.add_widget(shiftstart_input)
        content.add_widget(shiftend_input)
        content.add_widget(status_label)
        content.add_widget(button_box)

        popup = Popup(
            title="Add Staff Schedule",
            title_color=Colors.LIGHT_GREEN,
            content=content,
            size_hint=(None, None),
            size=(dp(500), dp(620)),
            auto_dismiss=False,
            separator_color=Colors.LIGHT_GREEN
        )
        popup.open()


    def display_current_schedule(self, date_filter: str = None, name_filter: str = None):
        """
        Display schedule with improved row styling
        
        Args:
            date_filter: Optional date to filter by
            name_filter: Optional name to filter by
        """
        self.grid.clear_widgets()
        rows = self.backend.load_schedule(date=date_filter, staff_name=name_filter)

        if not rows:
            no_data_label = MDLabel(
                text="No schedule data found",
                font_name=Typography.FONT_NAME,
                font_size=Typography.BODY_LARGE,
                theme_text_color="Custom",
                text_color=Colors.LIGHT_GRAY,
                halign="center",
                size_hint_y=None,
                height=dp(60)
            )
            self.grid.add_widget(no_data_label)
            return

        for i, row in enumerate(rows):
            # Alternating row colors
            bg_color = Colors.DARK_GRAY if i % 2 == 0 else Colors.MEDIUM_GRAY

            entry_row = MDBoxLayout(
                orientation="horizontal",
                size_hint_y=None,
                height=dp(48),
                padding=[dp(8), dp(6)],
                spacing=dp(8),
                md_bg_color=bg_color,
                radius=[8, 8, 8, 8]
            )

            # Add subtle hover effect with left accent
            with entry_row.canvas.before:
                Color(*Colors.LIGHT_GREEN, 0.7)
                entry_row.accent = RoundedRectangle(
                    pos=entry_row.pos,
                    size=(dp(3), entry_row.height),
                    radius=[8, 0, 0, 8]
                )

            def update_accent(instance, value, accent=entry_row.accent):
                accent.pos = instance.pos
                accent.size = (dp(3), instance.height)

            entry_row.bind(pos=update_accent, size=update_accent)

            # Add data columns
            for key in ["Name", "Role", "Animal", "Location", "Date", "Shift Start", "Shift End"]:
                lbl = MDLabel(
                    text=row.get(key, ""),
                    font_name=Typography.FONT_NAME,
                    font_size=Typography.BODY_SMALL,
                    theme_text_color="Custom",
                    text_color=Colors.WHITE,
                    halign="left",
                    padding=[dp(5), 0]
                )
                entry_row.add_widget(lbl)
            
            # Add edit/delete buttons if user has permission
            if self.backend.can_edit():
                actions_box = MDBoxLayout(
                    orientation='horizontal',
                    size_hint_x=None,
                    width=dp(120),
                    spacing=dp(5)
                )
                
                edit_btn = MDFlatButton(
                    text='EDIT',
                    font_name=Typography.FONT_NAME,
                    font_size='12sp',
                    theme_text_color="Custom",
                    text_color=Colors.LIGHT_GREEN,
                    size_hint=(None, None),
                    size=(dp(55), dp(32)),
                    on_release=lambda x, r=row: self.edit_entry(r)
                )
                
                delete_btn = MDFlatButton(
                    text='DEL',
                    font_name=Typography.FONT_NAME,
                    font_size='12sp',
                    theme_text_color="Custom",
                    text_color=Colors.RED,
                    size_hint=(None, None),
                    size=(dp(50), dp(32)),
                    on_release=lambda x, r=row: self.delete_entry(r)
                )
                
                actions_box.add_widget(edit_btn)
                actions_box.add_widget(delete_btn)
                entry_row.add_widget(actions_box)

            self.grid.add_widget(entry_row)
            


    def apply_filters(self, instance):
        """Apply date and name filters to schedule"""
        date_filter = self.date_input.text.strip()
        name_filter = self.search_staff.text.strip()
        
        # Reload schedule with filters
        self.display_current_schedule(date_filter=date_filter, name_filter=name_filter)
    
    def edit_entry(self, entry: dict):
        """Open dialog to edit a schedule entry"""
        from kivymd.uix.dialog import MDDialog
        
        content = MDBoxLayout(
            orientation="vertical",
            spacing=dp(12),
            padding=[dp(20), dp(15)]
        )
        
        # Pre-fill with existing data
        name_input = MDTextField(
            text=entry.get('Name', ''),
            hint_text="Staff Name",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            size_hint_y=None,
            height=dp(45)
        )
        
        role_input = MDTextField(
            text=entry.get('Role', ''),
            hint_text="Role",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            size_hint_y=None,
            height=dp(45)
        )
        
        animal_input = MDTextField(
            text=entry.get('Animal', ''),
            hint_text="Animal Assignment",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            size_hint_y=None,
            height=dp(45)
        )
        
        location_input = MDTextField(
            text=entry.get('Location', ''),
            hint_text="Location",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            size_hint_y=None,
            height=dp(45)
        )
        
        date_input = MDTextField(
            text=entry.get('Date', ''),
            hint_text="Date (YYYY-MM-DD)",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            size_hint_y=None,
            height=dp(45)
        )
        
        start_input = MDTextField(
            text=entry.get('Shift Start', ''),
            hint_text="Start Time",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            size_hint_y=None,
            height=dp(45)
        )
        
        end_input = MDTextField(
            text=entry.get('Shift End', ''),
            hint_text="End Time",
            mode="rectangle",
            font_name=Typography.FONT_NAME,
            size_hint_y=None,
            height=dp(45)
        )
        
        def save_changes(instance):
            new_data = {
                "Name": name_input.text.strip(),
                "Role": role_input.text.strip(),
                "Animal": animal_input.text.strip(),
                "Location": location_input.text.strip(),
                "Date": date_input.text.strip(),
                "Shift Start": start_input.text.strip(),
                "Shift End": end_input.text.strip()
            }
            
            if self.backend.update_entry(entry, new_data):
                self.display_current_schedule()
                dialog.dismiss()
            else:
                print("Failed to update entry")
        
        button_box = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(50),
            spacing=dp(10)
        )
        
        cancel_btn = MDFlatButton(
            text="CANCEL",
            font_name=Typography.FONT_NAME,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GRAY
        )
        
        save_btn = MDRaisedButton(
            text="SAVE",
            font_name=Typography.FONT_NAME,
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            on_release=save_changes
        )
        
        button_box.add_widget(cancel_btn)
        button_box.add_widget(Widget(size_hint_x=1))
        button_box.add_widget(save_btn)
        
        # Add all fields
        content.add_widget(name_input)
        content.add_widget(role_input)
        content.add_widget(animal_input)
        content.add_widget(location_input)
        content.add_widget(date_input)
        content.add_widget(start_input)
        content.add_widget(end_input)
        content.add_widget(button_box)
        
        dialog = MDDialog(
            title="Edit Schedule Entry",
            type='custom',
            content_cls=content,
            size_hint=(0.85, None),
            height=dp(550)
        )
        
        cancel_btn.bind(on_release=dialog.dismiss)
        dialog.open()
    
    def delete_entry(self, entry: dict):
        """Delete a schedule entry with confirmation"""
        from kivymd.uix.dialog import MDDialog
        
        def confirm_delete(instance):
            if self.backend.delete_entry(entry):
                self.display_current_schedule()
                print(f"Deleted entry for {entry.get('Name')}")
            else:
                print("Failed to delete entry")
            dialog.dismiss()
        
        dialog = MDDialog(
            title="Confirm Delete",
            text=f"Delete schedule for {entry.get('Name')} on {entry.get('Date')}?",
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    font_name=Typography.FONT_NAME,
                    theme_text_color="Custom",
                    text_color=Colors.LIGHT_GRAY
                ),
                MDRaisedButton(
                    text="DELETE",
                    font_name=Typography.FONT_NAME,
                    md_bg_color=Colors.RED,
                    text_color=Colors.WHITE,
                    on_release=confirm_delete
                )
            ]
        )
        
        dialog.buttons[0].bind(on_release=dialog.dismiss)
        dialog.open()
    
    # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
    # * Action functions for the buttons and other controls
    # !  | found below
    # !  V
    # !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
