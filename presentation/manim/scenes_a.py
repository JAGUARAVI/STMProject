from common import *


class Intro(Scene):
    def construct(self):
        title = txt("Automated Integrated Sensing", 56, weight=BOLD).move_to(UP * 3.0)
        sub = txt("one 4-wire terminal  ·  four measurement methods  ·  picks its own", 26, MUTED).next_to(title, DOWN, buff=0.2)
        self.play(Write(title), run_time=1.6)
        self.play(FadeIn(sub, shift=UP * 0.2), run_time=0.8)

        # DUT + Kelvin terminal
        tx = -4.6
        ys = [1.05, 0.35, -0.35, -1.05]
        names = ["FH", "SH", "SL", "FL"]
        terms = VGroup(*[terminal([tx, y, 0], n, side=LEFT) for y, n in zip(ys, names)])
        j5 = RoundedRectangle(corner_radius=0.1, width=1.05, height=2.7, stroke_color=WIRE, fill_color=PANEL, fill_opacity=1).move_to([tx - 0.22, 0, 0])
        j5l = txt("J5", 18, MUTED).next_to(j5, UP, buff=0.1)
        dut_body = RoundedRectangle(corner_radius=0.08, width=0.55, height=1.3, fill_color="#2A3654", fill_opacity=1, stroke_color=INK, stroke_width=2).move_to([-6.25, 0, 0])
        dut_l = txt("DUT", 18, weight=BOLD).rotate(PI / 2).move_to(dut_body)
        leads = VGroup(
            wire([-6.25, 0.65, 0], [-6.25, 1.05, 0], [tx - 0.75, 1.05, 0]),
            wire([-6.25, 0.65, 0], [-5.95, 0.65, 0], [-5.95, 0.35, 0], [tx - 0.75, 0.35, 0]),
            wire([-6.25, -0.65, 0], [-5.95, -0.65, 0], [-5.95, -0.35, 0], [tx - 0.75, -0.35, 0]),
            wire([-6.25, -0.65, 0], [-6.25, -1.05, 0], [tx - 0.75, -1.05, 0]),
        )
        self.add(j5)
        self.play(FadeIn(j5l), LaggedStart(*[GrowFromCenter(t) for t in terms], lag_ratio=0.15),
                  FadeIn(dut_body), FadeIn(dut_l), Create(leads), run_time=1.6)

        # Method cards
        cards_spec = [
            ("RC step response", "ADC1 + Gauss–Newton fit · nF → mF", C_RC),
            ("Relaxation oscillator", "COMP1 + DAC3 + TIM2 · pF → nF", C_OSC),
            ("4-wire Kelvin", "OPAMP1 current loop · 0.1 Ω → 22 MΩ", C_KEL),
            ("Transimpedance amp", "LMC6482, Rf 10 MΩ · 15 MΩ → 1 GΩ", C_TIA),
        ]
        cy = [1.35, 0.45, -0.45, -1.35]
        cards = VGroup()
        for (n, s, c), y in zip(cards_spec, cy):
            cards.add(box(n, w=4.6, h=0.78, color=c, sub=s, size=22, sub_size=15).move_to([3.7, y, 0]))
        hub = Dot([-1.6, 0, 0], radius=0.1, color=INK)
        hubl = txt("K1 / K2 relays", 16, MUTED).move_to([-2.6, -0.45, 0])
        trunk = wire([tx + 0.4, 0, 0], [-1.6, 0, 0])
        paths = VGroup(*[wire([-1.6, 0, 0], [-0.4, y, 0], [1.4, y, 0], color=c[2]) for c, y in zip(cards_spec, cy)])
        self.play(Create(trunk), FadeIn(hub), FadeIn(hubl), run_time=0.6)
        flows = []
        for p, card, spec in zip(paths, cards, cards_spec):
            self.play(Create(p), FadeIn(card, shift=LEFT * 0.3), run_time=0.7)
            y = card.get_center()[1]
            f = FlowDots(VMobject().set_points_as_corners([[tx + 0.4, 0, 0], [-1.6, 0, 0], [-0.4, y, 0], [1.4, y, 0]]),
                         n=5, color=spec[2], speed=0.45, radius=0.05)
            flows.append(f)
            self.add(f)
        # bias rail
        bias = box("DC bias 0–20 V", w=2.6, h=0.6, color=C_BIAS, size=20).move_to([-4.3, -2.0, 0])
        bw = wire([-4.3, -1.7, 0], [-4.3, -1.32, 0], color=C_BIAS)
        self.play(FadeIn(bias, shift=UP * 0.2), Create(bw), run_time=0.7)

        stats = VGroup(
            badge("C:  pF → mF", C_RC, 26),
            badge("R:  0.1 Ω → 1 GΩ", C_KEL, 26),
            badge("0–20 V DC bias on the DUT", C_BIAS, 26),
        ).arrange(RIGHT, buff=0.5).move_to(DOWN * 3.05)
        self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.3) for s in stats], lag_ratio=0.3), run_time=1.5)
        self.wait(2.5)
        brand = txt("Team 51 · Praise Claude · STM32G474", 20, MUTED).to_edge(DOWN, buff=0.12)
        self.play(FadeIn(brand), run_time=0.6)
        self.wait(2)


class SystemFlow(Scene):
    def construct(self):
        hdr = title_bar("System architecture", "signal path from the DUT to the browser")
        self.play(FadeIn(hdr), run_time=0.7)

        dut = box("DUT", w=1.3, h=1.0, color=INK, sub="4-wire J5").move_to([-6.0, 0.2, 0])
        rel = box("K1 / K2", w=1.4, h=1.0, sub="mode relays").move_to([-4.3, 0.2, 0])
        fe_spec = [("C-mode", "U3 mux · U2 · C_block", C_RC), ("Kelvin", "Q1 · OPAMP1 · U4", C_KEL),
                   ("TIA", "U1A · R16 10 MΩ", C_TIA), ("Bias SSRs", "U5–U7 · 0–20 V", C_BIAS)]
        fes = VGroup(*[box(a, w=2.2, h=0.72, color=c, sub=s, size=19, sub_size=14) for a, s, c in fe_spec]).arrange(DOWN, buff=0.18).move_to([-1.9, 0.2, 0])

        mcu = RoundedRectangle(corner_radius=0.15, width=3.0, height=3.9, stroke_color=INK, stroke_width=3, fill_color="#121C30", fill_opacity=1).move_to([1.35, 0.2, 0])
        mcu_t = txt("STM32G474", 22, weight=BOLD).next_to(mcu.get_top(), DOWN, buff=0.15)
        mcu_s = txt("Cortex-M4F · 170 MHz", 14, MUTED).next_to(mcu_t, DOWN, buff=0.05)
        periph = ["ADC1–4", "COMP1", "DAC3", "OPAMP1/3", "TIM2 cap", "TIM6+DMA", "Flash", "USB FS"]
        chips = VGroup(*[box(p, w=1.25, h=0.45, size=15, color="#3A4A6A") for p in periph]).arrange_in_grid(4, 2, buff=0.12).next_to(mcu_s, DOWN, buff=0.18)
        mcu_g = VGroup(mcu, mcu_t, mcu_s, chips)

        usb = box("USB CDC", w=1.6, h=0.8, sub="@@EVT JSON").move_to([4.0, 1.25, 0])
        host = box("dashboard.py", w=2.0, h=0.9, color=C_RC, sub="SSE · SQLite").move_to([4.25, -0.35, 0])
        web = box("Browser", w=1.6, h=0.8, color=GOOD, sub="live charts").move_to([6.0, 1.25, 0])
        db = box("SQLite", w=1.5, h=0.7, sub="CSV export").move_to([6.0, -1.6, 0])

        self.play(FadeIn(dut), FadeIn(rel), run_time=0.6)
        w1 = wire(dut.get_right(), rel.get_left())
        self.play(Create(w1), run_time=0.3)
        fanw = VGroup(*[wire(rel.get_right(), [rel.get_right()[0] + 0.25, rel.get_right()[1], 0], [rel.get_right()[0] + 0.25, f.get_left()[1], 0], f.get_left(), color=c[2])
                        for f, c in zip(fes, fe_spec)])
        self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.2) for f in fes], lag_ratio=0.15), Create(fanw), run_time=1.2)
        self.play(FadeIn(mcu_g), run_time=0.8)
        tomcu = VGroup(*[wire(f.get_right(), [mcu.get_left()[0], f.get_right()[1], 0], color=c[2]) for f, c in zip(fes, fe_spec)])
        self.play(Create(tomcu), LaggedStart(*[Indicate(c, color=INK, scale_factor=1.06) for c in chips], lag_ratio=0.08), run_time=1.4)
        w_usb = wire([mcu.get_right()[0], 1.25, 0], usb.get_left())
        w_host = wire(usb.get_bottom(), [4.0, host.get_top()[1], 0])
        w_web = wire(usb.get_right(), web.get_left())
        w_web2 = wire(host.get_right(), [6.0, -0.35, 0], web.get_bottom())
        w_db = wire([4.25, host.get_bottom()[1], 0], [4.25, -1.6, 0], db.get_left())
        self.play(FadeIn(usb), Create(w_usb), run_time=0.6)
        self.play(FadeIn(host), Create(w_host), run_time=0.6)
        self.play(FadeIn(web), FadeIn(db), Create(w_web2), Create(w_db), run_time=0.8)

        # packet animation
        route = VMobject().set_points_as_corners([dut.get_right(), rel.get_left(), rel.get_right(),
                                                  [rel.get_right()[0] + 0.25, rel.get_right()[1], 0],
                                                  [rel.get_right()[0] + 0.25, fes[0].get_left()[1], 0], fes[0].get_left()])
        dots = []
        for f, c in zip(fes, fe_spec):
            x0 = rel.get_right()[0]
            dots.append(FlowDots(VMobject().set_points_as_corners([rel.get_right(), [x0 + 0.25, rel.get_right()[1], 0],
                                  [x0 + 0.25, f.get_left()[1], 0], f.get_left()]), n=3, color=c[2], speed=0.5))
            dots.append(FlowDots(VMobject().set_points_as_corners([f.get_right(), [mcu.get_left()[0], f.get_right()[1], 0]]),
                                 n=2, color=c[2], speed=0.6))
        self.add(*dots)
        evt_path = VMobject().set_points_as_corners([[mcu.get_right()[0], 1.25, 0], usb.get_right() + LEFT * 0.8, [4.0, 0.3, 0], [5.25, -0.35, 0], [6.0, -0.35, 0], [6.0, 0.85, 0]])
        db_path = VMobject().set_points_as_corners([[5.25, -0.35, 0], [4.25, -0.8, 0], [4.25, -1.6, 0], [5.25, -1.6, 0]])
        for i in range(5):
            p = packet(C_RC if i % 2 == 0 else C_KEL, "cycle" if i % 2 == 0 else "res")
            p.move_to(evt_path.get_start())
            self.play(MoveAlongPath(p, evt_path), run_time=0.9, rate_func=linear)
            self.remove(p)
            if i == 1:
                q = packet(MUTED, "row").move_to(db_path.get_start())
                self.play(MoveAlongPath(q, db_path), run_time=0.6, rate_func=linear)
                self.remove(q)
        evt = mono('@@EVT {"t":"cycle","c":4.70e-07,"conf":0.97,"m":"adc"}', 18, GOOD).move_to(DOWN * 3.2)
        evtbg = SurroundingRectangle(evt, color="#2B3442", fill_color="#0B1220", fill_opacity=1, buff=0.15, corner_radius=0.08)
        self.play(FadeIn(evtbg), Write(evt), run_time=1.5)
        self.wait(2.5)
