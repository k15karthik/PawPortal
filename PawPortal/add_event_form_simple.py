"""
Simple ADD EVENT Form - Working version
"""
from datetime import datetime
from kivy.metrics import dp
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.textfield import MDTextField
from theme import Colors, Typography, Spacing


class SimpleAddEventForm(MDBoxLayout):
    """Simple form for adding calendar events"""

    def __init__(self, app=None, calendar_db=None, on_event_created=None, on_close=None, **kwargs):
        super().__init__(orientation='vertical', padding=dp(20), spacing=dp(15), **kwargs)
        self.app = app
        self.calendar_db = calendar_db
        self.on_event_created = on_event_created
        self.on_close = on_close
        self.md_bg_color = Colors.DARKEST_GRAY

        # Build the simple form
        self.build_form()

    def build_form(self):
        """Build a simple working form"""
        # Scroll view
        scroll = ScrollView()

        # Main container
        container = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=dp(12),
            padding=dp(10)
        )
        container.bind(minimum_height=container.setter('height'))

        # Title
        title = Label(
            text='ADD NEW EVENT',
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size='20sp',
            bold=True,
            size_hint_y=None,
            height=dp(50)
        )
        container.add_widget(title)

        # EVENT NAME
        name_label = Label(
            text='Event Name *',
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            size_hint_y=None,
            height=dp(30)
        )
        container.add_widget(name_label)

        self.event_name = MDTextField(
            hint_text='Enter event name',
            mode='rectangle',
            size_hint_y=None,
            height=dp(45)
        )
        container.add_widget(self.event_name)

        # EVENT TYPE
        type_label = Label(
            text='Event Type *',
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            size_hint_y=None,
            height=dp(30)
        )
        container.add_widget(type_label)

        self.event_type = MDTextField(
            hint_text='Feeding Schedule / Medical Checkup / etc',
            mode='rectangle',
            size_hint_y=None,
            height=dp(45)
        )
        container.add_widget(self.event_type)

        # ANIMAL TYPE
        animal_label = Label(
            text='Animal Type *',
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            size_hint_y=None,
            height=dp(30)
        )
        container.add_widget(animal_label)

        self.animal_type = MDTextField(
            hint_text='Lion / Elephant / Giraffe / etc',
            mode='rectangle',
            size_hint_y=None,
            height=dp(45)
        )
        container.add_widget(self.animal_type)

        # ENCLOSURE
        enclosure_label = Label(
            text='Enclosure Location *',
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            size_hint_y=None,
            height=dp(30)
        )
        container.add_widget(enclosure_label)

        self.enclosure = MDTextField(
            hint_text='African Savanna / Primate House / etc',
            mode='rectangle',
            size_hint_y=None,
            height=dp(45)
        )
        container.add_widget(self.enclosure)

        # DATE
        date_label = Label(
            text='Date (YYYY-MM-DD) *',
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            size_hint_y=None,
            height=dp(30)
        )
        container.add_widget(date_label)

        self.event_date = MDTextField(
            hint_text='2025-12-31',
            mode='rectangle',
            size_hint_y=None,
            height=dp(45)
        )
        container.add_widget(self.event_date)

        # START TIME
        start_label = Label(
            text='Start Time (HH:MM) *',
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            size_hint_y=None,
            height=dp(30)
        )
        container.add_widget(start_label)

        self.start_time = MDTextField(
            hint_text='09:00',
            mode='rectangle',
            size_hint_y=None,
            height=dp(45)
        )
        container.add_widget(self.start_time)

        # END TIME
        end_label = Label(
            text='End Time (HH:MM) *',
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            size_hint_y=None,
            height=dp(30)
        )
        container.add_widget(end_label)

        self.end_time = MDTextField(
            hint_text='10:00',
            mode='rectangle',
            size_hint_y=None,
            height=dp(45)
        )
        container.add_widget(self.end_time)

        # NOTES
        notes_label = Label(
            text='Notes (Optional)',
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size='14sp',
            size_hint_y=None,
            height=dp(30)
        )
        container.add_widget(notes_label)

        self.notes = MDTextField(
            hint_text='Additional notes...',
            mode='rectangle',
            size_hint_y=None,
            height=dp(80),
            multiline=True
        )
        container.add_widget(self.notes)

        # ERROR MESSAGE
        self.error_msg = Label(
            text='',
            color=Colors.RED,
            font_name=Typography.FONT_NAME,
            font_size='12sp',
            size_hint_y=None,
            height=dp(40)
        )
        container.add_widget(self.error_msg)

        # BUTTONS
        button_box = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(50),
            spacing=dp(10)
        )

        cancel_btn = MDFlatButton(
            text='CANCEL',
            font_name=Typography.FONT_NAME,
            theme_text_color='Custom',
            text_color=Colors.LIGHT_GRAY,
            size_hint_x=0.5,
            on_release=self._on_cancel
        )
        button_box.add_widget(cancel_btn)

        save_btn = MDRaisedButton(
            text='SAVE',
            font_name=Typography.FONT_NAME,
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            size_hint_x=0.5,
            on_release=self._on_save
        )
        button_box.add_widget(save_btn)

        container.add_widget(button_box)

        scroll.add_widget(container)
        self.add_widget(scroll)

    def _on_cancel(self, instance):
        """Cancel button clicked"""
        if self.on_close:
            self.on_close()

    def _on_save(self, instance):
        """Save button clicked - validate and save"""
        # Get values
        name = self.event_name.text.strip()
        event_type = self.event_type.text.strip()
        animal = self.animal_type.text.strip()
        enclosure = self.enclosure.text.strip()
        date_str = self.event_date.text.strip()
        start = self.start_time.text.strip()
        end = self.end_time.text.strip()
        notes = self.notes.text.strip()

        # Validate
        if not name:
            self.error_msg.text = '❌ Event name is required'
            return

        if not event_type:
            self.error_msg.text = '❌ Event type is required'
            return

        if not animal:
            self.error_msg.text = '❌ Animal type is required'
            return

        if not enclosure:
            self.error_msg.text = '❌ Enclosure is required'
            return

        if not date_str:
            self.error_msg.text = '❌ Date is required'
            return

        # Validate date format and is future
        try:
            event_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            if event_date < datetime.now().date():
                self.error_msg.text = '❌ Cannot schedule events in the past'
                return
        except ValueError:
            self.error_msg.text = '❌ Invalid date format (use YYYY-MM-DD)'
            return

        if not start:
            self.error_msg.text = '❌ Start time is required'
            return

        if not end:
            self.error_msg.text = '❌ End time is required'
            return

        # Validate times
        try:
            start_h, start_m = map(int, start.split(':'))
            end_h, end_m = map(int, end.split(':'))
            start_mins = start_h * 60 + start_m
            end_mins = end_h * 60 + end_m

            if end_mins <= start_mins:
                self.error_msg.text = '❌ End time must be after start time'
                return
        except ValueError:
            self.error_msg.text = '❌ Invalid time format (use HH:MM)'
            return

        # Save to database
        try:
            if self.calendar_db:
                self.calendar_db.add_appointment(
                    username=self.app.current_user_id if hasattr(self.app, 'current_user_id') else 'system',
                    date=date_str,
                    time=start,
                    description=name,
                    animal_name=animal,
                    animal_type=event_type
                )

            self.error_msg.text = '✓ Event saved successfully!'
            self.error_msg.color = Colors.LIGHT_GREEN

            # Close after 1 second
            from kivy.clock import Clock
            Clock.schedule_once(lambda dt: self._on_cancel(None), 1)
        except Exception as e:
            self.error_msg.text = f'❌ Error: {str(e)}'
