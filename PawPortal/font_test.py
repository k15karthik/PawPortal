import os
os.environ["KIVY_TEXT"] = "pil"  # make sure PIL provider is used

from kivy.app import App
from kivy.uix.label import Label
from kivy.core.window import Window

class FontTestApp(App):
    def build(self):
        lbl = Label(
            text="BebasNeue Test",
            font_name="assets/BebasNeue-Regular.ttf",
            font_size="80sp",
            color=(0, 0, 0, 1)
        )
        Window.clearcolor = (1, 1, 1, 1)
        return lbl

if __name__ == "__main__":
    FontTestApp().run()
