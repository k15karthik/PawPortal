"""
Live Animal Widget with Animations
Shows real-time animal status, health, and activity with smooth animations
"""
from kivymd.uix.card import MDCard
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivy.uix.widget import Widget
from kivy.uix.image import AsyncImage
from kivy.metrics import dp
from kivy.graphics import Color, RoundedRectangle, Ellipse, Line
from kivy.animation import Animation
from kivy.clock import Clock
from theme import Colors, Typography, Spacing
from typing import Dict, Optional
import random


class LiveAnimalWidget(MDCard):
    """
    Animated widget showing live animal status
    Features: pulsing health indicator, activity animations, real-time updates
    """
    
    def __init__(self, animal_data: Dict, api_client=None, **kwargs):
        """
        Initialize live animal widget
        
        Args:
            animal_data: Dictionary with animal information
            api_client: Optional API client for live updates
        """
        super().__init__(**kwargs)
        
        self.animal_data = animal_data
        self.api_client = api_client
        self.orientation = 'vertical'
        self.size_hint = (None, None)
        self.size = (dp(280), dp(320))
        self.radius = [15, 15, 15, 15]
        self.md_bg_color = Colors.DARK_GRAY
        self.elevation = 6
        self.padding = [0, 0, 0, 0]
        
        # Animation state
        self.is_animating = False
        self.health_pulse_anim = None
        self.activity_anim = None
        
        # Build the widget
        self.build_widget()
        
        # Start live updates
        self.update_event = Clock.schedule_interval(self._update_live_data, 10.0)  # Update every 10s
    
    def build_widget(self):
        """Build the widget UI"""
        # Header with colored band
        header = MDBoxLayout(
            size_hint_y=None,
            height=dp(50),
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL],
            md_bg_color=Colors.MEDIUM_GRAY
        )
        
        # Animal name
        name_label = MDLabel(
            text=self.animal_data.get('name', 'Unknown'),
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            bold=True,
            halign='center'
        )
        header.add_widget(name_label)
        
        # Species info
        species_box = MDBoxLayout(
            size_hint_y=None,
            height=dp(30),
            padding=[Spacing.SPACING_MEDIUM, dp(5)]
        )
        
        species_label = MDLabel(
            text=f"Species: {self.animal_data.get('species_name', 'Unknown')}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign='left'
        )
        species_box.add_widget(species_label)
        
        # Image placeholder with animated border
        self.image_container = MDBoxLayout(
            size_hint_y=None,
            height=dp(120),
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL]
        )
        
        image_box = MDBoxLayout(
            size_hint=(None, None),
            size=(dp(100), dp(100)),
            pos_hint={'center_x': 0.5}
        )
        
        # Animated activity ring
        with image_box.canvas.before:
            Color(*Colors.LIGHT_GREEN, 0.5)
            self.activity_ring = Line(
                circle=(dp(50), dp(50), dp(52)),
                width=2
            )
        
        # Health status circle (pulsing)
        self.health_indicator = MDBoxLayout(
            size_hint=(None, None),
            size=(dp(15), dp(15)),
            pos_hint={'right': 1, 'top': 1}
        )
        
        health_color = self._get_health_color()
        with self.health_indicator.canvas:
            Color(*health_color)
            self.health_circle = Ellipse(
                pos=self.health_indicator.pos,
                size=self.health_indicator.size
            )
        
        self.health_indicator.bind(
            pos=lambda i, v: setattr(self.health_circle, 'pos', v),
            size=lambda i, v: setattr(self.health_circle, 'size', v)
        )
        
        # Placeholder image
        animal_placeholder = MDLabel(
            text=self.animal_data.get('name', '')[0] if self.animal_data.get('name') else '?',
            font_name=Typography.FONT_NAME,
            font_size='48sp',
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            halign='center',
            bold=True
        )
        
        image_box.add_widget(animal_placeholder)
        image_box.add_widget(self.health_indicator)
        
        self.image_container.add_widget(image_box)
        
        # Stats section
        stats_box = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(90),
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL],
            spacing=dp(6)
        )
        
        # Weight
        weight = self.animal_data.get('current_weight', 'N/A')
        weight_unit = self.animal_data.get('weight_unit', 'kg')
        weight_label = MDLabel(
            text=f"Weight: {weight} {weight_unit}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign='left',
            padding=[dp(5), 0]
        )
        
        # Enclosure
        enclosure_label = MDLabel(
            text=f"Location: {self.animal_data.get('enclosure_name', 'N/A')}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign='left',
            padding=[dp(5), 0]
        )
        
        # Activity status (animated)
        self.activity_label = MDLabel(
            text=f"Status: {self._get_activity_status()}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            halign='left',
            padding=[dp(5), 0]
        )
        
        stats_box.add_widget(weight_label)
        stats_box.add_widget(enclosure_label)
        stats_box.add_widget(self.activity_label)
        
        # Assemble widget
        self.add_widget(header)
        self.add_widget(species_box)
        self.add_widget(self.image_container)
        self.add_widget(stats_box)
        
        # Start animations
        self.start_animations()
    
    def _get_health_color(self):
        """Get color based on health status"""
        # Could integrate with actual health data
        is_active = self.animal_data.get('is_active', True)
        if not is_active:
            return Colors.RED
        
        # Check behavioral notes for health indicators
        notes = self.animal_data.get('behavioral_notes', '').lower()
        if 'sick' in notes or 'injured' in notes:
            return (1.0, 0.6, 0.0, 1.0)  # Orange
        elif 'recovering' in notes:
            return (1.0, 1.0, 0.0, 1.0)  # Yellow
        else:
            return Colors.LIGHT_GREEN  # Healthy
    
    def _get_activity_status(self):
        """Get current activity status"""
        # Could integrate with real-time sensors/cameras
        notes = self.animal_data.get('behavioral_notes', '').lower()
        
        if 'sleeping' in notes or 'resting' in notes:
            return "Resting"
        elif 'eating' in notes or 'feeding' in notes:
            return "Feeding"
        elif 'playing' in notes or 'active' in notes:
            return "Active"
        else:
            return "Normal"
    
    def start_animations(self):
        """Start all animations"""
        if self.is_animating:
            return
        
        self.is_animating = True
        
        # Pulsing health indicator
        self._animate_health_pulse()
        
        # Rotating activity ring
        self._animate_activity_ring()
    
    def _animate_health_pulse(self):
        """Animate health indicator with pulsing effect"""
        anim = (Animation(size=(dp(18), dp(18)), duration=1.0, t='in_out_sine') +
                Animation(size=(dp(15), dp(15)), duration=1.0, t='in_out_sine'))
        anim.repeat = True
        anim.start(self.health_indicator)
        self.health_pulse_anim = anim
    
    def _animate_activity_ring(self):
        """Animate activity ring rotation"""
        def update_ring(dt):
            if hasattr(self, 'activity_ring'):
                # Simulate rotation by updating circle points
                pass  # Line circles don't rotate, but we could add other effects
        
        Clock.schedule_interval(update_ring, 0.1)
    
    def _update_live_data(self, dt):
        """Update widget with live data from API"""
        if not self.api_client:
            return
        
        try:
            # Fetch fresh animal data
            animal_id = self.animal_data.get('animal_id')
            if animal_id:
                updated_data = self.api_client.get_animal(animal_id)
                if updated_data:
                    self.animal_data = updated_data
                    # Update activity label
                    self.activity_label.text = f"Status: {self._get_activity_status()}"
                    
                    # Update health indicator color if changed
                    new_color = self._get_health_color()
                    self.health_circle.rgba = new_color
        except Exception as e:
            print(f"Error updating live data: {e}")
    
    def stop_animations(self):
        """Stop all animations and updates"""
        self.is_animating = False
        
        if self.health_pulse_anim:
            self.health_pulse_anim.cancel(self.health_indicator)
        
        if self.update_event:
            self.update_event.cancel()
    
    def __del__(self):
        """Cleanup when widget is destroyed"""
        self.stop_animations()


class LiveEnclosureWidget(MDCard):
    """
    Animated widget showing live enclosure status
    Features: occupancy animations, temperature indicators, alerts
    """
    
    def __init__(self, enclosure_data: Dict, api_client=None, **kwargs):
        """
        Initialize live enclosure widget
        
        Args:
            enclosure_data: Dictionary with enclosure information
            api_client: Optional API client for live updates
        """
        super().__init__(**kwargs)
        
        self.enclosure_data = enclosure_data
        self.api_client = api_client
        self.orientation = 'vertical'
        self.size_hint = (None, None)
        self.size = (dp(320), dp(280))
        self.radius = [15, 15, 15, 15]
        self.md_bg_color = Colors.DARK_GRAY
        self.elevation = 6
        self.padding = [0, 0, 0, 0]
        
        # Build the widget
        self.build_widget()
        
        # Start live updates
        self.update_event = Clock.schedule_interval(self._update_live_data, 15.0)
    
    def build_widget(self):
        """Build the widget UI"""
        # Top color band
        with self.canvas.before:
            Color(*Colors.LIGHT_GREEN)
            self.top_band = RoundedRectangle(
                pos=(self.x, self.y + self.height - dp(5)),
                size=(self.width, dp(5)),
                radius=[15, 15, 0, 0]
            )
        
        self.bind(
            pos=lambda i, v: setattr(self.top_band, 'pos', (self.x, self.y + self.height - dp(5))),
            size=lambda i, v: setattr(self.top_band, 'size', (self.width, dp(5)))
        )
        
        # Header
        header = MDBoxLayout(
            size_hint_y=None,
            height=dp(60),
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL],
            spacing=dp(8)
        )
        
        name_label = MDLabel(
            text=self.enclosure_data.get('name', 'Unknown Enclosure'),
            font_name=Typography.FONT_NAME,
            font_size=Typography.TITLE_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN,
            bold=True,
            halign='left'
        )
        header.add_widget(name_label)
        
        # Occupancy indicator
        capacity = self.enclosure_data.get('capacity', 0)
        current_count = len(self.enclosure_data.get('animals', []))
        occupancy_pct = (current_count / capacity * 100) if capacity > 0 else 0
        
        occupancy_box = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(70),
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL],
            spacing=dp(4)
        )
        
        occupancy_label = MDLabel(
            text=f"Occupancy: {current_count}/{capacity}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_MEDIUM,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign='left',
            padding=[dp(5), 0]
        )
        
        # Animated occupancy bar
        self.occupancy_bar_container = MDBoxLayout(
            size_hint_y=None,
            height=dp(12),
            padding=[dp(5), 0]
        )
        
        with self.occupancy_bar_container.canvas:
            # Background
            Color(*Colors.MEDIUM_GRAY)
            RoundedRectangle(
                pos=self.occupancy_bar_container.pos,
                size=self.occupancy_bar_container.size,
                radius=[6, 6, 6, 6]
            )
            
            # Filled portion (animated)
            Color(*Colors.LIGHT_GREEN)
            self.occupancy_bar = RoundedRectangle(
                pos=self.occupancy_bar_container.pos,
                size=(self.occupancy_bar_container.width * (occupancy_pct / 100), self.occupancy_bar_container.height),
                radius=[6, 6, 6, 6]
            )
        
        def update_bar(instance, value):
            if hasattr(self, 'occupancy_bar'):
                self.occupancy_bar.pos = instance.pos
        
        self.occupancy_bar_container.bind(pos=update_bar)
        
        occupancy_box.add_widget(occupancy_label)
        occupancy_box.add_widget(self.occupancy_bar_container)
        
        # Temperature/conditions
        conditions_box = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(70),
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL],
            spacing=dp(4)
        )
        
        temp_min = self.enclosure_data.get('temperature_min', 'N/A')
        temp_max = self.enclosure_data.get('temperature_max', 'N/A')
        
        temp_label = MDLabel(
            text=f"Temp Range: {temp_min}°C - {temp_max}°C",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.WHITE,
            halign='left',
            padding=[dp(5), 0]
        )
        
        status = self.enclosure_data.get('status', 'unknown')
        status_label = MDLabel(
            text=f"Status: {status.title()}",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GREEN if status == 'active' else Colors.RED,
            halign='left',
            padding=[dp(5), 0]
        )
        
        conditions_box.add_widget(temp_label)
        conditions_box.add_widget(status_label)
        
        # Animals list with animation
        self.animals_box = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(80),
            padding=[Spacing.SPACING_MEDIUM, Spacing.SPACING_SMALL],
            spacing=dp(3)
        )
        
        animals_title = MDLabel(
            text="Residents:",
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GRAY,
            halign='left',
            size_hint_y=None,
            height=dp(20),
            padding=[dp(5), 0]
        )
        self.animals_box.add_widget(animals_title)
        
        # Add animal names
        for animal in self.enclosure_data.get('animals', [])[:3]:  # Show max 3
            animal_label = MDLabel(
                text=f"- {animal.get('name', 'Unknown')}",
                font_name=Typography.FONT_NAME,
                font_size=Typography.BODY_SMALL,
                theme_text_color="Custom",
                text_color=Colors.WHITE,
                halign='left',
                size_hint_y=None,
                height=dp(20),
                padding=[dp(10), 0]
            )
            self.animals_box.add_widget(animal_label)
        
        # Assemble
        self.add_widget(header)
        self.add_widget(occupancy_box)
        self.add_widget(self.image_container)
        self.add_widget(conditions_box)
        self.add_widget(self.animals_box)
        
        # Start entrance animation
        self.opacity = 0
        Animation(opacity=1, duration=0.5, t='out_cubic').start(self)
    
    def _update_live_data(self, dt):
        """Update enclosure data from API"""
        if not self.api_client:
            return
        
        try:
            enclosure_id = self.enclosure_data.get('enclosure_id')
            if enclosure_id:
                # Fetch fresh data
                updated_data = self.api_client.get_enclosure(enclosure_id)
                if updated_data:
                    self.enclosure_data = updated_data
                    # Animate occupancy bar update
                    self._animate_occupancy_update()
        except Exception as e:
            print(f"Error updating enclosure data: {e}")
    
    def _animate_occupancy_update(self):
        """Animate occupancy bar when data changes"""
        capacity = self.enclosure_data.get('capacity', 0)
        current_count = len(self.enclosure_data.get('animals', []))
        occupancy_pct = (current_count / capacity * 100) if capacity > 0 else 0
        
        new_width = self.occupancy_bar_container.width * (occupancy_pct / 100)
        
        Animation(
            size=(new_width, self.occupancy_bar.size[1]),
            duration=0.8,
            t='out_elastic'
        ).start(self.occupancy_bar)
    
    def __del__(self):
        """Cleanup"""
        if hasattr(self, 'update_event') and self.update_event:
            self.update_event.cancel()

