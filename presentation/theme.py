"""Shared visual theme for plots, Manim scenes and the deck."""
# Surfaces / inks
BG_DARK = "#0E1628"     # Manim + title slides
PANEL_DARK = "#17223A"
INK_DARK = "#E6EDF7"
MUTED_DARK = "#8A9BB8"
BG_LIGHT = "#FFFFFF"
INK_LIGHT = "#141B2D"
MUTED_LIGHT = "#5B6578"
GRID_LIGHT = "#E3E7EE"

# One colour per measurement method (fixed order; validated for CVD, light + dark)
LIGHT = dict(rc="#2563EB", osc="#D97706", kelvin="#0D9488", tia="#9333EA", bias="#E11D48")
DARK = dict(rc="#3B82F6", osc="#DE8410", kelvin="#0FA89A", tia="#A855F7", bias="#F43F5E")
LABEL = dict(rc="RC step (ADC fit)", osc="Relaxation osc. (COMP1+TIM2)",
             kelvin="4-wire Kelvin", tia="TIA (Rf 10 MΩ)", bias="DC bias")
FONT = "Inter"
MONO = "JetBrains Mono"
