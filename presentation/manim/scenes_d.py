from common import *

GREY = "#4B5872"


class Pipeline(Scene):
    def construct(self):
        hdr = title_bar("Every reading: PROBE → SWEEP → SCORE → FUSE", "autorange.c + fusion.c · HAL-free, unit-tested on the host")
        self.play(FadeIn(hdr), run_time=0.7)
        names = ["PROBE", "SWEEP", "SCORE", "FUSE"]
        chips = VGroup(*[box(n, w=2.3, h=0.6, color=GREY, size=20) for n in names]).arrange(RIGHT, buff=0.55).move_to([0, 2.05, 0])
        arrows = VGroup(*[Arrow(chips[i].get_right(), chips[i + 1].get_left(), buff=0.06, stroke_width=3, color=MUTED, max_tip_length_to_length_ratio=0.3) for i in range(3)])
        self.play(FadeIn(chips), FadeIn(arrows), run_time=0.8)

        def hl(i, col):
            return chips[i][0].animate.set_stroke(col, 4).set_fill("#1E2B48", 1)

        # log axis 10 nF .. 10 µF  (log10: -8 .. -5)
        ax = NumberLine(x_range=[-8, -5, 1], length=10.5, color=MUTED, include_ticks=True, tick_size=0.08).move_to([0.6, -2.35, 0])
        labs = VGroup(*[txt(s, 16, MUTED).next_to(ax.n2p(v), DOWN, buff=0.15) for v, s in zip([-8, -7, -6, -5], ["10 nF", "100 nF", "1 µF", "10 µF"])])
        axl = txt("capacitance (log)", 15, MUTED).next_to(ax, DOWN, buff=0.5)
        lanes = [("OSC 1 MΩ", C_OSC), ("OSC 100 kΩ", C_OSC), ("ADC 1 MΩ", C_RC), ("ADC 100 kΩ", C_RC), ("ADC 1 kΩ", C_RC), ("ADC 100 Ω", C_RC)]
        lane_y = [0.8 - i * 0.46 for i in range(len(lanes))]
        lane_l = VGroup(*[txt(n, 15, c).move_to([-6.1, y, 0]) for (n, c), y in zip(lanes, lane_y)])
        guides = VGroup(*[DashedLine([ax.n2p(-8)[0], y, 0], [ax.n2p(-5)[0], y, 0], color="#223150", stroke_width=1.5) for y in lane_y])
        self.play(Create(ax), FadeIn(labs), FadeIn(axl), FadeIn(lane_l), FadeIn(guides), run_time=1.0)

        truth = np.log10(470e-9)
        # PROBE
        self.play(hl(0, C_OSC), run_time=0.4)
        pd = Dot([ax.n2p(truth + 0.08)[0], lane_y[1], 0], radius=0.09, color=C_OSC)
        pl = txt("quick oscillator probe ≈ 0.56 µF → predict τ per range", 17, INK).move_to([0.6, 1.55, 0])
        self.play(GrowFromCenter(pd), FadeIn(pl), run_time=0.8)
        win = VGroup(*[SurroundingRectangle(lane_l[i], color=GOOD, buff=0.06, corner_radius=0.05) for i in (0, 1, 3, 4)])
        wl = txt("ranges with τ in the well-conditioned window", 15, GOOD).move_to([0.6, 1.55, 0])
        self.play(Create(win), FadeOut(pl), FadeIn(wl), run_time=0.8)
        self.play(FadeOut(pd), run_time=0.3)

        # SWEEP: samples (lane, log10 value, quality)
        rng = np.random.default_rng(3)
        S = []
        for lane, n, sd, bias, q in [(0, 4, 0.02, 0.0, 0.55), (1, 5, 0.012, 0.0, 0.8), (3, 5, 0.006, 0.0, 0.97), (4, 5, 0.008, -0.002, 0.92)]:
            for k in range(n):
                S.append([lane, truth + bias + rng.normal(0, sd), q + rng.normal(0, 0.03)])
        S.append([4, truth + 0.55, 0.4])   # mis-ranged glitch
        S.append([0, truth - 1.05, 0.3])   # comparator glitch
        S = np.array(S)
        self.play(hl(1, C_RC), FadeOut(wl), run_time=0.4)
        dots = VGroup(*[Dot([ax.n2p(v)[0], lane_y[int(l)], 0], radius=0.07, color=lanes[int(l)][1]) for l, v, q in S])
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in dots], lag_ratio=0.06), run_time=2.2)

        # SCORE: radius by quality
        self.play(hl(2, GOOD), run_time=0.4)
        sl = txt("physics gates: fit R², τ window, signal swing → quality 0–1", 17, INK).move_to([0.6, 1.55, 0])
        self.play(FadeIn(sl), *[d.animate.scale(0.5 + 1.4 * max(q, 0.2)) for d, (l, v, q) in zip(dots, S)], run_time=1.2)

        # FUSE: median gate
        self.play(hl(3, GOOD), FadeOut(sl), run_time=0.4)
        med = np.median(S[:, 1])
        mx = ax.n2p(med)[0]
        lo, hi = ax.n2p(med + np.log10(1 - 0.875))[0], ax.n2p(med + np.log10(1 + 0.875))[0]
        band = Rectangle(width=hi - lo, height=lane_y[0] - lane_y[-1] + 0.5, fill_color=GOOD, fill_opacity=0.10, stroke_color=GOOD, stroke_width=1.5).move_to([(lo + hi) / 2, np.mean(lane_y), 0])
        mline = DashedLine([mx, lane_y[0] + 0.25, 0], [mx, lane_y[-1] - 0.25, 0], color=GOOD, stroke_width=2)
        gl = txt("median gate ±87.5 %", 16, GOOD).next_to(band, UP, buff=0.08)
        self.play(FadeIn(band), Create(mline), FadeIn(gl), run_time=1.0)
        out = [i for i, (l, v, q) in enumerate(S) if not (med + np.log10(0.125) <= v <= med + np.log10(1.875))]
        crosses = VGroup(*[Cross(dots[i], stroke_color=C_BIAS, stroke_width=3, scale_factor=1.4) for i in out])
        self.play(*[dots[i].animate.set_color(GREY) for i in out], Create(crosses), run_time=0.9)
        keep = [i for i in range(len(S)) if i not in out]
        w = np.array([max(S[i, 2], 0.05) for i in keep])
        fused = np.sum(w * S[keep, 1]) / np.sum(w)
        fx = ax.n2p(fused)
        star = Star(n=5, outer_radius=0.2, color=GOOD, fill_opacity=1).move_to([fx[0], -1.92, 0])
        conv = VGroup(*[Line(dots[i].get_center(), star.get_center(), stroke_width=1.2, color=GOOD, stroke_opacity=0.5) for i in keep])
        self.play(Create(conv), GrowFromCenter(star), run_time=1.2)
        sd_rel = 0.004
        eb = Line(ax.n2p(fused - 0.06), ax.n2p(fused + 0.06), color=GOOD, stroke_width=6).move_to([fx[0], -1.92, 0])
        self.play(FadeOut(conv), Create(eb), run_time=0.6)
        res = VGroup(
            txt(f"C = {10 ** fused * 1e9:.1f} nF  ± {sd_rel * 100:.1f} %   ·   confidence 0.97", 24, GOOD, weight=BOLD),
            txt("weighted geometric mean of survivors · ADC/OSC ratio 1.01 < 1.5 → no mismatch alarm", 17, MUTED),
        ).arrange(DOWN, buff=0.1).move_to([0.6, -3.35, 0])
        self.play(FadeOut(axl), FadeIn(res), run_time=0.8)
        self.wait(3)


class Calibration(Scene):
    def construct(self):
        hdr = title_bar("Calibration workflow", "calib.c · three independent sets · one CRC-checked flash record")
        self.play(FadeIn(hdr), run_time=0.7)
        steps = [
            ("1  open tare", "T0 per range\n(probe open)", C_OSC),
            ("2  zero / short", "C0, lead offsets", C_OSC),
            ("3  reference C", "two-point solve\nK, T0 per range", C_OSC),
            ("4  board cal", "C_block, R_bias,\nrange resistors", C_RC),
            ("5  R-mode rcal", "Kelvin / TIA\noffset + gain", C_KEL),
            ("6  save", "flash record\nCRC32, append", GOOD),
        ]
        nodes = VGroup()
        for i, (a, b, c) in enumerate(steps):
            nodes.add(box(a, w=2.55, h=1.15, color=c, sub=b, size=19, sub_size=14))
        nodes[:3].arrange(RIGHT, buff=0.55).move_to([-2.35, 1.25, 0])
        for i, j in ((3, 2), (4, 1), (5, 0)):
            nodes[i].move_to([nodes[j].get_center()[0], -0.55, 0])
        arr = VGroup()
        for i in range(5):
            a, b = nodes[i], nodes[i + 1]
            if i == 2:
                arr.add(Arrow(a.get_bottom(), b.get_top(), buff=0.05, color=MUTED, stroke_width=3, max_tip_length_to_length_ratio=0.25))
            elif i < 2:
                arr.add(Arrow(a.get_right(), b.get_left(), buff=0.05, color=MUTED, stroke_width=3, max_tip_length_to_length_ratio=0.25))
            else:
                arr.add(Arrow(a.get_left(), b.get_right(), buff=0.05, color=MUTED, stroke_width=3, max_tip_length_to_length_ratio=0.25))
        self.play(FadeIn(nodes[0]), run_time=0.5)
        for i in range(5):
            self.play(Create(arr[i]), FadeIn(nodes[i + 1], shift=(RIGHT if i < 2 else DOWN if i == 2 else LEFT) * 0.2), Indicate(nodes[i], color=INK, scale_factor=1.04), run_time=0.75)

        # mini fit graph T vs C_ref
        ax = Axes(x_range=[0, 1.2, 0.5], y_range=[0, 110, 50], x_length=3.4, y_length=2.3,
                  axis_config=dict(color=MUTED, stroke_width=2, include_ticks=False), tips=False).move_to([5.0, 1.0, 0])
        xl = txt("C_ref (nF)", 14, MUTED).next_to(ax.x_axis, DOWN, buff=0.12)
        yl = txt("T (µs)", 14, MUTED).next_to(ax.y_axis, UP, buff=0.08)
        K, R, T0 = 0.085, 1.01e6, 1.9  # µs
        f = lambda c: K * R * c * 1e-3 + T0
        pts = VGroup(*[Dot(ax.c2p(c, f(c)), radius=0.08, color=C_OSC) for c in (0.1, 1.0)])
        line = ax.plot(f, x_range=[0, 1.2], color=GOOD, stroke_width=3)
        lab = VGroup(mono("slope → K = 0.0851", 15, GOOD), mono("intercept → T0 = 1.9 µs", 15, GOOD)).arrange(DOWN, aligned_edge=LEFT, buff=0.06).next_to(ax, DOWN, buff=0.45)
        self.play(Indicate(nodes[2], color=C_OSC), Create(ax), FadeIn(xl), FadeIn(yl), run_time=0.8)
        self.play(LaggedStart(*[GrowFromCenter(p) for p in pts], lag_ratio=0.4), run_time=0.8)
        self.play(Create(line), FadeIn(lab), run_time=1.0)

        # flash pages: append-only records
        fl_t = txt("flash page (append-only)", 16, MUTED).move_to([-3.3, -1.95, 0])
        slots = VGroup(*[Rectangle(width=1.0, height=0.5, stroke_color="#3A4A6A", stroke_width=2) for _ in range(6)]).arrange(RIGHT, buff=0.08).next_to(fl_t, DOWN, buff=0.15)
        old = VGroup()
        for i in range(3):
            r = VGroup(Rectangle(width=1.0, height=0.5, fill_color="#2A3654", fill_opacity=1, stroke_width=0), mono(f"rec {i + 1}", 13, MUTED)).move_to(slots[i])
            r[1].move_to(r[0])
            old.add(r)
        self.play(FadeIn(fl_t), FadeIn(slots), FadeIn(old), run_time=0.7)
        new = VGroup(Rectangle(width=1.0, height=0.5, fill_color=GOOD, fill_opacity=1, stroke_width=0), mono("rec 4", 13, BG))
        new[1].move_to(new[0])
        new.move_to(nodes[5].get_bottom() + DOWN * 0.45)
        self.play(Indicate(nodes[5], color=GOOD), FadeIn(new), run_time=0.5)
        self.play(new.animate.move_to(slots[3]), run_time=0.9)
        self.play(*[o[0].animate.set_fill("#1A2236") for o in old], run_time=0.4)
        boot = VGroup(txt("on boot: newest record with a valid CRC32 wins", 15, INK),
                      txt("torn / corrupt record → previous one is used", 14, MUTED)).arrange(DOWN, aligned_edge=LEFT, buff=0.08).next_to(slots, RIGHT, buff=0.5)
        ba = CurvedArrow(slots[3].get_top() + UP * 0.05, slots[3].get_top() + UP * 0.05 + RIGHT * 0.01, angle=-TAU / 2, color=GOOD)
        self.play(FadeIn(boot), Flash(new, color=GOOD), run_time=1.0)
        cmds = mono("console: cal  calclear  zero  zeroall  boardset  adccal  rcal  stat", 16, MUTED).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(cmds), run_time=0.6)
        self.wait(3)


class IoTPaths(Scene):
    def construct(self):
        hdr = title_bar("One telemetry stream, three deployment paths", "the same @@EVT JSON feeds any back end")
        self.play(FadeIn(hdr), run_time=0.7)
        src = box("STM32G474", w=2.0, h=4.6, color=INK, sub="@@EVT JSON\ncycle · sample\nfuse · res · cal", size=22, sub_size=15).move_to([-5.7, -0.55, 0])
        self.play(FadeIn(src), run_time=0.6)
        lanes = [
            ("A · chosen: research instrument", C_RC, 1.25,
             [("USB CDC", "full-speed"), ("dashboard.py", "laptop · SSE"), ("SQLite", "every reading"), ("CSV / Python", "analysis")]),
            ("B · IoT: remote / fleet logging", C_OSC, -0.55,
             [("ESP32-S3", "UART bridge"), ("MQTT · TLS", "Wi-Fi"), ("InfluxDB", "time series"), ("Grafana", "web · phone")]),
            ("C · standalone bench meter", C_KEL, -2.35,
             [("SPI OLED", "value + conf"), ("buttons", "mode / range"), ("microSD", "CSV log"), ("battery", "no host")]),
        ]
        xs = [-3.0, -0.6, 1.8, 4.2]
        allboxes, paths = [], []
        for title, col, y, items in lanes:
            lt = txt(title, 19, col, weight=BOLD).move_to([0.6, y + 0.82, 0]).align_to(np.array([xs[0] - 1.0, 0, 0]), LEFT)
            bs = VGroup(*[box(a, w=2.0, h=0.78, color=col, sub=b, size=18, sub_size=13).move_to([x, y, 0]) for (a, b), x in zip(items, xs)])
            ws = VGroup(wire([src.get_right()[0], y, 0], bs[0].get_left(), color=col),
                        *[wire(bs[i].get_right(), bs[i + 1].get_left(), color=col) for i in range(3)])
            self.play(FadeIn(lt), LaggedStart(*[FadeIn(b, shift=RIGHT * 0.15) for b in bs], lag_ratio=0.12), Create(ws), run_time=1.3)
            allboxes.append(bs)
            paths.append(VMobject().set_points_as_corners([[src.get_right()[0], y, 0], [xs[-1] + 1.0, y, 0]]))
        chosen = SurroundingRectangle(VGroup(allboxes[0]), color=C_RC, buff=0.13, corner_radius=0.12, stroke_width=4)
        tag = badge("CHOSEN", C_RC, 18).next_to(chosen, UP, buff=0.05).align_to(chosen, RIGHT)
        self.play(Create(chosen), FadeIn(tag), run_time=0.8)
        for rnd in range(3):
            pk = [packet(c, "@@EVT").move_to(p.get_start()) for p, c in zip(paths, [C_RC, C_OSC, C_KEL])]
            self.play(*[MoveAlongPath(k, p) for k, p in zip(pk, paths)], run_time=1.5, rate_func=linear)
            self.remove(*pk)
        why = VGroup(
            txt("Why A: lossless raw curves + full console for calibration research", 18, INK),
            txt("B is a drop-in: same JSON, ~150 lines on an ESP32 we already used for the prototype", 18, C_OSC, weight=BOLD),
        ).arrange(DOWN, buff=0.1).to_edge(DOWN, buff=0.15)
        bg = BackgroundRectangle(why, color=BG, fill_opacity=0.9, buff=0.1)
        self.play(FadeIn(bg), FadeIn(why), run_time=1.0)
        self.wait(3)


class Firmware(Scene):
    def construct(self):
        hdr = title_bar("Firmware architecture", "~13.6 k lines of C · bare-metal cooperative scheduler · STM32Cube HAL only in bsp/")
        self.play(FadeIn(hdr), run_time=0.7)
        X = -1.9
        hw = VGroup(*[box(p, w=1.05, h=0.5, size=14, color="#3A4A6A") for p in ["ADC", "COMP", "DAC", "OPAMP", "TIM", "relays", "flash", "USB"]]).arrange(RIGHT, buff=0.08).move_to([X, -2.75, 0])
        hwl = txt("STM32G474 silicon", 15, MUTED).next_to(hw, DOWN, buff=0.1)
        bsp = box("bsp/", w=9.0, h=0.85, color="#64748B", sub="the only code that touches registers · 6.1 k lines", size=22, sub_size=14).move_to([X, -1.75, 0])
        meas = box("measure/", w=3.2, h=1.35, color=C_RC, sub="rc_fit · osc_calc · fusion\nautorange · rmode_math\nHAL-free · 3.0 k lines", size=21, sub_size=13).move_to([X - 2.95, -0.4, 0])
        cal = box("calib/", w=2.3, h=1.35, color=C_KEL, sub="K, T0, C_block\nR_sense, flash rec", size=21, sub_size=13).move_to([X, -0.4, 0])
        proto = box("proto/", w=2.9, h=1.35, color=C_OSC, sub="@@EVT telemetry\n~30 console cmds", size=21, sub_size=13).move_to([X + 2.95, -0.4, 0])
        app = box("app.c", w=9.0, h=0.85, color=INK, sub="cooperative scheduler: idle → probe → sweep → fuse → report", size=22, sub_size=14).move_to([X, 0.95, 0])
        host = box("host: dashboard.py", w=9.0, h=0.7, color=GOOD, sub="SSE · SQLite · browser UI", size=19, sub_size=13).move_to([X, 2.0, 0])
        self.play(LaggedStart(*[FadeIn(h, shift=UP * 0.2) for h in hw], lag_ratio=0.05), FadeIn(hwl), run_time=1.0)
        for m in (bsp, VGroup(meas, cal, proto), app, host):
            self.play(FadeIn(m, shift=UP * 0.3), run_time=0.7)

        # tests
        tests = ["rc_fit_exact", "rc_fit_biased_hint", "rc_fit_rejects_flat", "cblock_roundtrip", "osc_two_point",
                 "osc_two_point_rejects_close", "osc_accepts_g474_k", "osc_measure_roundtrip", "osc_open_socket",
                 "adc_measure_roundtrip", "adc_measure_fallback", "fusion_gates_outlier", "fusion_method_mismatch",
                 "fusion_log_mean", "cal_adc_two_point", "cal_adc_one_point", "cal_rejects_bad_input", "rmode_kelvin",
                 "rmode_kelvin_rejects", "rmode_tia", "rmode_tia_rejects", "cal_rmode_setters"]
        panel = RoundedRectangle(corner_radius=0.12, width=3.9, height=6.1, fill_color="#0B1220", fill_opacity=1, stroke_color="#2B3442").move_to([4.85, -0.5, 0])
        ph = mono("$ make -C test/host", 16, GOOD).next_to(panel.get_top(), DOWN, buff=0.18).align_to(panel, LEFT).shift(RIGHT * 0.2)
        self.play(FadeIn(panel), FadeIn(ph), Indicate(meas, color=C_RC), run_time=0.8)
        lines = VGroup(*[mono(f"✓ {t}", 12, INK) for t in tests]).arrange(DOWN, aligned_edge=LEFT, buff=0.075).next_to(ph, DOWN, buff=0.15).align_to(ph, LEFT)
        for l in lines:
            l[0].set_color(GOOD)
        self.play(LaggedStart(*[FadeIn(l) for l in lines], lag_ratio=0.25), run_time=3.2)
        done = mono("22 / 22 passed", 17, GOOD).next_to(lines, DOWN, buff=0.15).align_to(ph, LEFT)
        self.play(FadeIn(done), run_time=0.5)
        note = txt("measure/ and calib/ compile unchanged for the MCU and the host", 15, MUTED).next_to(hwl, DOWN, buff=0.12)
        self.play(FadeIn(note), run_time=0.5)
        self.wait(3)
