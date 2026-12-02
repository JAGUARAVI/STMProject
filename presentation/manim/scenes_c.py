from common import *


def sw_v(top, bot, closed, color=INK):
    """Vertical switch from top to bottom."""
    top, bot = np.array(top, dtype=float), np.array(bot, dtype=float)
    end = bot if closed else bot + RIGHT * 0.32 + UP * 0.08
    return VGroup(Dot(top, radius=0.05, color=color), Dot(bot, radius=0.05, color=color), Line(top, end, stroke_color=color, stroke_width=3))


def sw_h(a, b, closed, color=INK):
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    end = b if closed else b + UP * 0.32 + LEFT * 0.08
    return VGroup(Dot(a, radius=0.05, color=color), Dot(b, radius=0.05, color=color), Line(a, end, stroke_color=color, stroke_width=3))


class BiasSequence(Scene):
    def construct(self):
        hdr = title_bar("Measuring under DC bias", "DUT sits at 0–20 V, the 3.3 V MCU never sees it")
        self.play(FadeIn(hdr), run_time=0.7)

        Y = 2.1
        src = Circle(radius=0.3, stroke_color=C_BIAS, stroke_width=3).move_to([-6.4, 0.7, 0])
        srcp = txt("+", 22, C_BIAS).move_to(src).shift(UP * 0.1)
        srcl = txt("J6 V_BIAS 0–20 V", 14, C_BIAS).next_to(src, DOWN, buff=0.12).shift(RIGHT * 0.25)
        rail_a = wire(src.get_top(), [-6.4, Y, 0], [-5.7, Y, 0], color=C_BIAS)
        r12 = resistor([-5.7, Y, 0], [-4.1, Y, 0], color=INK)
        r12l = txt("R12 4.8 MΩ  (DC feed)", 14, MUTED).next_to(r12, UP, buff=0.1)
        rail_b = wire([-4.1, Y, 0], [-3.2, Y, 0])
        b1 = wire([-6.0, Y, 0], [-6.0, Y - 0.8, 0], [-5.7, Y - 0.8, 0])
        b2 = wire([-3.95, Y - 0.8, 0], [-3.75, Y - 0.8, 0], [-3.75, Y, 0])
        r9 = resistor([-4.85, Y - 0.8, 0], [-3.95, Y - 0.8, 0], color=INK, n=4)
        r9l = txt("R9 47 Ω", 13, MUTED).next_to(r9, DOWN, buff=0.12)
        ssr1_pts = ([-5.7, Y - 0.8, 0], [-4.85, Y - 0.8, 0])
        ssr1 = sw_h(*ssr1_pts, False)
        ssr1l = txt("SSR1 U5", 13, C_BIAS).next_to(VGroup(Dot(ssr1_pts[0]), Dot(ssr1_pts[1])), DOWN, buff=0.12)
        fh = Dot([-3.2, Y, 0], radius=0.07, color=INK)
        fhl = txt("FH", 18, INK, weight=BOLD).next_to(fh, UP, buff=0.1)
        dut = capacitor([-3.2, Y, 0], [-3.2, Y - 1.3, 0], color=C_RC)
        dutl = txt("DUT", 16, C_RC, weight=BOLD).next_to(dut, RIGHT, buff=0.08)
        g1 = ground([-3.2, Y - 1.3, 0])
        fll = txt("FL", 13, MUTED).next_to(g1, LEFT, buff=0.1)
        d_w = wire([-3.2, Y, 0], [-2.0, Y, 0], [-2.0, Y - 0.2, 0])
        ssr2_pts = ([-2.0, Y - 0.2, 0], [-2.0, Y - 0.75, 0])
        ssr2 = sw_v(*ssr2_pts, False)
        r10 = resistor([-2.0, Y - 0.75, 0], [-2.0, Y - 1.35, 0], color=INK, n=3)
        g2 = ground([-2.0, Y - 1.35, 0])
        ssr2l = txt("SSR2 U7 · R10 100 Ω", 13, C_BIAS).move_to([-2.2, Y - 1.85, 0])
        cb_w = wire([-2.0, Y, 0], [-0.5, Y, 0])
        cb = capacitor([-0.5, Y, 0], [-0.5, Y - 1.1, 0], color=INK)
        cbl = txt("C_block 1000 µF ‖ 68 nF", 13, MUTED).move_to([-0.6, Y + 0.3, 0])
        vc = Dot([-0.5, Y - 1.35, 0], radius=0.07, color=C_OSC)
        vcw = wire([-0.5, Y - 1.1, 0], [-0.5, Y - 1.35, 0])
        vcl = txt("VCAP → PA1 / COMP1", 13, C_OSC).move_to([-1.75, Y - 2.2, 0])
        vcar = Arrow([-0.6, Y - 1.4, 0], [-1.0, Y - 2.05, 0], buff=0.05, stroke_width=2, color=C_OSC, max_tip_length_to_length_ratio=0.2)
        ssr3_pts = ([-0.5, Y - 1.55, 0], [-0.5, Y - 2.1, 0])
        vcw2 = wire([-0.5, Y - 1.35, 0], [-0.5, Y - 1.55, 0])
        ssr3 = sw_v(*ssr3_pts, False)
        r11 = resistor([-0.5, Y - 2.1, 0], [-0.5, Y - 2.6, 0], color=INK, n=3)
        g3 = ground([-0.5, Y - 2.6, 0])
        ssr3l = txt("SSR3 U6 clamp · R11 1 Ω", 13, C_BIAS).move_to([-1.75, Y - 2.55, 0])
        sch = VGroup(src, srcp, srcl, rail_a, r12, r12l, rail_b, b1, b2, r9, r9l, ssr1, ssr1l, fh, fhl, dut, dutl, g1, fll,
                     d_w, ssr2, r10, g2, ssr2l, cb_w, cb, cbl, vc, vcw, vcl, vcar, vcw2, ssr3, r11, g3, ssr3l)
        self.play(LaggedStart(*[FadeIn(m) for m in sch], lag_ratio=0.03), run_time=2.2)

        # state badge + interlock note
        states = {"IDLE": MUTED, "PRE-CHARGING": C_OSC, "BIASED": C_BIAS, "MEASURING": C_RC, "DISCHARGING": GOOD}
        badge_pos = np.array([-4.6, -1.9, 0])
        cur_badge = badge("IDLE", MUTED, 24).move_to(badge_pos)
        bl = txt("front-end state", 15, MUTED).next_to(cur_badge, UP, buff=0.15)
        note = txt("PB11 drives SSR1 + SSR3 together → hardware interlock", 15, MUTED).move_to([-3.9, -3.0, 0])
        self.play(FadeIn(cur_badge), FadeIn(bl), FadeIn(note), run_time=0.6)

        # ---------- plots ----------
        TMAX = 10.0
        ax1 = Axes(x_range=[0, TMAX, 1], y_range=[-1, 22, 5], x_length=5.4, y_length=2.3,
                   axis_config=dict(color=MUTED, stroke_width=2, include_ticks=False), tips=False).move_to([4.0, 1.0, 0])
        ax2 = Axes(x_range=[0, TMAX, 1], y_range=[-0.6, 3.6, 1], x_length=5.4, y_length=1.9,
                   axis_config=dict(color=MUTED, stroke_width=2, include_ticks=False), tips=False).move_to([4.0, -1.75, 0])
        ax1.add(axis_numbers(ax1, ys=[0, 10, 20]))
        ax2.add(axis_numbers(ax2, ys=[0, 1.65, 3.3]))
        l1 = txt("V(FH)  DUT top (V)", 16, MUTED).next_to(ax1, UP, buff=0.1).align_to(ax1, LEFT)
        l2 = txt("V(VCAP)  MCU side (V)", 16, MUTED).next_to(ax2, UP, buff=0.1).align_to(ax2, LEFT)
        rail = DashedLine(ax2.c2p(0, 3.3), ax2.c2p(TMAX, 3.3), color=MUTED, stroke_width=1.5)
        self.play(Create(ax1), Create(ax2), FadeIn(l1), FadeIn(l2), Create(rail), run_time=1.0)

        phases = [(0.0, 0.6, "IDLE"), (0.6, 3.2, "PRE-CHARGING"), (3.2, 3.8, "BIASED"), (3.8, 7.2, "MEASURING"), (7.2, 9.4, "DISCHARGING"), (9.4, TMAX, "IDLE")]

        Vb, tp = 20.0, 0.38
        P = 0.42

        def osc(t):
            ph = (t - 3.8) % P
            # 1.65 V +/- 0.35 V (ripple drawn 10x for visibility)
            up = ph < P / 2
            f = ph / (P / 2) if up else (ph - P / 2) / (P / 2)
            return 1.3 + 0.7 * f if up else 2.0 - 0.7 * f

        def vfh(t):
            if t < 0.6:
                return 0.0
            if t < 3.8:
                return Vb * (1 - np.exp(-(t - 0.6) / tp))
            if t < 7.2:
                return Vb + (osc(t) - 1.65) if t > 4.2 else Vb
            return Vb * np.exp(-(t - 7.2) / tp)

        def vcap(t):
            if t < 3.8:
                return 0.0
            if t < 4.2:
                return 1.3 * (t - 3.8) / 0.4
            if t < 7.2:
                return osc(t)
            if t < 7.6:
                return -0.35 * np.sin((t - 7.2) / 0.4 * np.pi / 2)
            return -0.35 * np.exp(-(t - 7.6) / 0.6)

        tt = ValueTracker(1e-3)
        tr1 = always_redraw(lambda: ax1.plot(vfh, x_range=[0, tt.get_value(), 0.01], color=C_BIAS, stroke_width=4, use_smoothing=False))
        tr2 = always_redraw(lambda: ax2.plot(vcap, x_range=[0, tt.get_value(), 0.01], color=C_OSC, stroke_width=4, use_smoothing=False))
        cursor = always_redraw(lambda: DashedLine(ax1.c2p(tt.get_value(), 22), ax2.c2p(tt.get_value(), -0.6), color=MUTED, stroke_width=1.5))
        self.add(tr1, tr2, cursor)

        ssr_state = {"PRE-CHARGING": (True, False, True), "DISCHARGING": (False, True, False)}

        def set_switches(s1, s2, s3):
            return [Transform(ssr1, sw_h(*ssr1_pts, s1, C_BIAS if s1 else INK)),
                    Transform(ssr2, sw_v(*ssr2_pts, s2, C_BIAS if s2 else INK)),
                    Transform(ssr3, sw_v(*ssr3_pts, s3, C_BIAS if s3 else INK))]

        flows = []
        for t0, t1, name in phases:
            nb = badge(name, states[name], 24).move_to(badge_pos)
            sw = ssr_state.get(name, (False, False, False))
            band = Rectangle(width=ax1.c2p(t1, 0)[0] - ax1.c2p(t0, 0)[0], height=ax1.c2p(0, 22)[1] - ax2.c2p(0, -0.6)[1],
                             fill_color=states[name], fill_opacity=0.07, stroke_width=0)
            band.move_to([(ax1.c2p(t0, 0)[0] + ax1.c2p(t1, 0)[0]) / 2, (ax1.c2p(0, 22)[1] + ax2.c2p(0, -0.6)[1]) / 2, 0])
            self.play(Transform(cur_badge, nb), *set_switches(*sw), FadeIn(band), run_time=0.5)
            for f in flows:
                self.remove(f)
            flows = []
            if name == "PRE-CHARGING":
                flows = [FlowDots(VMobject().set_points_as_corners([[-6.4, Y, 0], [-6.0, Y, 0], [-6.0, Y - 0.8, 0], [-3.75, Y - 0.8, 0], [-3.75, Y, 0], [-3.2, Y, 0], [-3.2, Y - 0.5, 0]]), n=7, color=C_BIAS, speed=0.5)]
            elif name == "MEASURING":
                flows = [FlowDots(VMobject().set_points_as_corners([[-0.5, Y - 1.35, 0], [-0.5, Y - 1.1, 0]]), n=2, color=C_OSC, speed=1.2)]
            elif name == "DISCHARGING":
                flows = [FlowDots(VMobject().set_points_as_corners([[-3.2, Y, 0], [-2.0, Y, 0], [-2.0, Y - 1.35, 0]]), n=5, color=GOOD, speed=0.6)]
            for f in flows:
                self.add(f)
            dur = {"IDLE": 0.6, "PRE-CHARGING": 3.0, "BIASED": 1.0, "MEASURING": 4.0, "DISCHARGING": 2.6}[name]
            self.play(tt.animate.set_value(min(t1, TMAX - 1e-3)), run_time=dur, rate_func=linear)
            if name == "MEASURING":
                a1 = txt("ripple ×10 for visibility", 14, MUTED).next_to(ax2.c2p(5.5, 3.3), UP, buff=0.05)
                self.play(FadeIn(a1), run_time=0.3)
            if name == "DISCHARGING":
                a2 = txt("BAV199 clamp", 14, MUTED).next_to(ax2.c2p(8.0, -0.4), RIGHT, buff=0.1)
                self.play(FadeIn(a2), run_time=0.3)
        for f in flows:
            self.remove(f)
        take = txt("20 V on the DUT · 0–3.3 V at the pin", 22, INK, weight=BOLD).move_to([4.0, -3.45, 0])
        self.play(FadeIn(take, shift=UP * 0.2), run_time=0.8)
        self.wait(2.5)


class Kelvin(Scene):
    def construct(self):
        hdr = title_bar("R-mode A · 4-wire Kelvin", "0.1 Ω → 22 MΩ: force a known current, sense on separate leads")
        self.play(FadeIn(hdr), run_time=0.7)

        # OPAMP1 servo
        op = opamp([-4.6, 1.1, 0], size=1.2, label="OPAMP1", flip=False)  # - top, + bottom
        vref = box("VREF", w=1.3, h=0.55, color=C_KEL, sub="0.405 V", size=16, sub_size=12).move_to([-6.25, op.plus[1] - 0.45, 0])
        w_vref = wire(vref.get_right(), [op.plus[0] - 0.3, vref.get_right()[1], 0], [op.plus[0] - 0.3, op.plus[1], 0], op.plus)
        # Q1 pmos box simplified
        qx = -2.4
        q1 = box("Q1", w=0.9, h=0.75, color=INK, sub="AO3401A", size=16, sub_size=11).move_to([qx, 2.2, 0])
        vdd = txt("+3.3 V", 15, MUTED).next_to(q1, RIGHT, buff=0.15)
        w_gate = wire(op.out, [qx - 1.0, op.out[1], 0], [qx - 1.0, 2.2, 0], q1.get_left())
        d6 = txt("D6", 14, MUTED).move_to([qx + 0.4, 1.35, 0])
        # FH lead resistance -> DUT -> FL lead -> MUXR_COM -> Rsense -> gnd
        fhp = np.array([qx, 0.9, 0])
        w_q = wire(q1.get_bottom(), [qx, 1.55, 0])
        dtri = Triangle(fill_color=INK, fill_opacity=1, stroke_width=0).scale(0.12).rotate(PI).move_to([qx, 1.42, 0])
        w_q2 = wire([qx, 1.32, 0], [qx, 1.25, 0])
        rlead1 = resistor([qx, 1.25, 0], fhp, color=C_BIAS, n=3, amp=0.08)
        rl1 = txt("R_lead", 13, C_BIAS).next_to(rlead1, LEFT, buff=0.1)
        fh = terminal(fhp, "FH", side=RIGHT)
        dut_top, dut_bot = np.array([qx, 0.55, 0]), np.array([qx, -0.75, 0])
        w_fh = wire(fhp, dut_top)
        rdut = resistor(dut_top, dut_bot, color=C_KEL, n=6, amp=0.14)
        rdl = txt("R_DUT", 18, C_KEL, weight=BOLD).next_to(rdut, LEFT, buff=0.2)
        flp = np.array([qx, -1.1, 0])
        w_fl = wire(dut_bot, flp)
        fl = terminal(flp, "FL", side=RIGHT)
        rlead2 = resistor(flp, [qx, -1.7, 0], color=C_BIAS, n=3, amp=0.08)
        rl2 = txt("R_lead", 13, C_BIAS).next_to(rlead2, LEFT, buff=0.1)
        mux = np.array([qx, -2.0, 0])
        w_mux = wire([qx, -1.7, 0], mux)
        muxd = Dot(mux, radius=0.07, color=INK)
        muxl = txt("MUXR_COM", 14, MUTED).next_to(muxd, RIGHT, buff=0.12)
        rs = resistor(mux, [qx, -3.0, 0], color=INK, n=5)
        rsl = txt("R_sense (U4: R5–R8)\n98.9 Ω · 993.6 Ω · 98.6 kΩ · 4.7 MΩ", 13, MUTED).next_to(rs, RIGHT, buff=0.2)
        g = ground([qx, -3.0, 0])
        fb = wire(mux, [-5.6, -2.0, 0], [-5.6, op.minus[1] + 0.6, 0], [op.minus[0] - 0.25, op.minus[1] + 0.6, 0], [op.minus[0] - 0.25, op.minus[1], 0], op.minus, color=C_KEL)
        # sense leads
        shp = np.array([qx + 1.4, 0.55, 0])
        slp = np.array([qx + 1.4, -0.75, 0])
        w_sh = wire(dut_top, shp, [1.0, 0.55, 0], color=C_KEL)
        w_sl = wire(dut_bot, slp, [1.0, -0.75, 0], color=C_KEL)
        sh = terminal(shp, "SH", side=UP)
        sl = terminal(slp, "SL", side=DOWN)
        vn = box("V_N", w=2.7, h=0.66, color=C_KEL, sub="U9 → OPAMP3 PGA → ADC3", size=17, sub_size=13).move_to([2.3, 0.55, 0])
        vb = box("V_B", w=2.7, h=0.66, color=C_KEL, sub="U1B buffer → ADC4", size=17, sub_size=13).move_to([2.3, -0.75, 0])
        sch = VGroup(op, vref, w_vref, q1, vdd, w_gate, w_q, dtri, d6, w_q2, rlead1, rl1, fh, w_fh, rdut, rdl, w_fl, fl, rlead2, rl2,
                     w_mux, muxd, muxl, rs, rsl, g, fb)
        self.play(LaggedStart(*[FadeIn(m) for m in sch], lag_ratio=0.03), run_time=2.2)
        servo = txt("servo: OPAMP1 drives Q1 until MUXR_COM = VREF", 16, C_KEL).move_to([-4.2, -3.5, 0])
        self.play(FadeIn(servo), Indicate(fb, color=C_KEL), run_time=1.2)
        cur = txt("I = VREF / R_sense  (constant)", 20, INK, weight=BOLD).move_to([-4.6, -0.6, 0])
        force = FlowDots(VMobject().set_points_as_corners([q1.get_bottom(), fhp, dut_bot, mux, [qx, -2.95, 0]]), n=10, color=YELLOW, speed=0.22, radius=0.06)
        self.add(force)
        self.play(FadeIn(cur), run_time=0.8)
        self.wait(1.5)

        # 2-wire panel
        p2 = VGroup(txt("2-wire reading", 20, C_BIAS, weight=BOLD),
                    mono("R = R_DUT + 2·R_lead", 18),
                    mono("1.00 Ω DUT, 0.25 Ω leads", 16, MUTED),
                    mono("→ reads 1.50 Ω  (+50 %)", 18, C_BIAS)).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([4.6, 2.1, 0])
        self.play(FadeIn(p2, shift=LEFT * 0.2), Indicate(rlead1, color=C_BIAS), Indicate(rlead2, color=C_BIAS), run_time=1.4)
        self.wait(0.8)
        self.play(Create(w_sh), Create(w_sl), FadeIn(sh), FadeIn(sl), FadeIn(vn), FadeIn(vb), run_time=1.4)
        zero = txt("sense leads carry ≈ 0 A  →  no drop in R_lead", 16, C_KEL).move_to([2.6, -1.55, 0])
        self.play(FadeIn(zero), run_time=0.6)
        p4 = VGroup(txt("4-wire reading", 20, C_KEL, weight=BOLD),
                    mono("R = R_sense·(V_N − V_B)/V_B", 18),
                    mono("ratiometric: VREF drift cancels", 16, MUTED),
                    mono("→ reads 1.002 Ω  (+0.2 %)", 18, GOOD)).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([4.6, -2.75, 0])
        self.play(FadeIn(p4, shift=LEFT * 0.2), run_time=1.0)
        self.wait(3)
        self.remove(force)


class TIA(Scene):
    def construct(self):
        hdr = title_bar("R-mode B · transimpedance amplifier", "15 MΩ → 1 GΩ: turn nanoamps into volts, guard the leakage")
        self.play(FadeIn(hdr), run_time=0.7)

        opc = np.array([1.0, -0.7, 0])
        op = opamp(opc, size=1.5, label="U1A", flip=False)  # - top
        sn = np.array([-1.2, op.minus[1], 0])  # summing node
        # Q1 fully on -> FH ~ 2.7 V
        fhp = np.array([-4.6, op.minus[1], 0])
        src = box("FH ≈ 2.7 V", w=1.7, h=0.6, color=C_TIA, sub="Q1 fully on", size=17, sub_size=12).move_to([-6.0, 1.6, 0])
        w0 = wire(src.get_bottom(), [-6.0, op.minus[1], 0], fhp)
        rdut = resistor(fhp, [-2.6, op.minus[1], 0], color=C_TIA, n=6)
        rdl = txt("R_DUT  (up to 1 GΩ)", 17, C_TIA, weight=BOLD).next_to(rdut, DOWN, buff=0.2)
        flt = terminal([-2.6, op.minus[1], 0], "FL", side=UP)
        w1 = wire([-2.6, op.minus[1], 0], op.minus)
        snd = Dot(sn, radius=0.07, color=INK)
        # feedback Rf || Cf
        fy = op.minus[1] + 1.4
        wf1 = wire(sn, [sn[0], fy, 0], [-0.5, fy, 0])
        rf = resistor([-0.5, fy, 0], [2.3, fy, 0], color=INK, n=6)
        rfl = txt("R16 10 MΩ 0.1 %", 15, MUTED).next_to(rf, UP, buff=0.1)
        cy = fy + 0.9
        wc1 = wire([sn[0], fy, 0], [sn[0], cy, 0], [0.5, cy, 0])
        cf = capacitor([0.5, cy, 0], [1.3, cy, 0], color=INK)
        cfl = txt("C4 10 pF", 14, MUTED).next_to(cf, RIGHT, buff=0.15).shift(UP * 0.15)
        wc2 = wire([1.3, cy, 0], [2.6, cy, 0], [2.6, op.out[1], 0])
        wf2 = wire([2.3, fy, 0], [2.6, fy, 0])
        wout = wire(op.out, [3.6, op.out[1], 0])
        outl = txt("TIA_OUT → PA6 / ADC2", 16, C_TIA).next_to([3.6, op.out[1], 0], RIGHT, buff=0.1)
        vb = box("VBIAS", w=1.3, h=0.55, color=C_TIA, sub="1.65 V (PA5)", size=15, sub_size=11).move_to([-1.0, op.plus[1] - 0.75, 0])
        wvb = wire(vb.get_right(), [op.plus[0] - 0.3, vb.get_right()[1], 0], [op.plus[0] - 0.3, op.plus[1], 0], op.plus)
        sch = VGroup(src, w0, rdut, rdl, flt, w1, snd, wf1, rf, rfl, wc1, cf, cfl, wc2, wf2, op, wout, outl, vb, wvb)
        self.play(LaggedStart(*[FadeIn(m) for m in sch], lag_ratio=0.04), run_time=2.0)
        vg = txt("virtual ground:\nFL held at VBIAS", 16, INK).move_to([-4.3, -1.6, 0])
        self.play(FadeIn(vg), Flash(snd, color=C_TIA), run_time=1.0)

        flow = FlowDots(VMobject().set_points_as_corners([fhp, sn, [sn[0], fy, 0], [2.6, fy, 0], [2.6, op.out[1], 0], op.out]), n=9, color=YELLOW, speed=0.2)
        self.add(flow)
        eq = VGroup(txt("I = (V_FH − VBIAS) / R_DUT  ≈ 1 nA at 1 GΩ", 20, INK),
                    txt("V_out = VBIAS − I · R_f   →   10 mV per nA", 20, INK, weight=BOLD)).arrange(DOWN, buff=0.14, aligned_edge=LEFT).move_to([3.4, -2.6, 0])
        self.play(FadeIn(eq), run_time=1.0)
        self.wait(1.5)

        # leakage + guard
        leak_src = txt("PCB leakage from 3.3 V", 15, C_BIAS).move_to([-2.0, -2.65, 0])
        leak_path = VMobject().set_points_as_corners([[-2.0, -2.35, 0], [-1.4, -1.3, 0], sn])
        leak = FlowDots(leak_path, n=4, color=C_BIAS, speed=0.35)
        bad = txt("pA leakage ≈ 1 % error at 1 GΩ", 15, C_BIAS).next_to(leak_src, DOWN, buff=0.1)
        self.play(FadeIn(leak_src), FadeIn(bad), run_time=0.6)
        self.add(leak)
        self.wait(2)
        guard = DashedVMobject(RoundedRectangle(corner_radius=0.25, width=1.3, height=2.3, stroke_color=GOOD, stroke_width=3), num_dashes=36).move_to([sn[0], op.minus[1] + 0.8, 0])
        gl = txt("guard ring\nat VBIAS", 15, GOOD).next_to(guard, LEFT, buff=0.15).shift(UP * 0.7)
        self.remove(leak)
        divert = FlowDots(VMobject().set_points_as_corners([[-2.0, -2.35, 0], [-1.6, -1.0, 0], [-2.05, -0.4, 0], [-2.6, 0.05, 0], [-3.2, 0.3, 0]]), n=4, color=C_BIAS, speed=0.35)
        good = txt("guard at same potential → no current into the node", 15, GOOD).next_to(leak_src, DOWN, buff=0.1)
        self.play(Create(guard), FadeIn(gl), Transform(bad, good), run_time=1.2)
        self.add(divert)
        self.wait(3)
        self.remove(flow, divert)
