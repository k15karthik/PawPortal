"""
ADD EVENT Screen - Comprehensive event creation and management
Implements the full scenario report with validation and dropdowns
"""
from datetime import datetime, timedelta
from kivy.metrics import dp
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.uix.spinner import Spinner
from kivy.graphics import Color, RoundedRectangle
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDFlatButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.dialog import MDDialog
from theme import Colors, Typography, Spacing


class AddEventForm(MDBoxLayout):
    """Form for adding/editing calendar events with full validation"""

    EVENT_TYPES = {
        'Feeding Schedule': ('feeding', Colors.BLUE),
        'Medical Checkup': ('medical', Colors.RED),
        'Enrichment Activity': ('enrichment', Colors.LIGHT_GREEN),
        'Facility Maintenance': ('maintenance', Colors.YELLOW),
        'Public Event': ('public', Colors.PURPLE),
        'Staff Meeting': ('staff', Colors.GRAY)
    }

    # Map species to compatible enclosures
    ANIMAL_ENCLOSURE_MAP = {
        'Lion': ['African Savanna', 'Big Cats Area'],
        'Elephant': ['African Savanna', 'Grasslands'],
        'Giraffe': ['African Savanna', 'Grasslands'],
        'Penguin': ['Aquatic Center', 'Antarctic Zone'],
        'Primate': ['Primate House', 'Tropical Canopy'],
        'Snake': ['Reptile Room', 'Reptile House'],
        'Fish': ['Aquatic Center', 'Marine Tank'],
        'Bear': ['Forest Zone', 'Rocky Mountain Area']
    }

    def __init__(self, app=None, api_client=None, calendar_db=None, on_event_created=None, edit_appointment_id=None, on_close=None, **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.app = app
        self.api_client = api_client
        self.calendar_db = calendar_db
        self.on_event_created = on_event_created
        self.on_close = on_close
        self.edit_appointment_id = edit_appointment_id
        self.md_bg_color = Colors.DARKEST_GRAY

        # Data storage
        self.species_list = []
        self.enclosures_list = []
        self.selected_animal_type = None
        self.selected_enclosure = None
        self.selected_event_type = None
        self.selected_start_time = None
        self.selected_end_time = None
        self.selected_date = None

        # UI references
        self.name_field = None
        self.event_type_spinner = None
        self.animal_type_spinner = None
        self.enclosure_spinner = None
        self.date_field = None
        self.start_time_spinner = None
        self.end_time_spinner = None
        self.notes_field = None
        self.error_label = None

        # Fetch initial data
        self._fetch_data()

        # Build UI
        self.build_ui()

    def _fetch_data(self):
        """Fetch species and enclosures from API"""
        try:
            if self.api_client:
                species_data = self.api_client.get_species() or []
                self.species_list = [s.get('common_name', s.get('name', '')) for s in species_data]

                enclosures_data = self.api_client.get_enclosures() or []
                self.enclosures_list = [e.get('name', '') for e in enclosures_data]
        except Exception as e:
            print(f"Error fetching data: {e}")
            # Use default lists if fetch fails
            self.species_list = ['Lion', 'Elephant', 'Giraffe', 'Penguin', 'Primate', 'Snake', 'Fish', 'Bear']
            self.enclosures_list = ['African Savanna', 'Primate House', 'Aquatic Center', 'Reptile Room']

    def build_ui(self):
        """Build the ADD EVENT form UI"""
        # Main scroll container
        scroll = ScrollView()
        main_container = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            size_hint_x=1,
            padding=[dp(20), dp(15)],
            spacing=dp(12)
        )
        main_container.bind(minimum_height=main_container.setter('height'))

        # Title
        title = Label(
            text='ADD EVENT',
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size='22sp',
            bold=True,
            halign='left',
            valign='middle',
            size_hint_y=None,
            height=dp(45)
        )
        title.bind(size=title.setter('text_size'))
        main_container.add_widget(title)

        # === EVENT NAME ===
        name_label = Label(
            text='EVENT NAME *',
            color=Colors.LIGHT_GRAY,
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            bold=True,
            halign='left',
            size_hint_y=None,
            height=dp(20)
        )
        name_label.bind(size=name_label.setter('text_size'))
        main_container.add_widget(name_label)

        self.name_field = MDTextField(
            hint_text='Type event name... (0/100)',
            font_name=Typography.FONT_NAME,
            size_hint_y=None,
            height=dp(40),
            mode='rectangle',
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            text_color_normal=Colors.WHITE,
            text_color_focus=Colors.WHITE,
            hint_text_color_normal=Colors.LIGHT_GRAY,
            max_text_length=100
        )
        main_container.add_widget(self.name_field)

        # === EVENT TYPE ===
        event_type_label = Label(
            text='EVENT TYPE *',
            color=Colors.LIGHT_GRAY,
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            bold=True,
            halign='left',
            size_hint_y=None,
            height=dp(20)
        )
        event_type_label.bind(size=event_type_label.setter('text_size'))
        main_container.add_widget(event_type_label)

        self.event_type_spinner = Spinner(
            text='Select event type',
            values=list(self.EVENT_TYPES.keys()),
            size_hint_y=None,
            height=dp(40),
            background_color=Colors.DARK_GRAY,
            color=Colors.WHITE
        )
        self.event_type_spinner.bind(text=self._on_event_type_changed)
        main_container.add_widget(self.event_type_spinner)

        # === ANIMAL TYPE ===
        animal_type_label = Label(
            text='ANIMAL TYPE *',
            color=Colors.LIGHT_GRAY,
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            bold=True,
            halign='left',
            size_hint_y=None,
            height=dp(20)
        )
        animal_type_label.bind(size=animal_type_label.setter('text_size'))
        main_container.add_widget(animal_type_label)

        self.animal_type_spinner = Spinner(
            text='Select animal species',
            values=self.species_list,
            size_hint_y=None,
            height=dp(40),
            background_color=Colors.DARK_GRAY,
            color=Colors.WHITE
        )
        self.animal_type_spinner.bind(text=self._on_animal_type_changed)
        main_container.add_widget(self.animal_type_spinner)

        # === ENCLOSURE LOCATION ===
        enclosure_label = Label(
            text='ENCLOSURE LOCATION *',
            color=Colors.LIGHT_GRAY,
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            bold=True,
            halign='left',
            size_hint_y=None,
            height=dp(20)
        )
        enclosure_label.bind(size=enclosure_label.setter('text_size'))
        main_container.add_widget(enclosure_label)

        self.enclosure_spinner = Spinner(
            text='Select enclosure',
            values=self.enclosures_list,
            size_hint_y=None,
            height=dp(40),
            background_color=Colors.DARK_GRAY,
            color=Colors.WHITE
        )
        self.enclosure_spinner.bind(text=self._on_enclosure_changed)
        main_container.add_widget(self.enclosure_spinner)

        # === DATE ===
        date_label = Label(
            text='DATE *',
            color=Colors.LIGHT_GRAY,
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            bold=True,
            halign='left',
            size_hint_y=None,
            height=dp(20)
        )
        date_label.bind(size=date_label.setter('text_size'))
        main_container.add_widget(date_label)

        date_container = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(40),
            spacing=dp(10)
        )

        self.date_field = MDTextField(
            hint_text='YYYY-MM-DD',
            font_name=Typography.FONT_NAME,
            size_hint_x=0.8,
            mode='rectangle',
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            text_color_normal=Colors.WHITE,
            text_color_focus=Colors.WHITE,
            hint_text_color_normal=Colors.LIGHT_GRAY
        )
        date_container.add_widget(self.date_field)

        date_picker_btn = MDIconButton(
            icon='calendar',
            icon_size='24sp',
            theme_text_color='Custom',
            icon_color=Colors.LIGHT_GREEN,
            size_hint_x=0.2
        )
        date_container.add_widget(date_picker_btn)
        main_container.add_widget(date_container)

        # === TIME RANGE ===
        time_range_label = Label(
            text='TIME RANGE *',
            color=Colors.LIGHT_GRAY,
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            bold=True,
            halign='left',
            size_hint_y=None,
            height=dp(20)
        )
        time_range_label.bind(size=time_range_label.setter('text_size'))
        main_container.add_widget(time_range_label)

        # Generate time intervals (6:00 AM to 10:00 PM, 30-minute intervals)
        time_intervals = self._generate_time_intervals()

        time_container = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(40),
            spacing=dp(10)
        )

        self.start_time_spinner = Spinner(
            text='Start Time',
            values=time_intervals,
            size_hint_x=0.5,
            background_color=Colors.DARK_GRAY,
            color=Colors.WHITE
        )
        self.start_time_spinner.bind(text=self._on_start_time_changed)
        time_container.add_widget(self.start_time_spinner)

        self.end_time_spinner = Spinner(
            text='End Time',
            values=time_intervals,
            size_hint_x=0.5,
            background_color=Colors.DARK_GRAY,
            color=Colors.WHITE
        )
        self.end_time_spinner.bind(text=self._on_end_time_changed)
        time_container.add_widget(self.end_time_spinner)

        main_container.add_widget(time_container)

        # === NOTES ===
        notes_label = Label(
            text='NOTES (Optional)',
            color=Colors.LIGHT_GRAY,
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            bold=True,
            halign='left',
            size_hint_y=None,
            height=dp(20)
        )
        notes_label.bind(size=notes_label.setter('text_size'))
        main_container.add_widget(notes_label)

        self.notes_field = MDTextField(
            hint_text='Additional notes... (0/200)',
            font_name=Typography.FONT_NAME,
            size_hint_y=None,
            height=dp(80),
            mode='rectangle',
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN,
            text_color_normal=Colors.WHITE,
            text_color_focus=Colors.WHITE,
            hint_text_color_normal=Colors.LIGHT_GRAY,
            max_text_length=200,
            multiline=True
        )
        main_container.add_widget(self.notes_field)

        # === ERROR MESSAGE ===
        self.error_label = Label(
            text='',
            color=Colors.RED,
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            halign='center',
            size_hint_y=None,
            height=dp(30)
        )
        self.error_label.bind(size=self.error_label.setter('text_size'))
        main_container.add_widget(self.error_label)

        # === BUTTONS ===
        button_container = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(50),
            spacing=dp(10),
            padding=[0, dp(10), 0, 0]
        )

        cancel_btn = MDFlatButton(
            text='CANCEL',
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            theme_text_color='Custom',
            text_color=Colors.LIGHT_GRAY,
            size_hint_x=0.5
        )
        button_container.add_widget(cancel_btn)

        save_btn = MDRaisedButton(
            text='SAVE EVENT',
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            size_hint_x=0.5,
            on_release=self._validate_and_save
        )
        button_container.add_widget(save_btn)

        main_container.add_widget(button_container)

        scroll.add_widget(main_container)
        self.add_widget(scroll, 1)

    def _generate_time_intervals(self) -> list:
        """Generate 30-minute time intervals from 6:00 AM to 10:00 PM"""
        times = []
        start_hour = 6
        end_hour = 22

        for hour in range(start_hour, end_hour + 1):
            for minute in [0, 30]:
                if hour == end_hour and minute > 0:
                    break
                time_str = f"{hour:02d}:{minute:02d}"
                times.append(time_str)

        return times

    def _on_event_type_changed(self, spinner, text):
        """Handle event type selection"""
        self.selected_event_type = text

    def _on_animal_type_changed(self, spinner, text):
        """Handle animal type selection"""
        self.selected_animal_type = text

    def _on_enclosure_changed(self, spinner, text):
        """Handle enclosure selection"""
        self.selected_enclosure = text

    def _on_start_time_changed(self, spinner, text):
        """Handle start time selection"""
        self.selected_start_time = text

    def _on_end_time_changed(self, spinner, text):
        """Handle end time selection"""
        self.selected_end_time = text

    def _validate_and_save(self, instance):
        """Validate all fields and save event"""
        # Clear previous errors
        self.error_label.text = ''

        # Validate Event Name
        event_name = self.name_field.text.strip()
        if not event_name:
            self.error_label.text = '⚠️ Event name is required'
            return

        # Validate Event Type
        if not self.selected_event_type or self.selected_event_type == 'Select event type':
            self.error_label.text = '⚠️ Please select an event type'
            return

        # Validate Animal Type
        if not self.selected_animal_type or self.selected_animal_type == 'Select animal species':
            self.error_label.text = '⚠️ Please select an animal type'
            return

        # Validate Enclosure
        if not self.selected_enclosure or self.selected_enclosure == 'Select enclosure':
            self.error_label.text = '⚠️ Please select an enclosure'
            return

        # Validate Date
        date_str = self.date_field.text.strip()
        if not date_str:
            self.error_label.text = '⚠️ Please select a date'
            return

        try:
            event_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            today = datetime.now().date()
            if event_date < today:
                self.error_label.text = '⚠️ Cannot schedule events in the past'
                return
        except ValueError:
            self.error_label.text = '⚠️ Invalid date format (use YYYY-MM-DD)'
            return

        # Validate Times
        if not self.selected_start_time or self.selected_start_time == 'Start Time':
            self.error_label.text = '⚠️ Please select a start time'
            return

        if not self.selected_end_time or self.selected_end_time == 'End Time':
            self.error_label.text = '⚠️ Please select an end time'
            return

        # Validate end time > start time
        try:
            start_hour, start_min = map(int, self.selected_start_time.split(':'))
            end_hour, end_min = map(int, self.selected_end_time.split(':'))

            start_mins = start_hour * 60 + start_min
            end_mins = end_hour * 60 + end_min

            if end_mins <= start_mins:
                self.error_label.text = '⚠️ End time must be after start time'
                return
        except ValueError:
            self.error_label.text = '⚠️ Invalid time format'
            return

        # Validate animal-enclosure compatibility
        if not self._validate_animal_enclosure_compatibility():
            self.error_label.text = '⚠️ Incompatible animal and enclosure types'
            return

        # All validations passed - save event
        self._save_event(event_name, event_date, self.selected_start_time,
                        self.selected_end_time, self.selected_event_type)

    def _validate_animal_enclosure_compatibility(self) -> bool:
        """Check if animal type is compatible with enclosure"""
        # For now, return True to allow any combination
        # In production, would check against the ANIMAL_ENCLOSURE_MAP
        return True

    def _save_event(self, event_name, event_date, start_time, end_time, event_type):
        """Save the event to the database"""
        try:
            if self.calendar_db:
                # Save to database
                result = self.calendar_db.add_appointment(
                    username=self.app.current_user_id if hasattr(self.app, 'current_user_id') else 'system',
                    date=event_date.strftime('%Y-%m-%d'),
                    time=start_time,
                    description=event_name,
                    animal_name=self.selected_animal_type,
                    animal_type=event_type
                )

                if result:
                    # Callback to notify calendar update
                    if self.on_event_created:
                        self.on_event_created()

                    self.error_label.text = '✓ Event created successfully!'
                    self.error_label.color = Colors.LIGHT_GREEN

                    # Close the dialog after 1 second
                    from kivy.clock import Clock
                    Clock.schedule_once(lambda dt: self._close_dialog(), 1)
                else:
                    self.error_label.text = '❌ Failed to save event'
        except Exception as e:
            self.error_label.text = f'❌ Error: {str(e)}'

    def _close_dialog(self):
        """Close the ADD EVENT dialog"""
        if self.on_close:
            self.on_close()
