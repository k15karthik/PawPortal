"""
Image Upload Widget for PawPortal
Allows users to upload profile pictures and animal photos
"""
from typing import Optional
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.label import MDLabel
from kivy.uix.image import AsyncImage
from kivy.metrics import dp
from kivy.graphics import Color, RoundedRectangle, Ellipse
from theme import Colors, Typography, Spacing
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.popup import Popup
import base64
import os


class ImageUploadWidget(MDBoxLayout):
    """Widget for uploading and displaying images"""
    
    def __init__(self, app=None, is_circular=False, placeholder_text="No Image", **kwargs):
        """
        Initialize image upload widget
        
        Args:
            app: Main app instance
            is_circular: If True, display image in circle (for profiles)
            placeholder_text: Text to show when no image
        """
        super().__init__(**kwargs)
        self.app = app
        self.is_circular = is_circular
        self.placeholder_text = placeholder_text
        self.image_path = None
        self.image_data = None  # Base64 encoded image data
        
        self.orientation = 'vertical'
        self.size_hint = (None, None)
        self.size = (dp(200), dp(250))
        self.spacing = Spacing.SPACING_SMALL
        self.padding = [Spacing.SPACING_SMALL, Spacing.SPACING_SMALL]
        
        # Image container
        self.image_container = MDBoxLayout(
            size_hint=(None, None),
            size=(dp(180), dp(180))
        )
        
        # Background/placeholder
        if is_circular:
            with self.image_container.canvas.before:
                Color(*Colors.MEDIUM_GRAY)
                self.bg_shape = Ellipse(
                    pos=self.image_container.pos,
                    size=self.image_container.size
                )
        else:
            with self.image_container.canvas.before:
                Color(*Colors.MEDIUM_GRAY)
                self.bg_shape = RoundedRectangle(
                    pos=self.image_container.pos,
                    size=self.image_container.size,
                    radius=[dp(15)]
                )
        
        def update_bg(instance, value):
            self.bg_shape.pos = instance.pos
            self.bg_shape.size = instance.size
        
        self.image_container.bind(pos=update_bg, size=update_bg)
        
        # Placeholder label
        self.placeholder_label = MDLabel(
            text=placeholder_text,
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GRAY,
            halign='center'
        )
        self.image_container.add_widget(self.placeholder_label)
        
        # Image widget (initially hidden)
        self.image_widget = AsyncImage(
            size_hint=(None, None),
            size=(dp(180), dp(180)),
            allow_stretch=True,
            keep_ratio=True
        )
        
        # Upload button
        upload_btn = MDRaisedButton(
            text='UPLOAD IMAGE',
            font_name=Typography.FONT_NAME,
            font_size=Typography.BODY_SMALL,
            size_hint=(None, None),
            size=(dp(180), dp(42)),
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            on_release=self.show_file_chooser
        )
        
        self.add_widget(self.image_container)
        self.add_widget(upload_btn)
    
    def show_file_chooser(self, instance):
        """Show file chooser dialog for image selection"""
        content = MDBoxLayout(
            orientation='vertical',
            spacing=Spacing.SPACING_SMALL,
            padding=[Spacing.SPACING_SMALL, Spacing.SPACING_SMALL]
        )
        
        # File chooser
        file_chooser = FileChooserIconView(
            filters=['*.png', '*.jpg', '*.jpeg', '*.gif', '*.bmp'],
            path=os.path.expanduser('~')
        )
        content.add_widget(file_chooser)
        
        # Buttons
        button_box = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(50),
            spacing=Spacing.SPACING_SMALL
        )
        
        def select_file(instance):
            if file_chooser.selection:
                selected_file = file_chooser.selection[0]
                self.load_image(selected_file)
                popup.dismiss()
        
        cancel_btn = MDFlatButton(
            text='CANCEL',
            font_name=Typography.FONT_NAME,
            theme_text_color="Custom",
            text_color=Colors.LIGHT_GRAY
        )
        
        select_btn = MDRaisedButton(
            text='SELECT',
            font_name=Typography.FONT_NAME,
            md_bg_color=Colors.LIGHT_GREEN,
            text_color=Colors.DARKEST_GRAY,
            on_release=select_file
        )
        
        button_box.add_widget(cancel_btn)
        button_box.add_widget(Widget(size_hint_x=1))
        button_box.add_widget(select_btn)
        
        content.add_widget(button_box)
        
        popup = Popup(
            title='Select Image',
            content=content,
            size_hint=(0.9, 0.9)
        )
        
        cancel_btn.bind(on_release=popup.dismiss)
        popup.open()
    
    def load_image(self, image_path: str):
        """Load and display selected image"""
        if not os.path.exists(image_path):
            print(f"Image file not found: {image_path}")
            return
        
        try:
            # Store path
            self.image_path = image_path
            
            # Load image data for API upload
            with open(image_path, 'rb') as f:
                self.image_data = base64.b64encode(f.read()).decode('utf-8')
            
            # Update display
            self.image_container.clear_widgets()
            self.image_widget.source = image_path
            self.image_container.add_widget(self.image_widget)
            
            print(f"Image loaded: {image_path}")
        except Exception as e:
            print(f"Error loading image: {e}")
    
    def get_image_data(self) -> Optional[str]:
        """Get base64 encoded image data for API upload"""
        return self.image_data
    
    def set_image_url(self, url: str):
        """Set image from URL (for loading existing images)"""
        if url:
            self.image_container.clear_widgets()
            self.image_widget.source = url
            self.image_container.add_widget(self.image_widget)
    
    def clear_image(self):
        """Clear the current image"""
        self.image_path = None
        self.image_data = None
        self.image_container.clear_widgets()
        self.image_container.add_widget(self.placeholder_label)


from kivy.uix.widget import Widget
from typing import Optional

