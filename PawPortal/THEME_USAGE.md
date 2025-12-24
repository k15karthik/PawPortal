# PawPortal Theme Usage Guide

This guide shows you how to use the centralized `theme.py` file to maintain consistent styling across your app.

## Quick Start

### 1. Import the theme components you need:

```python
from theme import Colors, Typography, Spacing, ButtonStyles, LabelStyles
```

## Usage Examples

### Colors

Instead of hardcoding color values, use the `Colors` class:

```python
# ❌ OLD WAY (hardcoded)
self.md_bg_color = (0.172, 0.188, 0.180, 1)
button.md_bg_color = (0.605, 0.883, 0.616, 1)

# ✅ NEW WAY (using theme)
self.md_bg_color = Colors.DARKEST_GRAY
button.md_bg_color = Colors.LIGHT_GREEN
```

**Available Colors:**
- `Colors.LIGHT_GREEN` - Primary accent (active buttons, highlights)
- `Colors.DARK_GREEN` - Secondary buttons
- `Colors.DARKEST_GRAY` - Main background
- `Colors.DARK_GRAY` - Sidebar, panels
- `Colors.MEDIUM_GRAY` - Inactive elements
- `Colors.LIGHT_GRAY` - Light text
- `Colors.RED` - Error/danger states
- `Colors.WHITE` - Text on dark backgrounds
- `Colors.BLACK` - Text on light backgrounds

### Typography

Use consistent font names and sizes:

```python
# ❌ OLD WAY
label = Label(
    font_name='BebasNeue',
    font_size='48sp'
)

# ✅ NEW WAY
label = Label(
    font_name=Typography.FONT_NAME,
    font_size=Typography.TITLE_LARGE
)
```

**Available Font Sizes:**
- `Typography.TITLE_LARGE` (48sp) - Page titles
- `Typography.TITLE_MEDIUM` (36sp) - Section headers
- `Typography.TITLE_SMALL` (24sp) - Subsections
- `Typography.BODY_LARGE` (22sp) - Important text
- `Typography.BODY_MEDIUM` (18sp) - Standard text
- `Typography.BODY_SMALL` (16sp) - Secondary text
- `Typography.STAT_NUMBER` (56sp) - Stat card numbers
- `Typography.BUTTON_TEXT` (18sp) - Button labels
- `Typography.CAPTION` (12sp) - Small captions

### Spacing

Use consistent padding and spacing:

```python
# ❌ OLD WAY
layout = MDBoxLayout(
    padding=20,
    spacing=15
)

# ✅ NEW WAY
layout = MDBoxLayout(
    padding=Spacing.PADDING_MEDIUM,
    spacing=Spacing.SPACING_LARGE
)
```

**Available Spacing:**
- `Spacing.PADDING_SMALL` (10dp)
- `Spacing.PADDING_MEDIUM` (20dp)
- `Spacing.PADDING_LARGE` (40dp)
- `Spacing.SPACING_SMALL` (5dp)
- `Spacing.SPACING_MEDIUM` (10dp)
- `Spacing.SPACING_LARGE` (15dp)
- `Spacing.SPACING_XLARGE` (30dp)
- `Spacing.BUTTON_HEIGHT` (50dp)
- `Spacing.RADIUS_LARGE` ([15, 15, 15, 15])

### Button Styles

Create buttons with pre-configured styles:

```python
# ❌ OLD WAY
btn = MDRaisedButton(
    text="Click Me",
    font_name='BebasNeue',
    font_size='18sp',
    size_hint=(1, None),
    height='50dp',
    md_bg_color=(0.605, 0.883, 0.616, 1),
    text_color=(0.172, 0.188, 0.180, 1),
    elevation=2
)

# ✅ NEW WAY - Option 1: Use ButtonStyles dictionary
btn = MDRaisedButton(
    text="Click Me",
    **ButtonStyles.primary_button()
)

# ✅ NEW WAY - Option 2: Manual with theme constants
btn = MDRaisedButton(
    text="Click Me",
    font_name=Typography.FONT_NAME,
    font_size=Typography.BUTTON_TEXT,
    size_hint=(1, None),
    height=Spacing.BUTTON_HEIGHT,
    md_bg_color=Colors.LIGHT_GREEN,
    text_color=Colors.DARKEST_GRAY,
    elevation=2
)
```

**Available Button Styles:**
- `ButtonStyles.primary_button()` - Light green, main actions
- `ButtonStyles.secondary_button()` - Dark green, regular actions
- `ButtonStyles.danger_button()` - Red, destructive actions
- `ButtonStyles.flat_button()` - Flat style, back buttons

### Label Styles

```python
# ✅ Using LabelStyles
title = Label(
    text="PawPortal",
    **LabelStyles.title_large()
)

subtitle = Label(
    text="Pet Management Dashboard",
    **LabelStyles.subtitle()
)
```

**Available Label Styles:**
- `LabelStyles.title_large()` - Large page titles
- `LabelStyles.title_medium()` - Section titles
- `LabelStyles.subtitle()` - Subtitle/descriptions
- `LabelStyles.body_text()` - Standard body text

## Complete Example: Creating a New Screen

```python
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton
from kivy.uix.label import Label
from theme import Colors, Typography, Spacing, ButtonStyles, LabelStyles

class MyNewScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Use theme background color
        self.md_bg_color = Colors.DARKEST_GRAY

        # Main layout with theme spacing
        main_layout = MDBoxLayout(
            orientation='vertical',
            padding=Spacing.PADDING_LARGE,
            spacing=Spacing.SPACING_LARGE
        )

        # Title using theme
        title = Label(
            text='My New Screen',
            **LabelStyles.title_large()
        )

        # Subtitle
        subtitle = Label(
            text='Screen description here',
            **LabelStyles.subtitle()
        )

        # Primary action button
        action_btn = MDRaisedButton(
            text="Do Something",
            **ButtonStyles.primary_button(),
            on_release=self.do_something
        )

        # Back button
        back_btn = MDRaisedButton(
            text="< Back",
            **ButtonStyles.flat_button(),
            on_release=self.go_back
        )

        main_layout.add_widget(title)
        main_layout.add_widget(subtitle)
        main_layout.add_widget(action_btn)
        main_layout.add_widget(back_btn)

        self.add_widget(main_layout)
```

## Benefits

1. **Consistency** - All screens use the same colors and styles
2. **Easy Updates** - Change one value in theme.py, updates everywhere
3. **Readability** - `Colors.LIGHT_GREEN` is clearer than `(0.605, 0.883, 0.616, 1)`
4. **Maintainability** - New developers can quickly understand the design system
5. **Fewer Bugs** - No typos in color values

## Migration Checklist

When updating existing screens to use the theme:

- [ ] Import theme components at top of file
- [ ] Replace hardcoded colors with `Colors.*`
- [ ] Replace hardcoded font names with `Typography.FONT_NAME`
- [ ] Replace hardcoded font sizes with `Typography.*`
- [ ] Replace hardcoded padding/spacing with `Spacing.*`
- [ ] Consider using `ButtonStyles.*` or `LabelStyles.*` for quick styling
- [ ] Test the screen to ensure it looks the same

## Need to Add a New Color?

If you need a color that doesn't exist in the theme:

1. Add it to the `Colors` class in `theme.py`
2. Give it a descriptive name (e.g., `SUCCESS_GREEN`, `WARNING_YELLOW`)
3. Update this documentation
4. Use it throughout your app consistently
