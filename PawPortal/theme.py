"""
PawPortal Theme Configuration
Centralized color palette, fonts, and styling for consistent UI across the app
"""

from kivy.metrics import dp

# ============================================================================
# COLOR PALETTE
# ============================================================================

class Colors:
    """PawPortal color palette - all colors used throughout the app"""

    # Primary Colors
    LIGHT_GREEN = (0.605, 0.883, 0.616, 1)      # #9AE19D - Primary accent, active states
    DARK_GREEN = (0.325, 0.478, 0.353, 1)       # #537A5A - Buttons, secondary elements

    # Neutral Colors
    DARKEST_GRAY = (0.172, 0.188, 0.180, 1)     # #2C302E - Main background
    DARK_GRAY = (0.278, 0.290, 0.282, 1)        # #474A48 - Sidebar, panels
    MEDIUM_GRAY = (0.565, 0.584, 0.565, 1)      # #909590 - Inactive elements
    LIGHT_GRAY = (0.7, 0.72, 0.7, 1)            # Lighter text, subtitles

    # Accent Colors
    RED = (0.705, 0.200, 0.200, 1)              # Error states, logout button
    BLUE = (0.2, 0.4, 0.8, 1)                   # Feeding events
    YELLOW = (0.8, 0.7, 0.2, 1)                 # Maintenance events
    PURPLE = (0.7, 0.4, 0.8, 1)                 # Public events
    GRAY = (0.5, 0.5, 0.5, 1)                   # Staff meetings
    WHITE = (1, 1, 1, 1)                        # Text on dark backgrounds
    BLACK = (0, 0, 0, 1)                        # Text on light backgrounds

    # Semi-transparent variants
    LIGHT_GREEN_TRANSPARENT = (0.605, 0.883, 0.616, 0.3)
    DARK_GREEN_TRANSPARENT = (0.325, 0.478, 0.353, 0.3)
    DARK_TRANSPARENT = (0.2, 0.22, 0.21, 0.5)


# ============================================================================
# TYPOGRAPHY
# ============================================================================

class Typography:
    """Font configurations for consistent text styling"""

    FONT_NAME = 'BebasNeue'

    # Font Sizes
    TITLE_LARGE = '48sp'        # Page titles (e.g., "PawPortal")
    TITLE_MEDIUM = '36sp'       # Section headers
    TITLE_SMALL = '24sp'        # Subsections

    BODY_LARGE = '22sp'         # Important body text
    BODY_MEDIUM = '18sp'        # Standard body text
    BODY_SMALL = '16sp'         # Secondary text

    STAT_NUMBER = '56sp'        # Large numbers in stat cards
    BUTTON_TEXT = '18sp'        # Button labels

    CAPTION = '12sp'            # Small labels, captions


# ============================================================================
# SPACING & SIZING
# ============================================================================

class Spacing:
    """Consistent spacing and sizing values"""

    # Padding
    PADDING_NONE = 0
    PADDING_SMALL = dp(10)
    PADDING_MEDIUM = dp(20)
    PADDING_LARGE = dp(40)

    # Spacing between elements
    SPACING_SMALL = dp(5)
    SPACING_MEDIUM = dp(10)
    SPACING_LARGE = dp(15)
    SPACING_XLARGE = dp(30)

    # Component heights
    BUTTON_HEIGHT = dp(50)
    TEXTFIELD_HEIGHT = dp(50)
    TOOLBAR_HEIGHT = dp(60)

    # Border radius
    RADIUS_SMALL = [10, 10, 10, 10]
    RADIUS_MEDIUM = [12, 12, 12, 12]
    RADIUS_LARGE = [15, 15, 15, 15]


# ============================================================================
# COMPONENT STYLES
# ============================================================================

class ButtonStyles:
    """Reusable button style configurations"""

    @staticmethod
    def primary_button():
        """Light green primary button (for main actions)"""
        return {
            'font_name': Typography.FONT_NAME,
            'font_size': Typography.BUTTON_TEXT,
            'size_hint': (1, None),
            'height': Spacing.BUTTON_HEIGHT,
            'md_bg_color': Colors.LIGHT_GREEN,
            'text_color': Colors.DARKEST_GRAY,  # Dark text on light button
            'elevation': 2
        }

    @staticmethod
    def secondary_button():
        """Dark green secondary button (for regular actions)"""
        return {
            'font_name': Typography.FONT_NAME,
            'font_size': Typography.BUTTON_TEXT,
            'size_hint': (1, None),
            'height': Spacing.BUTTON_HEIGHT,
            'md_bg_color': Colors.DARK_GREEN,
            'text_color': Colors.WHITE,
            'elevation': 2
        }

    @staticmethod
    def danger_button():
        """Red button (for destructive actions like logout)"""
        return {
            'font_name': Typography.FONT_NAME,
            'font_size': Typography.BUTTON_TEXT,
            'size_hint': (1, None),
            'height': Spacing.BUTTON_HEIGHT,
            'md_bg_color': Colors.RED,
            'text_color': Colors.WHITE,
            'elevation': 2
        }

    @staticmethod
    def flat_button():
        """Flat button (for back buttons, secondary actions)"""
        return {
            'font_name': Typography.FONT_NAME,
            'font_size': Typography.BODY_SMALL,
            'theme_text_color': 'Custom',
            'text_color': Colors.LIGHT_GREEN,
            'size_hint': (None, None),
            'size': (dp(100), dp(40))
        }


class TextFieldStyles:
    """Reusable text field style configurations"""

    @staticmethod
    def standard_textfield():
        """Standard text input field"""
        return {
            'font_name': Typography.FONT_NAME,
            'font_size': Typography.BODY_MEDIUM,
            'size_hint_y': None,
            'height': Spacing.TEXTFIELD_HEIGHT,
            'text_color_normal': Colors.LIGHT_GRAY,
            'text_color_focus': Colors.WHITE,
            'line_color_normal': Colors.MEDIUM_GRAY,
            'line_color_focus': Colors.LIGHT_GREEN
        }


class LabelStyles:
    """Reusable label style configurations"""

    @staticmethod
    def title_large():
        """Large page title"""
        return {
            'font_name': Typography.FONT_NAME,
            'font_size': Typography.TITLE_LARGE,
            'color': Colors.LIGHT_GREEN,
            'halign': 'center',
            'valign': 'middle'
        }

    @staticmethod
    def title_medium():
        """Medium section title"""
        return {
            'font_name': Typography.FONT_NAME,
            'font_size': Typography.TITLE_MEDIUM,
            'color': Colors.LIGHT_GREEN,
            'halign': 'center',
            'valign': 'middle'
        }

    @staticmethod
    def subtitle():
        """Subtitle/description text"""
        return {
            'font_name': Typography.FONT_NAME,
            'font_size': Typography.BODY_MEDIUM,
            'color': Colors.LIGHT_GRAY,
            'halign': 'center',
            'valign': 'middle'
        }

    @staticmethod
    def body_text():
        """Standard body text"""
        return {
            'font_name': Typography.FONT_NAME,
            'font_size': Typography.BODY_MEDIUM,
            'color': Colors.WHITE,
            'halign': 'left',
            'valign': 'middle'
        }


class LayoutStyles:
    """Layout configurations for common patterns"""

    @staticmethod
    def sidebar():
        """Left sidebar navigation layout"""
        return {
            'orientation': 'vertical',
            'size_hint': (0.3, 1),
            'padding': Spacing.PADDING_MEDIUM,
            'spacing': Spacing.SPACING_LARGE,
            'md_bg_color': Colors.DARK_GRAY
        }

    @staticmethod
    def main_content():
        """Main content area layout"""
        return {
            'orientation': 'vertical',
            'size_hint': (0.7, 1),
            'padding': Spacing.PADDING_LARGE
        }

    @staticmethod
    def card():
        """Card/panel layout"""
        return {
            'orientation': 'vertical',
            'padding': Spacing.PADDING_MEDIUM,
            'spacing': Spacing.SPACING_MEDIUM
        }


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def apply_button_style(button, style='primary'):
    """
    Apply a button style to a button widget

    Args:
        button: The button widget to style
        style: 'primary', 'secondary', 'danger', or 'flat'
    """
    style_map = {
        'primary': ButtonStyles.primary_button(),
        'secondary': ButtonStyles.secondary_button(),
        'danger': ButtonStyles.danger_button(),
        'flat': ButtonStyles.flat_button()
    }

    style_dict = style_map.get(style, ButtonStyles.secondary_button())

    for key, value in style_dict.items():
        if hasattr(button, key):
            setattr(button, key, value)


def apply_label_style(label, style='body'):
    """
    Apply a label style to a label widget

    Args:
        label: The label widget to style
        style: 'title_large', 'title_medium', 'subtitle', or 'body'
    """
    style_map = {
        'title_large': LabelStyles.title_large(),
        'title_medium': LabelStyles.title_medium(),
        'subtitle': LabelStyles.subtitle(),
        'body': LabelStyles.body_text()
    }

    style_dict = style_map.get(style, LabelStyles.body_text())

    for key, value in style_dict.items():
        if hasattr(label, key):
            setattr(label, key, value)


def create_stat_card_style():
    """Returns styling parameters for stat cards"""
    return {
        'padding': Spacing.PADDING_MEDIUM,
        'spacing': Spacing.SPACING_MEDIUM,
        'bg_color': Colors.DARK_TRANSPARENT,
        'radius': Spacing.RADIUS_LARGE,
        'border_width': 2
    }


# ============================================================================
# THEME CONSTANTS
# ============================================================================

# Quick access to commonly used values
SCREEN_BG_COLOR = Colors.DARKEST_GRAY
SIDEBAR_BG_COLOR = Colors.DARK_GRAY
PRIMARY_COLOR = Colors.LIGHT_GREEN
SECONDARY_COLOR = Colors.DARK_GREEN
TEXT_COLOR = Colors.WHITE
SUBTITLE_COLOR = Colors.LIGHT_GRAY
