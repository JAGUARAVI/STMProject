"""Shared drawing primitives for the ESWCap presentation scenes (no LaTeX)."""
import sys, os
import numpy as np
from manim import *

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import theme as T  # noqa: E402

BG = T.BG_DARK
PANEL = T.PANEL_DARK
INK = T.INK_DARK
MUTED = T.MUTED_DARK
C_RC, C_OSC, C_KEL, C_TIA, C_BIAS = (T.DARK[k] for k in ("rc", "osc", "kelvin", "tia", "bias"))
GOOD = "#4ADE80"
WIRE = "#9FB0CC"
FONT = "Inter"
MONO = "JetBrains Mono"

config.background_color = BG


def txt(s, size=24, color=INK, weight=NORMAL, font=FONT, **kw):
    return Text(s, font=font, font_size=size, color=color, weight=weight, **kw)


def mono(s, size=22, color=INK, **kw):
    return Text(s, font=MONO, font_size=size, color=color, **kw)


def title_bar(s, sub=None):
    t = txt(s, 40, weight=BOLD).to_edge(UP, buff=0.35).to_edge(LEFT, buff=0.55)
    g = VGroup(t)
    if sub:
        st = txt(sub, 22, MUTED).next_to(t, DOWN, buff=0.12, aligned_edge=LEFT)
        g.add(st)
    return g


def box(label, w=2.4, h=0.9, color=WIRE, fill=PANEL, size=22, sub=None, sub_size=16):
    r = RoundedRectangle(corner_radius=0.12, width=w, height=h, stroke_color=color,
                         stroke_width=2.5, fill_color=fill, fill_opacity=1)
    t = txt(label, size, weight=BOLD)
    if sub:
        s = txt(sub, sub_size, MUTED)
        content = VGroup(t, s).arrange(DOWN, buff=0.08)
    else:
        content = t
    if content.width > w - 0.2:
        content.scale_to_fit_width(w - 0.2)
    content.move_to(r)
    return VGroup(r, content)


def wire(*pts, color=WIRE, width=3):
    return VMobject(stroke_color=color, stroke_width=width).set_points_as_corners([np.array(p) for p in pts])


def resistor(a, b, color=INK, n=6, amp=0.12, lead=0.25, width=3):
    """Zigzag resistor between points a and b."""
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    d = b - a
    L = np.linalg.norm(d)
    u = d / L
    nrm = np.array([-u[1], u[0], 0])
    body = L - 2 * lead
    pts = [a, a + u * lead]
    for i in range(n):
        f = (i + 0.5) / n
        pts.append(a + u * (lead + body * f) + nrm * amp * (1 if i % 2 == 0 else -1))
    pts += [b - u * lead, b]
    return VMobject(stroke_color=color, stroke_width=width).set_points_as_corners(pts)


def capacitor(a, b, color=INK, gap=0.12, plate=0.45, width=3, polar=False):
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    m = (a + b) / 2
    u = (b - a) / np.linalg.norm(b - a)
    nrm = np.array([-u[1], u[0], 0])
    g = VGroup(
        Line(a, m - u * gap / 2, stroke_color=color, stroke_width=width),
        Line(m + u * gap / 2, b, stroke_color=color, stroke_width=width),
        Line(m - u * gap / 2 - nrm * plate / 2, m - u * gap / 2 + nrm * plate / 2, stroke_color=color, stroke_width=width + 1),
        Line(m + u * gap / 2 - nrm * plate / 2, m + u * gap / 2 + nrm * plate / 2, stroke_color=color, stroke_width=width + 1),
    )
    return g


def ground(p, color=WIRE):
    p = np.array(p, dtype=float)
    return VGroup(*[Line(p + LEFT * w + DOWN * i * 0.08, p + RIGHT * w + DOWN * i * 0.08, stroke_color=color, stroke_width=3)
                    for i, w in enumerate([0.22, 0.14, 0.06])])


def opamp(center, size=1.2, color=INK, label=None, flip=False):
    """Triangle pointing right. Returns group with .plus, .minus, .out attrs.
    flip=True puts + on top."""
    c = np.array(center, dtype=float)
    h = size
    tri = Polygon(c + LEFT * h / 2 + UP * h / 2, c + LEFT * h / 2 + DOWN * h / 2, c + RIGHT * h / 2,
                  stroke_color=color, stroke_width=3, fill_color=PANEL, fill_opacity=1)
    top = c + LEFT * h / 2 + UP * h / 4
    bot = c + LEFT * h / 2 + DOWN * h / 4
    minus_p, plus_p = (bot, top) if flip else (top, bot)
    sm = txt("−", 22).move_to(minus_p + RIGHT * 0.15)
    sp = txt("+", 22).move_to(plus_p + RIGHT * 0.15)
    g = VGroup(tri, sm, sp)
    if label:
        l = txt(label, 16, MUTED).move_to(c + RIGHT * 0.02 + DOWN * 0.0)
        l.scale_to_fit_width(min(l.width, h * 0.45)).move_to(c + LEFT * h * 0.05)
        g.add(l)
    g.plus, g.minus, g.out = plus_p, minus_p, c + RIGHT * h / 2
    return g


def switch(a, b, closed=False, color=INK):
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    u = (b - a) / np.linalg.norm(b - a)
    nrm = np.array([-u[1], u[0], 0])
    d1, d2 = Dot(a, radius=0.05, color=color), Dot(b, radius=0.05, color=color)
    end = b if closed else a + (b - a) * 0.9 + nrm * 0.35
    arm = Line(a, end, stroke_color=color, stroke_width=3)
    return VGroup(d1, d2, arm)


def terminal(p, name, color=INK, side=LEFT):
    c = Circle(radius=0.09, stroke_color=color, stroke_width=3, fill_color=BG, fill_opacity=1).move_to(p)
    t = txt(name, 18, color, weight=BOLD).next_to(c, side, buff=0.1)
    return VGroup(c, t)


class FlowDots(VGroup):
    """Dots that stream along a path; call .start() via add_updater."""

    def __init__(self, path, n=8, color=YELLOW, radius=0.055, speed=0.25, **kw):
        super().__init__(**kw)
        self.path = path
        self.n = n
        self.speed = speed
        self.phase = 0.0
        for i in range(n):
            self.add(Dot(radius=radius, color=color))
        self._place()
        self.add_updater(lambda m, dt: m._step(dt))

    def _place(self):
        for i, d in enumerate(self.submobjects):
            a = (self.phase + i / self.n) % 1.0
            d.move_to(self.path.point_from_proportion(a))

    def _step(self, dt):
        self.phase = (self.phase + dt * self.speed) % 1.0
        self._place()


def packet(color=C_RC, label="@@EVT"):
    r = RoundedRectangle(corner_radius=0.06, width=0.9, height=0.32, fill_color=color, fill_opacity=1, stroke_width=0)
    t = mono(label, 13, BG).move_to(r)
    return VGroup(r, t)


def badge(s, color, size=20):
    t = txt(s, size, BG, weight=BOLD)
    r = RoundedRectangle(corner_radius=0.15, width=t.width + 0.4, height=t.height + 0.25, fill_color=color, fill_opacity=1, stroke_width=0)
    t.move_to(r)
    return VGroup(r, t)


def footer(s):
    return txt(s, 16, MUTED).to_edge(DOWN, buff=0.25).to_edge(RIGHT, buff=0.4)


def axis_numbers(ax, xs=None, ys=None, fmt=lambda v: f"{v:g}", size=16, color=MUTED):
    """Text tick labels (no LaTeX)."""
    g = VGroup()
    for x in xs or []:
        g.add(txt(fmt(x), size, color).next_to(ax.c2p(x, ax.y_range[0]), DOWN, buff=0.12))
    for y in ys or []:
        g.add(txt(fmt(y), size, color).next_to(ax.c2p(ax.x_range[0], y), LEFT, buff=0.12))
    return g
