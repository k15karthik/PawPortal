from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.button import MDFlatButton, MDRaisedButton
from kivymd.uix.textfield import MDTextField
from kivy.metrics import dp
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.graphics import Color, RoundedRectangle
from kivy.animation import Animation
from kivy.clock import Clock
from api_client import create_api_client
from theme import Colors, Typography, Spacing
from live_animal_widget import LiveAnimalWidget


class AnimalRecordsScreen(MDScreen):
    """Screen for viewing and searching animal records"""
    
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.api_client = None
        self.animals_data = []
        self.md_bg_color = Colors.DARKEST_GRAY
        self.live_mode = False  # Toggle for live view
        self.live_widgets = []  # Store live widgets
        self.build_ui()
    
    def on_enter(self):
        """Called when screen is entered"""
        if self.app and hasattr(self.app, 'auth_token') and self.app.auth_token:
            self.api_client = create_api_client(self.app)
            self.load_animals()
        else:
            self.animals_data = self.get_fallback_data()
        self.build_ui()
    
    def load_animals(self):
        """Load animals from API"""
        if not self.api_client:
            self.animals_data = self.get_fallback_data()
            return
        
        try:
            animals = self.api_client.get_animals(limit=100)
            # Check for None (error) vs empty list (no animals)
            if animals is not None:
                self.animals_data = animals
                print(f"Loaded {len(self.animals_data)} animals from API")
            else:
                self.animals_data = self.get_fallback_data()
        except Exception as e:
            print(f"Error loading animals: {e}")
            self.animals_data = self.get_fallback_data()
    
    def search_animals(self, search_term):
        """Search animals by name or species"""
        if not self.api_client:
            # Fallback: filter local data
            if not search_term:
                self.load_animals()
            else:
                self.animals_data = [
                    a for a in self.animals_data 
                    if search_term.lower() in a.get('name', '').lower() or 
                       search_term.lower() in a.get('species_name', '').lower()
                ]
        else:
            try:
                if search_term:
                    results = self.api_client.search_animals(search_term=search_term, limit=100)
                else:
                    results = self.api_client.get_animals(limit=100)
                
                # Update even if empty list (to show "No animals found")
                if results is not None:
                    self.animals_data = results
            except Exception as e:
                print(f"Error searching animals: {e}")
        
        # Rebuild the animal cards
        self.refresh_animal_list()
    
    def refresh_animal_list(self):
        """Refresh the animal list display"""
        # Clear and rebuild animals container
        self.animals_container.clear_widgets()
        
        # Clean up live widgets
        for widget in self.live_widgets:
            if hasattr(widget, 'stop_animations'):
                widget.stop_animations()
        self.live_widgets = []
        
        if not self.animals_data:
            # Show "no results" message
            no_results = MDLabel(
                text='No animals found',
                font_name=Typography.FONT_NAME,
                font_size=Typography.BODY_LARGE,
                theme_text_color="Custom",
                text_color=Colors.LIGHT_GRAY,
                halign='center',
                size_hint=(1, None),
                height=dp(60)
            )
            self.animals_container.add_widget(no_results)
        else:
            if self.live_mode:
                # Show live animated widgets
                for i, animal in enumerate(self.animals_data):
                    live_widget = LiveAnimalWidget(
                        animal_data=animal,
                        api_client=self.api_client
                    )
                    self.live_widgets.append(live_widget)
                    self.animals_container.add_widget(live_widget)
                    
                    # Entrance animation
                    live_widget.opacity = 0
                    Clock.schedule_once(
                        lambda dt, w=live_widget: Animation(opacity=1, duration=0.5).start(w),
                        i * 0.1
                    )
            else:
                # Show static cards
                for animal in self.animals_data:
                    card = self.create_animal_card(animal)
                    self.animals_container.add_widget(card)
    
    def toggle_live_mode(self, instance):
        """Toggle between static and live animated view"""
        self.live_mode = not self.live_mode
        
        # Update button
        self.live_toggle_btn.md_bg_color = Colors.DARK_GREEN if self.live_mode else Colors.MEDIUM_GRAY
        self.live_toggle_btn.text = 'STATIC VIEW' if self.live_mode else 'LIVE FEED'
        
        # Rebuild display
        self.refresh_animal_list()
    
    def on_leave(self):
        """Cleanup when leaving screen"""
        # Stop all live widgets
        for widget in self.live_widgets:
            if hasattr(widget, 'stop_animations'):
                widget.stop_animations()
        self.live_widgets = []
    
    def get_fallback_data(self):
        """Return hardcoded fallback data"""
        return [
            {
                "animal_id": 1,
                "name": "Leo",
                "species_name": "Lion",
                "enclosure_name": "Savannah",
                "gender": "male",
                "current_weight": 190.5,
                "weight_unit": "kg",
                "is_active": True
            },
            {
                "animal_id": 2,
                "name": "Zara",
                "species_name": "Zebra",
                "enclosure_name": "Grassland",
                "gender": "female",
                "current_weight": 350.0,
                "weight_unit": "kg",
                "is_active": True
            },
        ]
    
    def build_ui(self):
        """Build the UI"""
        self.clear_widgets()
        
        # Main layout
        main_layout = MDBoxLayout(orientation='vertical')
        
        # Header
        header = MDBoxLayout(
            size_hint_y=None,
            height=Spacing.TOOLBAR_HEIGHT,
            padding=[Spacing.SPACING_LARGE, Spacing.SPACING_SMALL],
            spacing=Spacing.SPACING_LARGE,
            md_bg_color=Colors.DARKEST_GRAY
        )
        
        # Back button with improved styling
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
            on_release=lambda x: self.app.go('dashboard')
        )
        back_btn_container.add_widget(back_btn)
        
        # Title
        title = MDLabel(
            text='ANIMAL RECORDS',
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_LARGE,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            halign='center',
            size_hint_x=1
        )
        
        # Live feed toggle button
        self.live_toggle_btn = MDRaisedButton(
            text='LIVE FEED',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint=(None, None),
            size=(dp(120), dp(45)),
            md_bg_color=Colors.DARK_GREEN if self.live_mode else Colors.MEDIUM_GRAY,
            text_color=Colors.WHITE,
            on_release=self.toggle_live_mode
        )
        
        header.add_widget(back_btn_container)
        header.add_widget(title)
        header.add_widget(self.live_toggle_btn)
        
        # Search bar with improved design
        search_container = MDBoxLayout(
            size_hint_y=None,
            height=dp(80),
            padding=[Spacing.SPACING_LARGE, Spacing.SPACING_MEDIUM],
            spacing=Spacing.SPACING_MEDIUM,
            md_bg_color=Colors.DARKEST_GRAY
        )
        
        # Search field
        self.search_field = MDTextField(
            hint_text='Search by name or species...',
            size_hint_x=0.75,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            mode="rectangle",
            line_color_normal=Colors.MEDIUM_GRAY,
            line_color_focus=Colors.LIGHT_GREEN
        )
        
        # Search button with icon
        search_btn = MDRaisedButton(
            text='SEARCH',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            size_hint=(None, None),
            size=(dp(140), dp(48)),
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            on_release=lambda x: self.search_animals(self.search_field.text.strip())
        )
        
        # Clear button
        clear_btn = MDFlatButton(
            text='CLEAR',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint=(None, None),
            size=(dp(70), dp(48)),
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GRAY,
            on_release=lambda x: (setattr(self.search_field, 'text', ''), self.search_animals(''))
        )
        
        search_container.add_widget(self.search_field)
        search_container.add_widget(search_btn)
        search_container.add_widget(clear_btn)
        
        # Scrollable animals list
        scroll = MDScrollView(do_scroll_x=False)
        
        self.animals_container = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            padding=[Spacing.SPACING_LARGE, Spacing.SPACING_MEDIUM],
            spacing=Spacing.SPACING_MEDIUM
        )
        self.animals_container.bind(minimum_height=self.animals_container.setter('height'))
        
        # Add animal cards
        for animal in self.animals_data:
            card = self.create_animal_card(animal)
            self.animals_container.add_widget(card)
        
        scroll.add_widget(self.animals_container)
        
        # Assemble
        main_layout.add_widget(header)
        main_layout.add_widget(search_container)
        main_layout.add_widget(scroll)
        
        self.add_widget(main_layout)
    
    def create_animal_card(self, animal: dict) -> MDCard:
        """Create a card for an animal"""
        card = MDCard(
            orientation='vertical',
            size_hint_y=None,
            height=dp(180),
            padding=[dp(22), dp(18)],
            spacing=dp(14),
            md_bg_color=Colors.DARK_GRAY,
            radius=[15, 15, 15, 15],
            elevation=5
        )
        
        # Add colored left border accent
        with card.canvas.before:
            Color(*Colors.LIGHT_GREEN)
            card.left_accent = RoundedRectangle(
                pos=card.pos,
                size=(dp(5), card.height),
                radius=[15, 0, 0, 15]
            )
        
        def update_accent(instance, value):
            card.left_accent.pos = card.pos
            card.left_accent.size = (dp(5), card.height)
        
        card.bind(pos=update_accent, size=update_accent)
        
        # Animal name and species
        name_container = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(42),
            spacing=dp(12)
        )
        
        name_label = MDLabel(
            text=animal.get('name', 'Unknown'),
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            halign='left',
            size_hint=(0.6, 1),
            padding=[dp(5), 0]
        )
        
        species_label = MDLabel(
            text=animal.get('species_name', 'Unknown Species'),
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GRAY,
            halign='right',
            size_hint=(0.4, 1),
            padding=[dp(5), 0]
        )
        
        name_container.add_widget(name_label)
        name_container.add_widget(species_label)
        
        # Details row
        details = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(32),
            spacing=dp(12)
        )
        
        enclosure_label = MDLabel(
            text=f"Enclosure: {animal.get('enclosure_name', 'None')}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign='left',
            size_hint_x=0.45,
            padding=[dp(5), 0]
        )
        
        gender_label = MDLabel(
            text=f"Gender: {animal.get('gender', 'unknown').title()}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign='left',
            size_hint_x=0.3,
            padding=[dp(5), 0]
        )
        
        weight = animal.get('current_weight')
        weight_unit = animal.get('weight_unit', 'kg')
        weight_text = f"{weight} {weight_unit}" if weight else "N/A"
        weight_label = MDLabel(
            text=f"Weight: {weight_text}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign='right',
            size_hint_x=0.25,
            padding=[dp(5), 0]
        )
        
        details.add_widget(enclosure_label)
        details.add_widget(gender_label)
        details.add_widget(weight_label)
        
        # Status indicator
        status_text = "Status: Active" if animal.get('is_active') else "Status: Inactive"
        status_label = MDLabel(
            text=status_text,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN if animal.get('is_active') else Colors.RED,
            halign='left',
            size_hint_y=None,
            height=dp(32),
            padding=[dp(5), 0]
        )
        
        # Action button
        view_btn = MDRaisedButton(
            text='VIEW DETAILS',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint=(None, None),
            size=(dp(160), dp(42)),
            md_bg_color=Colors.MEDIUM_GRAY,
            text_color=Colors.WHITE,
            on_release=lambda x, a=animal: self.view_animal_details(a)
        )
        
        # Add to card
        card.add_widget(name_container)
        card.add_widget(details)
        card.add_widget(status_label)
        card.add_widget(view_btn)
        
        return card
    
    def view_animal_details(self, animal: dict):
        """View detailed information about an animal"""
        # TODO: Create a detailed view screen or dialog
        print(f"Viewing details for animal: {animal.get('name')} (ID: {animal.get('animal_id')})")
        # For now, just print; could expand to show a dialog or navigate to detail screen

