from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.button import MDFlatButton, MDRaisedButton, MDIconButton
from kivy.metrics import dp
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.animation import Animation
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.clock import Clock
from api_client import create_api_client
from theme import Colors, Typography, Spacing
from live_animal_widget import LiveEnclosureWidget

class ViewEnclosuresScreen(MDScreen):
    def __init__(self, app=None, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.api_client = None
        self.enclosures_data = []
        self.md_bg_color = Colors.DARKEST_GRAY
        self.ui_built = False
        self.live_mode = False  # Toggle for live animated view
        self.live_widgets = []  # Store live widgets for cleanup

    def on_enter(self):
        """Called when screen is entered - initialize API client and load data"""
        if self.app and hasattr(self.app, 'auth_token') and self.app.auth_token:
            self.api_client = create_api_client(self.app)
            self.load_enclosures_data()
        else:
            # Fallback to hardcoded data if no API connection
            self.enclosures_data = self.get_fallback_data()
        
        # Only build UI once, then just refresh data
        if not self.ui_built:
            self.build_ui()
            self.ui_built = True
        else:
            self.refresh_enclosures()
    
    def categorize_animals_by_diet(self, animals):
        """Categorize animals into sections based on their diet type"""
        sections = {
            'Section A - Carnivores': [],
            'Section B - Herbivores': [],
            'Section C - Omnivores': []
        }
        
        # Diet classification keywords
        carnivore_keywords = ['lion', 'tiger', 'leopard', 'cheetah', 'wolf', 'bear', 'eagle', 'hawk', 'snake', 'crocodile', 'seal', 'shark']
        herbivore_keywords = ['elephant', 'giraffe', 'zebra', 'deer', 'rabbit', 'horse', 'rhino', 'hippo', 'koala', 'panda']
        omnivore_keywords = ['pig', 'raccoon', 'monkey', 'chimpanzee', 'human', 'crow', 'rat', 'chicken']
        
        for animal in animals:
            name_lower = animal['name'].lower()
            
            # Check for carnivore
            if any(keyword in name_lower for keyword in carnivore_keywords):
                sections['Section A - Carnivores'].append(animal)
            # Check for herbivore
            elif any(keyword in name_lower for keyword in herbivore_keywords):
                sections['Section B - Herbivores'].append(animal)
            # Check for omnivore or default
            elif any(keyword in name_lower for keyword in omnivore_keywords):
                sections['Section C - Omnivores'].append(animal)
            else:
                # Default to omnivore if unknown
                sections['Section C - Omnivores'].append(animal)
        
        # Remove empty sections
        sections = {k: v for k, v in sections.items() if v}
        
        return sections
    
    def load_enclosures_data(self):
        """Load enclosures data from API"""
        if not self.api_client:
            self.enclosures_data = self.get_fallback_data()
            return
        
        try:
            # Use the new endpoint that gets enclosures with animals
            enclosures = self.api_client.get_enclosures_with_animals(limit=50)
            
            # Check for None (error) vs empty list (no enclosures)
            if enclosures is not None:
                # Transform API data to match UI expectations
                self.enclosures_data = []
                for enc in enclosures:
                    animals = []
                    for animal in enc.get('animals', []):
                        # Determine condition based on behavioral notes or weight
                        condition = "Healthy"
                        if animal.get('behavioral_notes'):
                            if 'rest' in animal['behavioral_notes'].lower():
                                condition = "Resting"
                            elif 'feed' in animal['behavioral_notes'].lower():
                                condition = "Feeding"
                        
                        animals.append({
                            'name': f"{animal['name']} ({animal.get('species_name', 'Unknown')})",
                            'condition': condition
                        })
                    
                    self.enclosures_data.append({
                        'id': f"E{enc['enclosure_id']:02d}",
                        'habitat': enc.get('enclosure_type', 'Mixed').title(),
                        'name': enc.get('name', f"Enclosure {enc['enclosure_id']}"),
                        'location': enc.get('location', 'Unknown'),
                        'animals': animals if animals else [{'name': 'No animals', 'condition': 'Empty'}]
                    })
                
                print(f"Loaded {len(self.enclosures_data)} enclosures from API")
            else:
                print("No enclosures returned from API, using fallback")
                self.enclosures_data = self.get_fallback_data()
        except Exception as e:
            print(f"Error loading enclosures: {e}")
            self.enclosures_data = self.get_fallback_data()
    
    def get_fallback_data(self):
        """Return hardcoded fallback data"""
        return [
            {
                "id": "E01",
                "name": "Savannah Exhibit",
                "habitat": "Savannah",
                "location": "North Wing",
                "animals": [
                    {"name": "Lion (Panthera leo)", "condition": "Healthy"},
                    {"name": "Cheetah (Acinonyx jubatus)", "condition": "Resting"},
                    {"name": "Zebra (Equus quagga)", "condition": "Grazing"},
                ],
            },
            {
                "id": "E02",
                "name": "Arctic Zone",
                "habitat": "Arctic",
                "location": "East Wing",
                "animals": [
                    {"name": "Seal (Phoca vitulina)", "condition": "Swimming"},
                    {"name": "Penguin (Spheniscus)", "condition": "Feeding"},
                ],
            },
            {
                "id": "E03",
                "name": "Grassland Plains",
                "habitat": "Grassland",
                "location": "South Wing",
                "animals": [
                    {"name": "Elephant (Loxodonta)", "condition": "Resting"},
                    {"name": "Giraffe (Giraffa)", "condition": "Healthy"},
                    {"name": "Monkey (Macaca)", "condition": "Active"},
                ],
            },
            {
                "id": "E04",
                "name": "Forest Habitat",
                "habitat": "Forest",
                "location": "West Wing",
                "animals": [
                    {"name": "Tiger (Panthera tigris)", "condition": "Patrolling"},
                    {"name": "Deer (Cervus)", "condition": "Grazing"},
                    {"name": "Raccoon (Procyon lotor)", "condition": "Foraging"},
                ],
            },
        ]

    def build_ui(self):
        self.clear_widgets()

        layout = MDBoxLayout(
            orientation="vertical",
            padding=[Spacing.SPACING_LARGE, Spacing.SPACING_MEDIUM],
            spacing=Spacing.SPACING_MEDIUM
        )

        # Header with back button and title
        header = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=Spacing.TOOLBAR_HEIGHT,
            spacing=Spacing.SPACING_LARGE,
            padding=[0, Spacing.SPACING_SMALL, 0, Spacing.SPACING_SMALL]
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
            on_release=lambda x: self.app.go('dashboard')
        )
        back_btn_container.add_widget(back_btn)

        # Title
        title = MDLabel(
            text="VIEW ENCLOSURES",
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

        # Enclosures count label
        count_label = MDLabel(
            text=f"Total Enclosures: {len(self.enclosures_data)}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_LARGE,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign='center',
            size_hint_y=None,
            height=dp(40)
        )

        # Horizontal scroll for enclosures
        scroll = MDScrollView(do_scroll_y=False, do_scroll_x=True, size_hint_y=1)
        container = MDBoxLayout(
            orientation="horizontal",
            spacing=Spacing.SPACING_LARGE,
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL, Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL],
            size_hint=(None, None),
            height=dp(580)
        )
        container.bind(minimum_width=container.setter("width"))

        # Create enclosure cards using extracted method
        for enc in self.enclosures_data:
            card = self._create_enclosure_card(enc)
            container.add_widget(card)

        scroll.add_widget(container)

        # Store references for refresh
        self.main_layout_ref = layout
        self.header_ref = header
        self.count_label_ref = count_label
        self.scroll_ref = scroll
        self.enclosures_container_ref = container

        # Assemble layout
        layout.add_widget(header)
        layout.add_widget(count_label)
        layout.add_widget(scroll)
        self.add_widget(layout)
    
    def toggle_live_mode(self, instance):
        """Toggle between static and live animated view"""
        self.live_mode = not self.live_mode
        
        # Update button
        self.live_toggle_btn.md_bg_color = Colors.DARK_GREEN if self.live_mode else Colors.MEDIUM_GRAY
        self.live_toggle_btn.text = 'STATIC VIEW' if self.live_mode else 'LIVE FEED'
        
        # Rebuild display
        if self.live_mode:
            self._show_live_view()
        else:
            self.refresh_enclosures()
    
    def _show_live_view(self):
        """Show animated live feed of enclosures"""
        # Clean up old widgets
        for widget in self.live_widgets:
            if hasattr(widget, 'stop_animations'):
                widget.stop_animations()
        self.live_widgets = []
        
        # Clear container
        self.enclosures_container_ref.clear_widgets()
        
        # Create live widgets
        for i, enc in enumerate(self.enclosures_data):
            live_widget = LiveEnclosureWidget(
                enclosure_data=enc,
                api_client=self.api_client
            )
            self.live_widgets.append(live_widget)
            self.enclosures_container_ref.add_widget(live_widget)
            
            # Stagger entrance animations
            live_widget.opacity = 0
            Clock.schedule_once(
                lambda dt, w=live_widget: Animation(opacity=1, duration=0.5, t='out_cubic').start(w),
                i * 0.15
            )
    
    def on_leave(self):
        """Cleanup when leaving screen"""
        # Stop all live widgets
        for widget in self.live_widgets:
            if hasattr(widget, 'stop_animations'):
                widget.stop_animations()
        self.live_widgets = []
    
    def refresh_enclosures(self):
        """Refresh the enclosures display without rebuilding entire UI"""
        if not hasattr(self, 'enclosures_container_ref'):
            # If references don't exist, rebuild UI
            self.build_ui()
            return
        
        # Clear and rebuild enclosures container
        self.enclosures_container_ref.clear_widgets()
        
        # Recreate enclosure cards
        for enc in self.enclosures_data:
            card = self._create_enclosure_card(enc)
            self.enclosures_container_ref.add_widget(card)
    
    def _create_enclosure_card(self, enc):
        """Create a single enclosure card (extracted for reuse)"""
        card = MDCard(
            orientation="vertical",
            size_hint=(None, None),
            size=(dp(380), dp(550)),
            radius=[15, 15, 15, 15],
            md_bg_color=Colors.DARK_GRAY,
            elevation=6,
            padding=[0, 0, 0, dp(10)],
        )

        # Add colored top border
        with card.canvas.before:
            Color(*Colors.LIGHT_GREEN)
            top_line = RoundedRectangle(
                pos=(card.x, card.y + card.height - dp(4)),
                size=(card.width, dp(4)),
                radius=[15, 15, 0, 0]
            )

        def update_line(instance, value):
            top_line.pos = (card.x, card.y + card.height - dp(4))
            top_line.size = (card.width, dp(4))

        card.bind(pos=update_line, size=update_line)

        # Header section
        header_section = MDBoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(120),
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_MEDIUM, Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL],
            spacing=dp(8)
        )

        # Enclosure name
        name_label = MDLabel(
            text=enc.get('name', f"Enclosure {enc['id']}"),
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            halign="left",
            size_hint_y=None,
            height=dp(38),
            padding=[dp(5), 0]
        )

        # Habitat and location
        info_label = MDLabel(
            text=f"Type: {enc['habitat']} | {enc.get('location', 'N/A')}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GRAY,
            halign="left",
            size_hint_y=None,
            height=dp(32),
            padding=[dp(5), 0]
        )

        # Animal count badge
        animal_count = len([a for a in enc["animals"] if a['name'] != 'No animals'])
        count_label = MDLabel(
            text=f"Total Animals: {animal_count}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign="left",
            size_hint_y=None,
            height=dp(32),
            padding=[dp(5), 0]
        )

        header_section.add_widget(name_label)
        header_section.add_widget(info_label)
        header_section.add_widget(count_label)

        # Categorize animals by trophic level
        sections = self.categorize_animals_by_diet(enc["animals"])

        # Expandable sections container with scroll
        info_scroll = MDScrollView(
            size_hint_y=None,
            height=0,
            opacity=0,
            do_scroll_x=False
        )
        
        info_box = MDBoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=[Spacing.SPACING_MEDIUM, dp(8), Spacing.SPACING_MEDIUM, dp(8)],
            spacing=dp(12),
        )
        info_box.bind(minimum_height=info_box.setter('height'))

        # Add divider
        divider = Widget(size_hint_y=None, height=dp(1))
        with divider.canvas:
            Color(*Colors.MEDIUM_GRAY)
            Line(points=[0, 0, 380, 0], width=1)
        info_box.add_widget(divider)

        # Color coding for sections
        section_colors = {
            'Section A - Carnivores': (0.8, 0.2, 0.2, 1),  # Red
            'Section B - Herbivores': (0.2, 0.8, 0.2, 1),  # Green
            'Section C - Omnivores': (0.2, 0.5, 0.8, 1),   # Blue
        }

        # Create section cards
        for section_name, animals in sections.items():
            # Section container
            section_container = MDBoxLayout(
                orientation="vertical",
                size_hint_y=None,
                padding=[dp(10), dp(10)],
                spacing=dp(6)
            )
            section_container.bind(minimum_height=section_container.setter('height'))

            # Section background with colored accent
            with section_container.canvas.before:
                Color(*Colors.MEDIUM_GRAY)
                section_bg = RoundedRectangle(
                    pos=section_container.pos,
                    size=section_container.size,
                    radius=[dp(8)]
                )
                Color(*section_colors.get(section_name, (0.5, 0.5, 0.5, 1)))
                section_accent = RoundedRectangle(
                    pos=section_container.pos,
                    size=(dp(4), section_container.height),
                    radius=[dp(8), 0, 0, dp(8)]
                )

            def update_section_bg(instance, value, bg=section_bg, accent=section_accent):
                bg.pos = instance.pos
                bg.size = instance.size
                accent.pos = instance.pos
                accent.size = (dp(4), instance.height)

            section_container.bind(pos=update_section_bg, size=update_section_bg)

            # Section header
            section_header = MDLabel(
                text=section_name,
                font_name=Typography.FONT_NAME,
                font_size=Typography.BODY_MEDIUM,
                theme_text_color="Custom",
                text_color=section_colors.get(section_name, (1, 1, 1, 1)),
                bold=True,
                halign="left",
                size_hint_y=None,
                height=dp(28),
                padding=[dp(8), 0]
            )
            section_container.add_widget(section_header)

            # Animals in this section
            for animal in animals:
                animal_label = MDLabel(
                    text=f"  • {animal['name']}\n    Status: {animal['condition']}",
                    font_name=Typography.FONT_NAME,
                    font_size=Typography.BODY_SMALL,
                    theme_text_color="Custom",
                    text_color=Colors.WHITE,
                    halign="left",
                    size_hint_y=None,
                    height=dp(48),
                    padding=[dp(8), 0]
                )
                section_container.add_widget(animal_label)

            info_box.add_widget(section_container)

        info_scroll.add_widget(info_box)

        def toggle_content(scroll_widget=info_scroll):
            # Calculate height based on content
            target_height = dp(320) if scroll_widget.height == 0 else 0
            target_opacity = 1 if scroll_widget.opacity == 0 else 0
            
            # Update button text
            toggle_btn.text = "HIDE SECTIONS" if scroll_widget.height == 0 else "VIEW SECTIONS"
            
            Animation(height=target_height, opacity=target_opacity, d=0.3, t='out_cubic').start(scroll_widget)

        # Toggle button
        toggle_btn_container = MDBoxLayout(
            size_hint_y=None,
            height=dp(52),
            padding=[dp(15), dp(5)]
        )
        
        toggle_btn = MDRaisedButton(
            text="VIEW SECTIONS",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint=(1, None),
            height=dp(42),
            md_bg_color=Colors.MEDIUM_GRAY,
            text_color=Colors.WHITE,
            on_release=lambda x, w=info_scroll: toggle_content(w),
        )
        toggle_btn_container.add_widget(toggle_btn)

        # Assemble card
        card.add_widget(header_section)
        card.add_widget(toggle_btn_container)
        card.add_widget(info_scroll)
        card.add_widget(Widget(size_hint_y=1))  # Spacer
        
        return card