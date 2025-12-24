import os
from kivy.core.text import LabelBase
from kivy.core.text import Label as CoreLabel

# Absolute path to the font file
font_path = os.path.join(os.path.dirname(__file__), "assets", "BebasNeue-Regular.ttf")

if not os.path.exists(font_path):
    raise FileNotFoundError(f"❌ Font not found at: {font_path}")

LabelBase.register(name="BebasNeue", fn_regular=font_path)
FONT_NAME = "BebasNeue"

print(f"✅ Registered font: {font_path}")
print("🧩 Loaded fonts:", LabelBase._fonts.keys())

# test_label = CoreLabel(text="FontTest", font_name="BebasNeue", font_size=42)
# test_label.refresh()
# print(f"🧩 CoreLabel font resolved to: {test_label.options.get('font_name')}")
# print(f"🧩 CoreLabel font path: {test_label._font_fn}")