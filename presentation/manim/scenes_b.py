from common import *


def fit_iterates(t, v, A0, tau0, n=7):
    """Gauss-Newton on V = A(1-exp(-t/tau)); returns list of (A, tau, R2)."""
    A, tau = A0, tau0
    out = []
    ss_tot = np.sum((v - v.mean()) ** 2)
    for _ in range(n):
        e = np.exp(-t / tau)
        f = A * (1 - e)
        r = v - f
        out.append((A, tau, 1 - np.sum(r ** 2) / ss_tot))
        J = np.column_stack([1 - e, -A * t * e / tau ** 2])
        d = np.linalg.lstsq(J, r, rcond=None)[0]
        A, tau = A + d[0], max(tau + d[1], tau * 0.2)
    e = np.exp(-t / tau)
    out.append((A, tau, 1 - np.sum((v - A * (1 - e)) ** 2) / ss_tot))
    return out


class RCStep(Scene):
    def construct(self):
        hdr = title_bar("C-mode A · RC step response", "nF → mF: sample the charge curve, fit τ, C = τ / R_eff")
        self.play(FadeIn(hdr), run_time=0.7)

        # ---------- circuit (left) ----------
        bx, by = -5.6, 1.0
        buf = Polygon([bx - 0.35, by + 0.35, 0], [bx - 0.35, by - 0.35, 0], [bx + 0.35, by, 0], stroke_color=INK, stroke_width=3, fill_color=PANEL, fill_opacity=1)
        bufl = txt("U2", 16, MUTED).next_to(buf, UP, buff=0.08)
        drv = txt("PA0 step", 18, C_RC).next_to(buf, LEFT, buff=0.12)
        if drv.get_left()[0] < -6.9:
            drv.next_to(buf, DOWN, buff=0.15)
        node = np.array([-2.6, by, 0])
        res = resistor([bx + 0.35, by, 0], node, color=INK)
        resl = txt("U3 range R  (R2 993.6 Ω)", 16, MUTED).next_to(res, UP, buff=0.12)
        cb = capacitor(node, node + DOWN * 1.1, color=INK)
        cbl = txt("C_block  C1 1000 µF ‖ C2 68 nF", 15, MUTED).next_to(cb, RIGHT, buff=0.15)
        cd = capacitor(node + DOWN * 1.1, node + DOWN * 2.3, color=C_RC)
        cdl = txt("DUT  (FH → FL)", 16, C_RC, weight=BOLD).next_to(cd, RIGHT, buff=0.15)
        gnd = ground(node + DOWN * 2.3)
        ndot = Dot(node, radius=0.07, color=INK)
        adcw = wire(node, node + UP * 0.9, node + UP * 0.9 + RIGHT * 0.5)
        adc = box("ADC1", w=1.6, h=0.62, color=C_RC, sub="TIM6 trig · DMA", size=17, sub_size=12).next_to(adcw.get_end(), RIGHT, buff=0)
        vcapl = txt("VCAP · PA1", 15, MUTED).next_to(ndot, LEFT, buff=0.15).shift(DOWN * 0.3)
        circ = VGroup(buf, bufl, drv, res, resl, cb, cbl, cd, cdl, gnd, ndot, adcw, adc, vcapl)
        self.play(LaggedStart(*[FadeIn(m) for m in circ], lag_ratio=0.06), run_time=2.0)

        # ---------- graph (right) ----------
        tau_true, A_true = 0.4672, 3.18  # ms, V
        ax = Axes(x_range=[0, 2.5, 0.5], y_range=[0, 3.5, 1], x_length=6.0, y_length=3.6,
                  axis_config=dict(color=MUTED, stroke_width=2, include_ticks=True),
                  tips=False).move_to([3.4, -0.55, 0])
        ax.add(axis_numbers(ax, xs=[0.5, 1, 1.5, 2, 2.5], ys=[1, 2, 3]))
        xl = txt("t (ms)", 16, MUTED).next_to(ax.x_axis, DOWN, buff=0.35).align_to(ax.x_axis, RIGHT)
        yl = txt("V_CAP (V)", 16, MUTED).next_to(ax.y_axis, UP, buff=0.12)
        self.play(Create(ax), FadeIn(xl), FadeIn(yl), run_time=1.0)

        tt = ValueTracker(0.0)
        f_true = lambda x: A_true * (1 - np.exp(-x / tau_true))
        trace = always_redraw(lambda: ax.plot(f_true, x_range=[0, max(tt.get_value(), 1e-3), 0.01], color=C_RC, stroke_width=4, stroke_opacity=0.55))
        charge = FlowDots(VMobject().set_points_as_corners([[bx + 0.35, by, 0], node, node + DOWN * 1.0]), n=6, color=C_RC, speed=0.6)
        self.add(trace, charge)
        self.play(tt.animate.set_value(2.5), run_time=3.0, rate_func=linear)
        self.remove(charge)

        rng = np.random.default_rng(7)
        ts = np.linspace(0.02, 2.4, 48)
        vs = f_true(ts) + rng.normal(0, 0.025, ts.size)
        vs[17] += 0.09  # one glitch sample the fit must tolerate
        dots = VGroup(*[Dot(ax.c2p(a, b), radius=0.045, color=INK) for a, b in zip(ts, vs)])
        smp = txt("48 samples · 42.5 MHz ADC clock · 8× oversampling", 16, MUTED).next_to(ax, UP, buff=0.35)
        self.play(LaggedStart(*[GrowFromCenter(d) for d in dots], lag_ratio=0.04), FadeIn(smp), FadeOut(trace), run_time=2.2)

        its = fit_iterates(ts, vs, A0=2.2, tau0=0.12)
        A, tau, r2 = its[0]
        cand = ax.plot(lambda x: A * (1 - np.exp(-x / tau)), x_range=[0, 2.5, 0.01], color=C_OSC, stroke_width=4)
        info = VGroup(mono("Gauss–Newton", 20, C_OSC), mono("", 20), mono("", 20), mono("", 20)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        info.move_to([-4.3, -2.75, 0])

        def info_lines(k, A, tau, r2):
            return VGroup(mono("Gauss–Newton fit", 20, C_OSC), mono(f"iter {k}", 20), mono(f"τ  = {tau * 1000:7.1f} µs", 20),
                          mono(f"R² = {max(r2, -9):.4f}", 20)).arrange(DOWN, aligned_edge=LEFT, buff=0.1).move_to([-3.95, -2.85, 0])
        cur = info_lines(0, A, tau, r2)
        self.play(Create(cand), FadeIn(cur), run_time=1.0)
        for k, (A, tau, r2) in enumerate(its[1:], start=1):
            newc = ax.plot(lambda x, A=A, tau=tau: A * (1 - np.exp(-x / tau)), x_range=[0, 2.5, 0.01], color=C_OSC if k < len(its) - 1 else GOOD, stroke_width=4)
            nl = info_lines(k, A, tau, r2)
            self.play(Transform(cand, newc), Transform(cur, nl), run_time=0.65)
        A, tau, r2 = its[-1]
        R_eff = 993.6
        C = tau * 1e-3 / R_eff
        res_t = VGroup(
            txt(f"τ = {tau * 1000:.1f} µs   ·   R² = {r2:.4f}", 24, GOOD, weight=BOLD),
            txt(f"C = τ / R_eff = {C * 1e9:.0f} nF   (C_block series-inverted)", 22, INK),
        ).arrange(DOWN, buff=0.12).next_to(ax, DOWN, buff=0.55)
        # mark tau on the plot
        tl = DashedLine(ax.c2p(tau, 0), ax.c2p(tau, A * (1 - np.exp(-1))), color=GOOD, stroke_width=2)
        tlab = txt("τ  (63.2 %)", 16, GOOD).next_to(ax.c2p(tau, A * 0.632), RIGHT, buff=0.12)
        self.play(Create(tl), FadeIn(tlab), Write(res_t), run_time=1.6)
        self.wait(3)


class Oscillator(Scene):
    def construct(self):
        hdr = title_bar("C-mode B · relaxation oscillator", "pF → nF: COMP1 closes the loop, TIM2 times it in hardware")
        self.play(FadeIn(hdr), run_time=0.7)

        # ---------- schematic ----------
        oc = np.array([-3.6, 0.9, 0])
        op = opamp(oc, size=1.3, label="COMP1", flip=True)  # + on top
        dac = box("DAC3", w=1.25, h=0.55, color=C_OSC, sub="1.65 V", size=16, sub_size=12).move_to([-5.9, 0.6 - 0.32 + 0.0, 0])
        dac.move_to([-5.7, op.minus[1], 0])
        w_dac = wire(dac.get_right(), op.minus)
        vnode = np.array([-5.0, -1.4, 0])
        w_plus = wire(op.plus, [-4.8, op.plus[1], 0], [-4.8, 2.0, 0], [-6.5, 2.0, 0], [-6.5, vnode[1], 0], [vnode[0] - 0.3, vnode[1], 0])
        hyst = txt("70 mV hysteresis · inverted", 14, MUTED).next_to(op, DOWN, buff=0.12)
        outp = op.out
        pa0 = np.array([outp[0] + 0.5, outp[1], 0])
        w_out = wire(outp, pa0, [pa0[0], vnode[1], 0])
        pa0l = txt("PA0", 16, C_OSC).next_to(pa0, UP, buff=0.08)
        r = resistor([pa0[0], vnode[1], 0], [vnode[0] + 0.25, vnode[1], 0], color=INK)
        rl = txt("R (U3 range)", 15, MUTED).next_to(r, DOWN, buff=0.12)
        nd = Dot([vnode[0], vnode[1], 0], radius=0.07, color=INK)
        w_nd = wire([vnode[0] + 0.25, vnode[1], 0], [vnode[0] - 0.3, vnode[1], 0])
        cap = capacitor(vnode, vnode + DOWN * 1.1, color=C_OSC)
        capl = txt("DUT", 16, C_OSC, weight=BOLD).next_to(cap, LEFT, buff=0.15)
        g = ground(vnode + DOWN * 1.1)
        tim = box("TIM2 capture", w=2.0, h=0.62, color=C_OSC, sub="5.88 ns / tick", size=16, sub_size=12).move_to([pa0[0] + 0.1, 2.3, 0])
        w_tim = DashedLine(pa0 + UP * 0.05, tim.get_bottom(), color=C_OSC, stroke_width=2)
        tisel = txt("internal (TISEL)", 13, MUTED).next_to(w_tim, RIGHT, buff=0.08)
        sch = VGroup(op, dac, w_dac, w_plus, hyst, w_out, pa0l, r, rl, nd, w_nd, cap, capl, g, tim, w_tim, tisel)
        self.play(LaggedStart(*[FadeIn(m) for m in sch], lag_ratio=0.05), run_time=2.0)

        # ---------- waveform model ----------
        VH, VL, VDD = 1.685, 1.615, 3.3
        tau = 1.0
        tc = tau * np.log((VDD - VL) / (VDD - VH))
        td = tau * np.log(VH / VL)
        P = tc + td

        def vcap(t):
            ph = t % P
            if ph < tc:
                return VDD - (VDD - VL) * np.exp(-ph / tau)
            return VH * np.exp(-(ph - tc) / tau)

        def out(t):
            return VDD if (t % P) < tc else 0.0

        nper = 4
        span = nper * P
        ax1 = Axes(x_range=[0, span, P], y_range=[1.58, 1.72, 0.035], x_length=6.4, y_length=2.2,
                   axis_config=dict(color=MUTED, stroke_width=2, include_ticks=False), tips=False).move_to([3.45, 1.05, 0])
        ax2 = Axes(x_range=[0, span, P], y_range=[-0.3, 3.6, 3.3], x_length=6.4, y_length=1.3,
                   axis_config=dict(color=MUTED, stroke_width=2, include_ticks=False), tips=False).move_to([3.45, -1.25, 0])
        band = Rectangle(width=6.4, height=ax1.c2p(0, VH)[1] - ax1.c2p(0, VL)[1], fill_color=C_OSC, fill_opacity=0.12, stroke_width=0).move_to(ax1.c2p(span / 2, 1.65))
        lh = DashedLine(ax1.c2p(0, VH), ax1.c2p(span, VH), color=C_OSC, stroke_width=2)
        ll = DashedLine(ax1.c2p(0, VL), ax1.c2p(span, VL), color=C_OSC, stroke_width=2)
        lhl = mono("1.685 V", 15, C_OSC).next_to(lh, LEFT, buff=0.1)
        lll = mono("1.615 V", 15, C_OSC).next_to(ll, LEFT, buff=0.1)
        t1 = txt("V_CAP", 16, MUTED).next_to(ax1, UP, buff=0.1).align_to(ax1, LEFT)
        t2 = txt("COMP1 out (PA0)", 16, MUTED).next_to(ax2, UP, buff=0.1).align_to(ax2, LEFT)
        self.play(Create(ax1), Create(ax2), FadeIn(band), Create(lh), Create(ll), FadeIn(lhl), FadeIn(lll), FadeIn(t1), FadeIn(t2), run_time=1.2)

        tt = ValueTracker(1e-3)
        tr1 = always_redraw(lambda: ax1.plot(vcap, x_range=[0, tt.get_value(), P / 120], color=C_OSC, stroke_width=4, use_smoothing=False))
        tr2 = always_redraw(lambda: ax2.plot(out, x_range=[0, tt.get_value(), P / 400], color=INK, stroke_width=3, use_smoothing=False))
        flow = FlowDots(VMobject().set_points_as_corners([outp, pa0, [pa0[0], vnode[1], 0], vnode, vnode + DOWN * 0.45]), n=6, color=C_OSC, speed=0.7)
        self.add(tr1, tr2, flow)

        # capture ticks at rising edges (t = k*P)
        ticks = VGroup()
        stamps = [0, 3402, 6805, 10207]
        for k in range(nper):
            x = k * P
            tk = Line(ax2.c2p(x, -0.3), ax2.c2p(x, 3.6), color=C_OSC, stroke_width=2)
            lab = mono(f"{stamps[k]}", 14, C_OSC).next_to(tk, DOWN, buff=0.05)
            ticks.add(VGroup(tk, lab))
        self.play(tt.animate.set_value(span * 0.999), run_time=6.0, rate_func=linear)
        self.play(LaggedStart(*[FadeIn(t) for t in ticks], lag_ratio=0.25), run_time=1.4)
        pbrace = BraceBetweenPoints(ax2.c2p(P, -0.6), ax2.c2p(2 * P, -0.6), direction=DOWN, color=INK)
        pl = mono("T = Δticks × 5.88 ns   (50 periods averaged)", 17).next_to(pbrace, DOWN, buff=0.1)
        self.play(GrowFromCenter(pbrace), FadeIn(pl), run_time=1.0)

        eq = VGroup(
            txt("T = K · R · C + T0", 30, INK, weight=BOLD),
            txt("K = 2 · ln(1.685 / 1.615) ≈ 0.085   ·   T0 = loop latency, tared per range", 19, MUTED),
        ).arrange(DOWN, buff=0.12).to_edge(DOWN, buff=0.3)
        self.play(Write(eq[0]), FadeIn(eq[1]), run_time=1.4)
        self.wait(3)
        self.remove(flow)
