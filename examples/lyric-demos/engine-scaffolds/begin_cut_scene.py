from manim import *

class BeginCutLyricScene(Scene):
    def construct(self):
        self.camera.background_color = "#0A0A0D"
        ring = Circle(radius=2.2, color="#F5C842", stroke_width=4)
        txt = Text("பிகின் கட்", font="Noto Sans Tamil", color="#F5C842", font_size=40)
        self.play(Create(ring), Write(txt), run_time=2.5)
        self.wait(1.5)
