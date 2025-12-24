from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDFlatButton, MDRaisedButton, MDIconButton
from kivymd.uix.dialog import MDDialog
from kivy.uix.label import Label
from kivy.uix.gridlayout import GridLayout
from kivy.graphics import Color, Line, Ellipse, RoundedRectangle
from datetime import datetime
import calendar
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.metrics import dp
from theme import Colors, Typography, Spacing


class SimpleCalendarWidget(MDBoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = 0
        self.padding = 20
        self.md_bg_color = (0.172, 0.188, 0.180, 1)  # #2C302E (darkest)
        
        # Current date
        self.current_date = datetime.now()
        
        # Header with month/year and navigation
        header = MDBoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height='60dp',
            spacing=10,
            padding=[0, 0, 0, 20]
        )
        
        # Previous month button
        prev_btn = MDFlatButton(
            text='<',
            font_size='20sp',
            on_release=self.prev_month,
            theme_text_color="Custom",
            text_color=(0.565, 0.584, 0.565, 1),  # #909590 (medium gray)
            size_hint=(None, None),
            size=('40dp', '40dp')
        )
        
        # Month/Year label
        self.month_year_label = Label(
            text='',
            font_name='BebasNeue',
            font_size='28sp',
            color=(0.605, 0.883, 0.616, 1),  # #9AE19D (light green)
            halign='center'
        )
        self.month_year_label.bind(size=self.month_year_label.setter('text_size'))
        
        # Next month button
        next_btn = MDFlatButton(
            text='>',
            font_size='20sp',
            on_release=self.next_month,
            theme_text_color="Custom",
            text_color=(0.565, 0.584, 0.565, 1),  # #909590 (medium gray)
            size_hint=(None, None),
            size=('40dp', '40dp')
        )
        
        header.add_widget(prev_btn)
        header.add_widget(self.month_year_label)
        header.add_widget(next_btn)
        
        # Day labels - abbreviated names for cleaner look
        day_labels = GridLayout(
            cols=7,
            size_hint=(1, None),
            height='40dp',
            spacing=0,
            padding=[0, 0, 0, 10]
        )

        for day in ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']:
            day_label = Label(
                text=day,
                font_name='BebasNeue',
                font_size='14sp',
                color=(0.605, 0.883, 0.616, 1),  # Light green for better visibility
                halign='center',
                bold=True
            )
            day_label.bind(size=day_label.setter('text_size'))
            day_labels.add_widget(day_label)
        
        # Calendar grid
        self.calendar_grid = GridLayout(
            cols=7,
            spacing=1
        )
        
        self.add_widget(header)
        self.add_widget(day_labels)
        self.add_widget(self.calendar_grid)
        
        # Optional callbacks supplied by parent screen
        # - has_appointments_fn(date_str: str) -> bool
        # - get_appointments_fn(date_str: str) -> list[tuple]
        # - on_edit_appointment_fn(appointment_id: int) - callback when edit is clicked
        # - on_delete_appointment_fn(appointment_id: int) - callback when delete is clicked
        self.has_appointments_fn = None
        self.get_appointments_fn = None
        self.on_edit_appointment_fn = None
        self.on_delete_appointment_fn = None
        # Display calendar
        self.update_calendar()
    
    def prev_month(self, instance):
        if self.current_date.month == 1:
            self.current_date = self.current_date.replace(year=self.current_date.year - 1, month=12)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month - 1)
        self.update_calendar()
    
    def next_month(self, instance):
        if self.current_date.month == 12:
            self.current_date = self.current_date.replace(year=self.current_date.year + 1, month=1)
        else:
            self.current_date = self.current_date.replace(month=self.current_date.month + 1)
        self.update_calendar()
    
    def update_calendar(self):
        self.calendar_grid.clear_widgets()

        # Update header with pipe separator
        self.month_year_label.text = self.current_date.strftime('%B | %Y')

        # Get calendar data (Sunday start)
        year = self.current_date.year
        month = self.current_date.month
        cal = calendar.Calendar(firstweekday=6)
        month_days = cal.monthdayscalendar(year, month)

        today = datetime.now()
        today_date = (today.year, today.month, today.day)
        
        # Add day cells with minimal design
        for week in month_days:
            for day in week:
                if day == 0:
                    # Empty cell - lighter gray to distinguish from regular days
                    empty_box = MDBoxLayout(
                        md_bg_color=(0.210, 0.220, 0.215, 1)  # Slightly lighter than dark gray
                    )
                    # Add subtle border for empty cells
                    with empty_box.canvas.after:
                        Color(0.172, 0.188, 0.180, 1)  # #2C302E (darkest)
                        empty_box.border_line = Line(
                            rectangle=(empty_box.x, empty_box.y, empty_box.width, empty_box.height),
                            width=1
                        )
                    empty_box.bind(pos=self.update_border, size=self.update_border)
                    self.calendar_grid.add_widget(empty_box)
                else:
                    # Day cell
                    is_today = (year, month, day) == today_date
                    day_box = MDBoxLayout(
                        md_bg_color=(0.278, 0.290, 0.282, 1),  # #474A48 (darker gray)
                        padding=10,
                        size_hint_y=None,
                        height='80dp'  # Increased height for better tappability
                    )
                    date_str = f"{year:04d}-{month:02d}-{day:02d}"

                    # Day number - top left aligned
                    day_label = Label(
                        text=str(day),
                        font_name='BebasNeue',
                        font_size='16sp',
                        color=(1, 1, 1, 1),  # White text
                        halign='left',
                        valign='top'
                    )
                    day_label.bind(size=day_label.setter('text_size'))

                    day_box.add_widget(day_label)

                    # Add border - thicker for better visibility
                    border_color = (0.605, 0.883, 0.616, 1) if is_today else (0.172, 0.188, 0.180, 1)
                    border_width = 2 if is_today else 1

                    with day_box.canvas.after:
                        Color(*border_color)
                        day_box.border_line = Line(
                            rectangle=(day_box.x, day_box.y, day_box.width, day_box.height),
                            width=border_width
                        )
                    
                    # Mark a small dot if there are appointments for the day
                    day_box.dot = None
                    if callable(self.has_appointments_fn):
                        try:
                            has_appts = bool(self.has_appointments_fn(date_str))
                        except Exception:
                            has_appts = False
                        if has_appts:
                            with day_box.canvas.after:
                                Color(0.605, 0.883, 0.616, 1)  # light green
                                day_box.dot = Ellipse(size=(6, 6))
                            # keep the dot anchored to the bottom-right of the day cell
                            def _update_dot(instance, *args):
                                if getattr(instance, 'dot', None):
                                    # top-right corner of the day cell
                                    instance.dot.pos = (instance.x + instance.width - 12, instance.y + instance.height - 12)
                            day_box.bind(pos=_update_dot, size=_update_dot)
                            _update_dot(day_box)

                    # Tap to open a dialog listing appointments for this date
                    def _on_touch_up(instance, touch, ds=date_str):
                        if instance.collide_point(*touch.pos):
                            self.open_day_appointments(ds)
                        return False
                    day_box.bind(on_touch_up=_on_touch_up)

                    day_box.bind(pos=self.update_border, size=self.update_border)
                    
                    self.calendar_grid.add_widget(day_box)
    
    def update_border(self, instance, value):
        if hasattr(instance, 'border_line'):
            instance.border_line.rectangle = (instance.x, instance.y, instance.width, instance.height)

    def open_day_appointments(self, date_str: str):
        # Get appointments via callback
        rows = []
        if callable(self.get_appointments_fn):
            try:
                rows = self.get_appointments_fn(date_str) or []
            except Exception:
                rows = []

        if not rows:
            container = MDBoxLayout(
                orientation='vertical',
                padding=[20, 20, 20, 20],
                spacing=8,
                size_hint_y=None,
                md_bg_color=Colors.DARKEST_GRAY
            )
            container.bind(minimum_height=container.setter('height'))

            content_label = Label(
                text=f"No appointments on {date_str}",
                color=Colors.LIGHT_GRAY,
                font_name=Typography.FONT_NAME,
                font_size=Typography.BODY_MEDIUM,
                halign='center',
                size_hint_y=None,
                height=40
            )
            content_label.bind(size=content_label.setter('text_size'))
            container.add_widget(content_label)

            self._dialog = MDDialog(
                title="Appointments",
                type="custom",
                content_cls=container,
                md_bg_color=Colors.DARK_GRAY
            )
            self._dialog.open()
            return

        # Build a scrollable list of appointments with three-dot menu
        scroll = ScrollView(size_hint=(1, 1))
        list_box = MDBoxLayout(
            orientation='vertical',
            padding=[12, 12, 12, 12],
            spacing=12,
            size_hint_y=None,
            md_bg_color=Colors.DARKEST_GRAY
        )
        list_box.bind(minimum_height=list_box.setter('height'))

        # Add border around list box
        with list_box.canvas.before:
            Color(*Colors.LIGHT_GREEN)
            list_box.border = Line(
                rectangle=(list_box.x, list_box.y, list_box.width, list_box.height),
                width=2
            )

        list_box.bind(pos=lambda i, v: setattr(list_box.border, 'rectangle',
                                                (list_box.x, list_box.y, list_box.width, list_box.height)),
                      size=lambda i, v: setattr(list_box.border, 'rectangle',
                                               (list_box.x, list_box.y, list_box.width, list_box.height)))

        for (_id, username, d, t, desc, animal_name, animal_type) in rows:
            # Create event container with three-dot menu
            event_container = MDBoxLayout(
                orientation='vertical',
                size_hint_y=None,
                height='110dp',
                spacing=4,
                padding=[12, 10, 12, 10],
                md_bg_color=Colors.DARK_GRAY
            )

            # Add rounded background with light green accent
            with event_container.canvas.before:
                # Main background
                Color(*Colors.DARK_GRAY)
                event_container.bg_rect = RoundedRectangle(
                    pos=event_container.pos,
                    size=event_container.size,
                    radius=[10, 10, 10, 10]
                )
                # Left accent bar
                Color(*Colors.LIGHT_GREEN)
                event_container.accent_rect = RoundedRectangle(
                    pos=(event_container.x, event_container.y),
                    size=(4, event_container.height),
                    radius=[10, 0, 0, 10]
                )

            event_container.bind(
                pos=lambda i, v, rect=event_container.bg_rect, accent=event_container.accent_rect: (
                    setattr(rect, 'pos', v),
                    setattr(accent, 'pos', (v[0], v[1]))
                ),
                size=lambda i, v, rect=event_container.bg_rect, accent=event_container.accent_rect: (
                    setattr(rect, 'size', v),
                    setattr(accent, 'size', (4, v[1]))
                )
            )

            # Top row: Time and menu button
            top_row = MDBoxLayout(
                orientation='horizontal',
                size_hint_y=None,
                height='28dp',
                spacing=8
            )

            # Time label (prominent)
            time_label = Label(
                text=f"⏰ {t}",
                color=Colors.LIGHT_GREEN,
                font_name=Typography.FONT_NAME,
                font_size='18sp',
                bold=True,
                halign='left',
                size_hint_x=1
            )
            time_label.bind(size=time_label.setter('text_size'))
            top_row.add_widget(time_label)

            # Three-dot menu button (right side)
            menu_btn = MDIconButton(
                icon="dots-vertical",
                icon_size="20sp",
                theme_text_color="Custom",
                text_color=Colors.LIGHT_GREEN,
                size_hint=(None, 1),
                width='30dp'
            )
            top_row.add_widget(menu_btn)

            event_container.add_widget(top_row)

            # Event description (title) - make it stand out
            event_line = Label(
                text=desc,
                color=Colors.WHITE,
                font_name=Typography.FONT_NAME,
                font_size='16sp',
                bold=True,
                halign='left',
                valign='middle',
                size_hint_y=None,
                height='30dp',
                text_size=(event_container.width - 30, None)
            )
            event_line.bind(size=event_line.setter('text_size'))
            event_container.add_widget(event_line)

            # Animal info (subtitle)
            animal_info = Label(
                text=f"🐾 {animal_name} • {animal_type}",
                color=Colors.LIGHT_GRAY,
                font_name=Typography.FONT_NAME,
                font_size='14sp',
                halign='left',
                size_hint_y=None,
                height='22dp'
            )
            animal_info.bind(size=animal_info.setter('text_size'))
            event_container.add_widget(animal_info)

            # Create a closure to properly capture the appointment ID
            def create_menu_popup(appt_id):
                def open_menu_popup(*args):
                    # Create custom popup with theme styling
                    popup_content = MDBoxLayout(
                        orientation='vertical',
                        spacing=8,
                        padding=[10, 10, 10, 10],
                        size_hint_y=None,
                        height='120dp',
                        md_bg_color=Colors.DARK_GRAY
                    )

                    # Edit button
                    edit_btn = MDRaisedButton(
                        text='Edit',
                        size_hint=(1, None),
                        height='50dp',
                        md_bg_color=Colors.DARK_GREEN,
                        text_color=Colors.WHITE,
                        font_name=Typography.FONT_NAME,
                        font_size=Typography.BODY_SMALL,
                        elevation=2
                    )
                    edit_btn.bind(on_release=lambda x: self._on_menu_edit(appt_id))

                    # Delete button
                    delete_btn = MDRaisedButton(
                        text='Delete',
                        size_hint=(1, None),
                        height='50dp',
                        md_bg_color=Colors.RED,
                        text_color=Colors.WHITE,
                        font_name=Typography.FONT_NAME,
                        font_size=Typography.BODY_SMALL,
                        elevation=2
                    )
                    delete_btn.bind(on_release=lambda x: self._on_menu_delete(appt_id))

                    popup_content.add_widget(edit_btn)
                    popup_content.add_widget(delete_btn)

                    # Create dialog
                    menu_dialog = MDDialog(
                        type="custom",
                        content_cls=popup_content,
                        size_hint=(0.5, None),
                        height='160dp',
                        md_bg_color=Colors.DARK_GRAY
                    )
                    menu_dialog.open()
                    # Store reference so we can dismiss it
                    self._menu_dialog = menu_dialog

                return open_menu_popup

            open_menu_callback = create_menu_popup(_id)
            menu_btn.bind(on_release=open_menu_callback)

            list_box.add_widget(event_container)

        scroll.add_widget(list_box)

        # Create custom title with light green color
        title_container = MDBoxLayout(
            orientation='vertical',
            padding=[15, 10, 15, 10],
            size_hint_y=None,
            height=dp(50),
            md_bg_color=Colors.DARK_GRAY
        )

        title_label = Label(
            text=f"Appointments on {date_str}",
            color=Colors.LIGHT_GREEN,
            font_name=Typography.FONT_NAME,
            font_size='16sp',
            bold=True,
            halign='center',
            size_hint_y=None,
            height=dp(40)
        )
        title_label.bind(size=title_label.setter('text_size'))
        title_container.add_widget(title_label)

        # Combine title and content
        dialog_content = MDBoxLayout(
            orientation='vertical',
            spacing=0,
            md_bg_color=Colors.DARK_GRAY,
            size_hint_y=None,
            height=dp(500)
        )
        dialog_content.add_widget(title_container)
        dialog_content.add_widget(scroll)

        self._dialog = MDDialog(
            type="custom",
            content_cls=dialog_content,
            md_bg_color=Colors.DARK_GRAY,
            size_hint=(0.6, None),
            height=dp(550),
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )
        self._dialog.open()

    def _on_menu_edit(self, appointment_id: int):
        """Handle edit from menu"""
        # Close the menu dialog first
        if hasattr(self, '_menu_dialog') and self._menu_dialog:
            self._menu_dialog.dismiss()
        # Close the appointments dialog
        if hasattr(self, '_dialog') and self._dialog:
            self._dialog.dismiss()
        # Then call the edit callback
        if callable(self.on_edit_appointment_fn):
            self.on_edit_appointment_fn(appointment_id)

    def _on_menu_delete(self, appointment_id: int):
        """Handle delete from menu"""
        # Close the menu dialog first
        if hasattr(self, '_menu_dialog') and self._menu_dialog:
            self._menu_dialog.dismiss()
        # Close the appointments dialog
        if hasattr(self, '_dialog') and self._dialog:
            self._dialog.dismiss()
        # Then call the delete callback
        if callable(self.on_delete_appointment_fn):
            self.on_delete_appointment_fn(appointment_id)