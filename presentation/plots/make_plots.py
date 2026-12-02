"""All static figures for the deck.  python3 plots/make_plots.py  ->  figs/*.png

Data: data/sim_*.csv (ngspice, sims/run_sims.py) and data/mock_*.csv.
If data/real/<name> exists (same columns, without the mock_ prefix being
required) it is used instead and the "representative data" tag disappears.
"""
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import theme as T  # noqa: E402

DATA, FIGS = ROOT / "data", ROOT / "figs"
FIGS.mkdir(exist_ok=True)
COL = T.LIGHT
INK, MUTED, GRID = T.INK_LIGHT, T.MUTED_LIGHT, T.GRID_LIGHT

plt.rcParams.update({
    "font.family": "Inter", "font.size": 13, "axes.titlesize": 15, "axes.titleweight": "semibold",
    "axes.titlelocation": "left", "axes.titlepad": 12, "axes.labelsize": 13, "axes.labelcolor": INK,
    "axes.edgecolor": "#C9CFD9", "axes.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "xtick.color": MUTED, "ytick.color": MUTED,
    "xtick.labelsize": 11.5, "ytick.labelsize": 11.5, "legend.frameon": False, "legend.fontsize": 11.5,
    "lines.linewidth": 2.0, "figure.dpi": 100, "savefig.dpi": 200, "text.color": INK,
    "axes.prop_cycle": matplotlib.cycler(color=[COL["rc"], COL["osc"], COL["kelvin"], COL["tia"], COL["bias"]]),
})


def load(name):
    real = DATA / "real" / name.replace("mock_", "")
    path = real if real.exists() else DATA / name
    with open(path) as f:
        header = f.readline().strip().split(",")
    raw = np.genfromtxt(path, delimiter=",", skip_header=1, dtype=None, encoding="utf-8")
    raw = np.atleast_1d(raw)
    cols = {h: np.array([r[i] for r in raw]) for i, h in enumerate(header)}
    return cols, not real.exists() and name.startswith("mock_")


def sim(name):
    a = np.loadtxt(DATA / f"sim_{name}.csv", delimiter=",", skiprows=1)
    return a


def eng(x, unit, digits=3):
    if x == 0:
        return f"0 {unit}"
    pre = [(1e-15, "f"), (1e-12, "p"), (1e-9, "n"), (1e-6, "µ"), (1e-3, "m"), (1, ""), (1e3, "k"), (1e6, "M"), (1e9, "G")]
    for s, p in reversed(pre):
        if abs(x) >= s * 0.999:
            v = x / s
            txt = f"{v:.{digits}g}"
            return f"{txt} {p}{unit}"
    return f"{x:.2g} {unit}"


def eng_axis(ax, unit, axis="x"):
    f = FuncFormatter(lambda v, _: eng(v, unit, 3))
    (ax.xaxis if axis == "x" else ax.yaxis).set_major_formatter(f)


def tag(fig, mock, sim_src=False):
    if sim_src:
        fig.text(0.995, -0.03, "ngspice simulation · Rev C.1 values", ha="right", va="top", fontsize=9.5, color=MUTED)
    elif mock:
        fig.text(0.995, -0.03, "representative data · bench logs pending", ha="right", va="top", fontsize=9.5,
                 color="#9AA3B2", style="italic")


def save(fig, name):
    fig.savefig(FIGS / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  figs/" + name + ".png")


# ---------------------------------------------------------------- sims ----
def fig_rc_step():
    a = sim("rc_step")
    t = (a[:, 0] - 10e-6) * 1e3
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    labels = ["1 nF", "4.7 nF", "10 nF"]
    shades = ["#93B4F5", "#4F7FEA", "#1D4ED8"]
    for k, (lab, c) in enumerate(zip(labels, shades)):
        v = a[:, k + 1]
        vinf = v[-1]
        i63 = np.argmax(v >= 0.632 * vinf)
        ax.plot(t, v, color=c, lw=2, label=f"{lab}:  τ = {t[i63] * 1e3:.0f} µs  →  C = τ / R")
        ax.plot(t[i63], v[i63], "o", ms=8, color=c, mec="white", mew=2, zorder=5)
        idx = np.linspace(0, np.searchsorted(t, min(5 * t[i63], 4.9)), 18).astype(int)
        ax.plot(t[idx], v[idx], "o", ms=4, color=c, alpha=0.55, zorder=4)
    ax.axhline(0.632 * 3.3, color=MUTED, lw=0.9, ls=(0, (4, 3)))
    ax.text(4.95, 0.632 * 3.3 + 0.06, "63.2 % of V∞", ha="right", fontsize=10.5, color=MUTED)
    ax.set_xlim(-0.1, 5)
    ax.set_ylim(0, 3.5)
    ax.set_xlabel("time after step (ms)")
    ax.set_ylabel("V_CAP (V)")
    ax.legend(loc="lower right")
    ax.set_title("RC step on the 98.6 kΩ range: one exponential per DUT")
    tag(fig, False, True)
    save(fig, "rc_step")


def fig_oscillator():
    w = sim("osc_wave_1n")
    t = (w[:, 0] - w[0, 0]) * 1e6
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8.4, 5.0), sharex=True, gridspec_kw=dict(height_ratios=[1.5, 1]))
    a1.axhspan(1.615, 1.685, color=COL["osc"], alpha=0.13, lw=0)
    a1.plot(t, w[:, 1], color=COL["rc"])
    a1.text(t[-1], 1.69, "  DAC3 threshold ± 35 mV (COMP1 hysteresis)", fontsize=10.5, color=MUTED, ha="right", va="bottom")
    a1.set_ylabel("V_CAP (V)")
    a1.set_ylim(1.595, 1.715)
    a1.set_title("Relaxation oscillator (1 nF on 98.6 kΩ): COMP1 closes the loop, TIM2 times it")
    a2.plot(t, w[:, 2], color=COL["osc"])
    rises = np.where((w[:-1, 2] < 1.65) & (w[1:, 2] >= 1.65))[0]
    for r in rises:
        a2.axvline(t[r], color=INK, lw=0.8, ls=(0, (2, 2)))
    a2.set_title("dotted lines: TIM2 input-capture edges, 5.88 ns resolution, no CPU involved", fontsize=10.5,
                  color=MUTED, weight="normal", pad=6)
    a2.set_ylabel("COMP1 → PA0 (V)")
    a2.set_xlabel("time (µs)")
    a2.set_ylim(-0.3, 3.7)
    tag(fig, False, True)
    save(fig, "osc_wave")

    p = sim("osc_period")
    c, per = p[:, 0], p[:, 1]
    ceq = c + 12e-12
    A = np.column_stack([98.6e3 * ceq, np.ones_like(ceq)])
    K, T0 = np.linalg.lstsq(A, per, rcond=None)[0]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8.4, 5.0), sharex=True, gridspec_kw=dict(height_ratios=[2, 1]))
    cc = np.logspace(-11, -8, 100)
    a1.loglog(cc, K * 98.6e3 * (cc + 12e-12) + T0, color=MUTED, lw=1.4, label=f"fit  T = K·R·C + T0   K = {K:.4f},  T0 = {T0 * 1e9:.0f} ns")
    a1.loglog(c, per, "o", color=COL["osc"], ms=8, mec="white", mew=1.5, label="simulated period")
    a1.set_ylabel("period T")
    eng_axis(a1, "s", "y")
    a1.legend(loc="upper left")
    a1.set_title("Oscillator period is linear in C over three decades")
    res = 100 * (per - (K * 98.6e3 * ceq + T0)) / per
    a2.semilogx(c, res, "o-", color=COL["osc"], ms=6, lw=1.2)
    a2.axhline(0, color=MUTED, lw=0.8)
    a2.set_ylabel("residual (%)")
    a2.set_xlabel("C_DUT")
    eng_axis(a2, "F")
    tag(fig, False, True)
    save(fig, "osc_period")


def fig_bias():
    a = sim("bias_seq")
    t = a[:, 0] * 1e3

    def periods(drv):
        sel = (t > 305) & (t < 329)
        tt, d = t[sel], drv[sel]
        r = np.where((d[:-1] < 1.65) & (d[1:] >= 1.65))[0]
        return np.diff(tt[r]), tt[r]
    (p20, e20), (p0, e0) = periods(a[:, 3]), periods(a[:, 6])

    fig = plt.figure(figsize=(11, 5.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.75, 1], height_ratios=[1.3, 1], hspace=0.35, wspace=0.22)
    a1, a2, a3 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[:, 1])
    a2.sharex(a1)
    phases = [(1, 300, "PRE-CHARGE", "#FDE7EC"), (302, 330, "MEASURE", "#E6EEFD"), (340, 600, "DISCHARGE", "#E5F5F2")]
    for ax in (a1, a2):
        for s0, e0_, lab, col in phases:
            ax.axvspan(s0, e0_, color=col, lw=0, zorder=0)
    for s0, e0_, lab, col in phases:
        a1.text((s0 + e0_) / 2, 26.0, lab, ha="center", fontsize=9.5, weight="semibold")
    a1.plot(t, a[:, 1], color=COL["bias"], label="V_BIAS = 20 V")
    a1.plot(t, a[:, 4], color=MUTED, lw=1.4, label="V_BIAS = 0 V")
    a1.set_ylabel("FH, DUT top (V)")
    a1.set_ylim(-2, 29)
    a1.legend(loc="upper right", fontsize=10, bbox_to_anchor=(1, 0.8))
    a1.set_title("Rev C.1 bias sequence (ngspice)")
    a2.plot(t, a[:, 2], color=COL["rc"])
    for y in (0, 3.3):
        a2.axhline(y, color=COL["kelvin"], lw=0.9, ls=(0, (4, 3)))
    a2.text(5, 3.55, "MCU pin limits 0 / 3.3 V", fontsize=9.5, color=COL["kelvin"])
    a2.annotate("BAV199 holds V_CAP at −1.1 V\nwhile C_block discharges", (345, -1.1), xytext=(420, 0.9),
                fontsize=9.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    a2.set_ylabel("V_CAP, MCU (V)")
    a2.set_ylim(-2.2, 4.6)
    a2.set_xlabel("time (ms)")
    a2.set_xlim(-5, 600)
    # right: oscillation at the MCU pin, both biases, aligned on first edge
    win = 6 * p20.mean()
    for (col, lab, e, k, pp) in [(COL["bias"], "20 V", e20, 2, p20), (MUTED, "0 V", e0, 5, p0)]:
        sel = (t >= e[2]) & (t < e[2] + win)
        a3.plot((t[sel] - e[2]) * 1e3, a[sel, k], color=col, lw=2 if lab == "20 V" else 1.4,
                ls="-" if lab == "20 V" else (0, (3, 2)), label=f"V_BIAS {lab}:  T = {pp.mean() * 1e3:.1f} µs")
    a3.axhspan(1.615, 1.685, color=COL["osc"], alpha=0.12, lw=0)
    a3.set_xlabel("time (µs)")
    a3.set_ylabel("V_CAP (V)")
    a3.set_ylim(1.59, 1.73)
    a3.set_title("Same oscillator, bias on vs off")
    a3.legend(loc="upper left", fontsize=9.5)
    a3.text(0.02, 0.04, f"Δ = {100 * (p20.mean() / p0.mean() - 1):+.2f} %: current through R12 (4.8 MΩ)\nadds to the charge; removed by board cal (R_bias)",
            transform=a3.transAxes, fontsize=9.5, color=INK)
    tag(fig, False, True)
    save(fig, "bias_sequence")
    return p20.mean(), p0.mean()


def fig_kelvin():
    k = sim("kelvin")
    r, rs, r4, r2, vfh, vmux = k[:, 0], k[:, 1], k[:, 3], k[:, 4], k[:, 5], k[:, 6]
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    sel = rs == 98.9
    reg = vmux > 0.33
    m = sel & reg
    ax.loglog(r[m], 100 * np.abs(r2[m] - r[m]) / r[m], "o-", color=COL["bias"], ms=5, label="2-wire (force leads only)")
    e4 = np.maximum(100 * np.abs(r4[m] - r[m]) / r[m], 1e-3)
    ax.loglog(r[m], e4, "o-", color=COL["kelvin"], ms=5, label="4-wire Kelvin (SH/SL sense)")
    ax.set_xlabel("R_DUT")
    eng_axis(ax, "Ω")
    ax.set_ylabel("error from 0.2 Ω leads (%)")
    ax.set_title("Lead resistance drops out with 4-wire sensing")
    ax.annotate("0.4 Ω of leads on a 0.1 Ω part:\n2-wire reads 5× too high", (0.1, 400), xytext=(0.35, 150),
                fontsize=10.5, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 0.12))
    ax.text(1.0, 1.6e-3, "4-wire: below 0.001 % everywhere (simulation floor)", fontsize=10.5, color=COL["kelvin"])
    ax.set_ylim(5e-4, 2e3)
    tag(fig, False, True)
    save(fig, "kelvin_2w4w")

    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    names = {98.9: "R5 98.9 Ω", 993.6: "R6 993.6 Ω", 98.6e3: "R7 98.6 kΩ", 4.7e6: "R8 4.7 MΩ"}
    shades = ["#99E0D6", "#4CBFB0", "#0D9488", "#075E57"]
    for (rsv, name), c in zip(names.items(), shades):
        s = rs == rsv
        okv = vmux[s] > 0.33
        ax.semilogx(r[s], vfh[s], color=c, lw=2, label=name)
        if okv.any() and (~okv).any():
            edge = r[s][np.argmax(~okv & (r[s] > r[s][okv].min()))]
            ax.axvline(edge, color=c, lw=0.8, ls=(0, (3, 3)))
    ax.axhline(2.6, color=COL["bias"], lw=1, ls=(0, (4, 3)))
    ax.text(0.12, 2.5, "compliance limit: loop leaves regulation, autorange steps up", fontsize=10, color=COL["bias"], va="top")
    ax.set_xlabel("R_DUT")
    eng_axis(ax, "Ω")
    ax.set_ylabel("V at FH (V)")
    ax.set_ylim(0, 3.3)
    ax.set_title("Each sense resistor regulates a window of R_DUT; the windows overlap")
    ax.legend(loc="center left", ncol=2, fontsize=10.5, bbox_to_anchor=(0, 0.48), title="sense resistor (U4)", title_fontsize=10)
    tag(fig, False, True)
    save(fig, "kelvin_compliance")


def fig_tia():
    a = sim("tia")
    r = a[:, 0]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.3), gridspec_kw=dict(width_ratios=[1.2, 1]))
    a1.semilogx(r, a[:, 1], color=COL["tia"])
    a1.set_xlabel("R_DUT")
    eng_axis(a1, "Ω")
    a1.set_ylabel("TIA output (V)")
    a1.axhline(1.65, color=MUTED, lw=0.8, ls=(0, (3, 3)))
    a1.text(1.6e7, 1.67, "V_BIAS 1.65 V (virtual ground)", fontsize=10, color=MUTED)
    a1.set_title("V_out = V_BIAS − (V_FH − V_BIAS)·Rf / R_DUT")
    e_g = 100 * (a[:, 2] - r) / r
    e_n = 100 * (a[:, 4] - r) / r
    a2.semilogx(r, e_n, color=COL["bias"], label="no guard (50 GΩ FR4 surface path)")
    a2.semilogx(r, e_g, color=COL["tia"], label="guard ring at V_BIAS")
    a2.set_xlabel("R_DUT")
    eng_axis(a2, "Ω")
    a2.set_ylabel("error (%)")
    a2.set_title("Why the summing node has a guard ring")
    a2.legend(loc="lower left", fontsize=10)
    tag(fig, False, True)
    save(fig, "tia")


def fig_ltspice():
    """The team's own LTspice run (ltspice/Draft1.asc -> Draft1.raw)."""
    sys.path.insert(0, str(ROOT / "ltspice"))
    from read_raw import read_raw
    d = read_raw(ROOT / "ltspice" / "Draft1.raw")
    t = d["time"] * 1e3
    fig, axs = plt.subplots(3, 1, figsize=(10, 6.0), sharex=True, gridspec_kw=dict(height_ratios=[1.5, 1.2, 0.9]))
    spans = [(0.1, 8, "PRE-CHARGE", "#FDE7EC"), (10, 60, "OSCILLATE (EN high)", "#E6EEFD"), (65, 120, "DISCHARGE", "#E5F5F2")]
    for ax in axs:
        for s0, e0, lab, col in spans:
            ax.axvspan(s0, e0, color=col, lw=0, zorder=0)
    for s0, e0, lab, col in spans:
        axs[0].text((s0 + e0) / 2, 24.2, lab, ha="center", fontsize=10, weight="semibold")
    axs[0].plot(t, d["V(n003)"], color=COL["bias"], lw=1.6, label="C_DUT top node (V_BIAS = 20 V)")
    axs[0].set_ylabel("V (V)")
    axs[0].set_ylim(-1, 26)
    axs[0].legend(loc="center right", fontsize=10)
    axs[0].set_title("Team LTspice run (Draft1.asc): 470 nF DUT, 20 V bias, AQY212 SSRs, BAT54S clamp")
    axs[1].plot(t, d["V(pa0)"], color=COL["rc"], lw=1.4, label="PA0 (oscillator node)")
    axs[1].plot(t, d["V(pb0)"], color=COL["osc"], lw=0.8, alpha=0.8, label="PB0 (Schmitt output)")
    axs[1].set_ylabel("V (V)")
    axs[1].set_ylim(-1.2, 4.2)
    axs[1].legend(loc="upper right", fontsize=9.5, ncol=2)
    for k, (nm, lab) in enumerate([("V(pb10)", "PB10 pre-charge"), ("V(en)", "EN oscillator"), ("V(pb8)", "PB8 discharge"), ("V(clamp)", "SSR3 clamp")]):
        axs[2].plot(t, d[nm] / 3.3 * 0.7 + 3 - k, color=[COL["bias"], COL["osc"], COL["kelvin"], MUTED][k], lw=1.6)
        axs[2].text(121, 3.2 - k, lab, fontsize=9.5, va="center")
    axs[2].set_yticks([])
    axs[2].set_ylim(-0.3, 3.9)
    axs[2].set_xlabel("time (ms)")
    axs[2].set_xlim(0, 120)
    fig.text(0.995, -0.03, "LTspice 26.0.2 · team schematic", ha="right", va="top", fontsize=9.5, color=MUTED)
    save(fig, "ltspice_team")
    pb0, sel = d["V(pb0)"], (t > 12) & (t < 58)
    r = np.where((pb0[:-1] < 1.65) & (pb0[1:] >= 1.65) & sel[:-1])[0]
    return np.diff(t[r]).mean()


# ---------------------------------------------------------------- bench ----
def fig_validation():
    for q, unit, fname, title in [("c", "F", "validation_c", "Capacitance vs LCR meter (1 kHz)"),
                                  ("r", "Ω", "validation_r", "Resistance vs 6½-digit DMM (4-wire)")]:
        d, mock = load(f"mock_validation_{q}.csv")
        ref = d["ref_F" if q == "c" else "ref_ohm"].astype(float)
        err = d["err_pct"].astype(float)
        meth = d["method"]
        sd = d["std_F" if q == "c" else "std_ohm"].astype(float) / ref * 100
        fig, ax = plt.subplots(figsize=(8.4, 4.4))
        ax.axhspan(-1, 1, color=COL["kelvin"], alpha=0.08, lw=0)
        ax.axhline(0, color=MUTED, lw=0.8)
        key = {"osc": ("osc", "oscillator"), "adc": ("rc", "RC step"), "fused": ("tia", "fused (both)"),
               "kelvin": ("kelvin", "Kelvin"), "tia": ("tia", "TIA")}
        for m in dict.fromkeys(meth):
            s = meth == m
            ck, lab = key[m]
            col = COL[ck] if m != "fused" else INK
            ax.errorbar(ref[s], err[s], yerr=2 * sd[s], fmt="o", ms=8, color=col, mec="white", mew=1.5,
                        ecolor=col, elinewidth=1.2, capsize=0, label=lab)
        for x, y, p in zip(ref, err, d["part"]):
            ax.annotate(p, (x, y), xytext=(0, 9 if y >= 0 else -16), textcoords="offset points", ha="center",
                        fontsize=8.5, color=MUTED)
        ax.set_xscale("log")
        eng_axis(ax, unit)
        ax.set_ylabel("error (%)  ·  bars = 2σ, n ≥ 30")
        ax.set_title(title)
        lo, hi = min(-2, err.min() - 1.5), max(2, err.max() + 1.5)
        ax.set_ylim(lo, hi)
        ax.legend(loc="upper left", ncol=3)
        tag(fig, mock)
        save(fig, fname)


def fig_stream():
    d, mock = load("mock_stream_100n.csv")
    t = d["t_s"].astype(float) / 60
    f, adc, oraw, temp = (d[k].astype(float) for k in ("fused_F", "adc_F", "osc_raw_F", "board_temp_C"))
    base = np.median(f[:40])
    ppm = lambda x: 1e6 * (x / base - 1)  # noqa: E731
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 5.2), sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1]))
    a1.plot(t, ppm(adc), ".", ms=2.5, color=COL["rc"], alpha=0.45, label="RC-step estimate")
    fin = np.isfinite(oraw)
    good = fin & (np.abs(oraw / f - 1) < 0.2)
    bad = fin & ~good
    if good.any():
        a1.plot(t[good], ppm(oraw[good]), ".", ms=2.5, color=COL["osc"], alpha=0.45, label="oscillator estimate")
    if bad.any():
        a1.plot(t[bad], np.clip(ppm(oraw[bad]), -4500, 4500), "x", ms=7, color=COL["bias"], mew=2,
                label="glitches (clipped), rejected")
    a1.plot(t, ppm(f), color=INK, lw=1.6, label="fused reading")
    lim = max(1500, np.nanpercentile(np.abs(ppm(adc)), 99.5) * 1.6)
    a1.set_ylim(-lim * 1.5, lim)
    a1.set_ylabel("deviation (ppm)")
    hp = (ppm(f) - np.convolve(ppm(f), np.ones(25) / 25, 'same'))[30:-30]
    a1.set_title(f"20-minute log of a 100 nF film capacitor: reading-to-reading σ = {np.std(hp):.0f} ppm")
    a1.legend(loc="lower left", ncol=4, fontsize=9.5, markerscale=3)
    if np.isfinite(temp).any():
        a2.plot(t, temp, color=COL["bias"])
        a2.set_ylabel("board °C")
    else:
        a2.text(0.5, 0.5, "no temperature log", transform=a2.transAxes, ha="center", color=MUTED)
    a2.set_xlabel("time (min)")
    tag(fig, mock)
    save(fig, "stream_100n")


def fig_cycle():
    d, mock = load("mock_cycle_4n7.csv")
    v = d["value_F"].astype(float)
    q = d["quality"].astype(float)
    meth = d["method"]
    rng_ = d["range"]
    med = np.median(v)
    gate = (np.abs(np.log(v / med)) < np.log(1.875)) & (q > 0.3)
    wq = q[gate] ** 2
    fused = np.exp(np.sum(wq * np.log(v[gate])) / wq.sum())
    rel_sd = np.sqrt(np.sum(wq * (np.log(v[gate] / fused)) ** 2) / wq.sum())
    dev = 100 * (v / fused - 1)
    fig, ax = plt.subplots(figsize=(10, 4.0))
    rows = [("1.01 MΩ", "adc"), ("98.6 kΩ", "adc"), ("993.6 Ω", "adc"), ("1.01 MΩ", "osc"), ("98.6 kΩ", "osc")]
    for i, (rn, m) in enumerate(rows):
        s_ = (rng_ == rn) & (meth == m)
        ck = "rc" if m == "adc" else "osc"
        ax.scatter(dev[s_ & gate], np.full((s_ & gate).sum(), i), s=40 + 220 * q[s_ & gate] ** 2, color=COL[ck],
                   edgecolor="white", lw=1.5, zorder=3, alpha=0.9)
        ax.scatter(dev[s_ & ~gate], np.full((s_ & ~gate).sum(), i), s=40 + 220 * q[s_ & ~gate] ** 2, facecolor="none",
                   edgecolor=MUTED, lw=1.5, zorder=3)
    ax.axvspan(100 * (med / 1.875 / fused - 1), 100 * (med * 1.875 / fused - 1), color="#F1F3F7", lw=0, zorder=0)
    ax.axvspan(-100 * rel_sd, 100 * rel_sd, color=INK, alpha=0.10, lw=0, zorder=1)
    ax.axvline(0, color=INK, lw=1.6, zorder=2)
    ax.set_xscale("symlog", linthresh=1, linscale=1.6)
    ax.set_xticks([-50, -10, -1, -0.5, 0, 0.5, 1, 10, 100], ["−50 %", "−10 %", "−1 %", "", "0", "", "+1 %", "+10 %", "+100 %"])
    ax.set_xlim(-60, 160)
    ax.set_yticks(range(len(rows)), [f"{r}  ·  {'RC step' if m == 'adc' else 'oscillator'}" for r, m in rows])
    ax.set_ylim(-0.7, len(rows) - 0.3)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.set_title(f"One reading of a 4.7 nF part → {eng(fused, 'F', 4)} ± {100 * rel_sd:.2f} %  "
                 f"({gate.sum()} of {len(v)} samples kept)")
    ax.text(0.12, 2.0, "rejected (quality 0.18): τ = 4.7 µs on the 993.6 Ω range is ill-conditioned", fontsize=9.5, color=MUTED, va="center")
    ax.text(60, 4.0, "rejected: double-count glitch", fontsize=9.5, color=MUTED, va="center", ha="right")
    ax.set_xlabel("deviation from fused value  ·  marker area = quality  ·  grey = ±87.5 % median gate  ·  dark band = ±1σ")
    tag(fig, mock)
    save(fig, "fusion_cycle")


def fig_cal():
    d, mock = load("mock_cal_effect.csv")
    c = d["c_F"].astype(float)
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    ax.loglog(c, np.abs(d["err_uncal_pct"].astype(float)), "o-", color=MUTED, ms=4, lw=1.3, label="factory defaults (K = 0.085, no tare)")
    ax.loglog(c, np.maximum(np.abs(d["err_cal_pct"].astype(float)), 0.02), "o-", color=COL["kelvin"], ms=4, label="after tare + 2-point K, T0 + board cal")
    ax.axhline(1, color=COL["kelvin"], lw=0.8, ls=(0, (4, 3)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g} %"))
    ax.set_ylabel("|error|")
    ax.set_xlabel("C_DUT")
    eng_axis(ax, "F")
    ax.set_title("Calibration removes stray C, loop latency and C_block error")
    ax.legend(loc="upper right")
    tag(fig, mock)
    save(fig, "calibration_effect")


def fig_bias_sweep():
    d, mock = load("mock_bias_sweep.csv")
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    order = ["1 µF film 63 V", "100 nF C0G 50 V", "1 µF X7R 0805 25 V", "1 µF X5R 0603 25 V"]
    cols = [COL["kelvin"], COL["rc"], COL["osc"], COL["bias"]]
    for name, c in zip(order, cols):
        s = d["part"] == name
        v = d["v_bias"][s].astype(float)
        cv = d["c_F"][s].astype(float)
        y = 100 * cv / cv[0]
        ax.plot(v, y, "o-", color=c, ms=5)
        dy = {"1 µF film 63 V": -2.2, "100 nF C0G 50 V": 2.2}.get(name, 0)
        ax.text(20.3, y[-1] + dy, name, va="center", fontsize=10.5, color=INK)
    ax.set_xlim(0, 28)
    ax.set_xticks(range(0, 21, 5))
    ax.set_xlabel("DC bias on the DUT (V)")
    ax.set_ylabel("C / C(0 V)  (%)")
    ax.set_title("Same nominal 1 µF, very different under bias: class-II ceramics lose up to 60 %")
    tag(fig, mock)
    save(fig, "bias_sweep")


def fig_latency():
    d, mock = load("mock_latency.csv")
    c = d["c_F"].astype(float)
    ms = d["cycle_ms"].astype(float)
    fig, ax = plt.subplots(figsize=(8.4, 4.0))
    ax.loglog(c, ms, "o-", color=COL["rc"], ms=5)
    ax.set_xlabel("C_DUT")
    eng_axis(ax, "F")
    ax.set_ylabel("time per fused reading (ms)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_title("Latency per reading: ~20 ms for pF–µF, set by 5 τ above 100 µF")
    tag(fig, mock)
    save(fig, "latency")


def fig_coverage():
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 3.6), gridspec_kw=dict(hspace=0.9))
    for ax, rows, unit, lim, ttl in [
        (a1, [("osc", "relaxation oscillator", 1e-12, 1e-8), ("rc", "RC step (ADC fit)", 1e-9, 1e-3)], "F", (5e-13, 2e-3),
         "Capacitance: 1 pF → 1 mF  (9 decades)"),
        (a2, [("kelvin", "4-wire Kelvin", 0.1, 2.2e7), ("tia", "TIA (Rf 10 MΩ)", 1.5e7, 1e9)], "Ω", (0.05, 2e9),
         "Resistance: 0.1 Ω → 1 GΩ  (10 decades)")]:
        for i, (k, lab, lo, hi) in enumerate(rows):
            ax.barh(i, np.log10(hi) - np.log10(lo), left=np.log10(lo), height=0.62, color=COL[k])
            if np.log10(hi) - np.log10(lo) > 2.5:
                ax.text(np.log10(lo) + 0.12, i, lab, va="center", color="white", fontsize=11, weight="semibold")
            else:
                ax.text(np.log10(lo) - 0.12, i, lab, va="center", ha="right", color=INK, fontsize=11, weight="semibold")
        ax.set_xlim(np.log10(lim[0]), np.log10(lim[1]))
        ax.set_yticks([])
        ticks = range(int(np.ceil(np.log10(lim[0]))), int(np.floor(np.log10(lim[1]))) + 1)
        ax.set_xticks(list(ticks), [eng(10.0 ** t, unit, 3) for t in ticks])
        ax.set_title(ttl, fontsize=13)
        ax.grid(axis="y", visible=False)
        ax.spines["left"].set_visible(False)
        ax.set_ylim(-0.6, 1.6)
    save(fig, "coverage")


if __name__ == "__main__":
    fig_rc_step()
    fig_oscillator()
    p20, p0 = fig_bias()
    print(f"  oscillator period with 20 V bias {p20 * 1e3:.2f} us, with 0 V {p0 * 1e3:.2f} us")
    print(f"  team LTspice oscillation period {fig_ltspice():.2f} ms")
    fig_kelvin()
    fig_tia()
    fig_validation()
    fig_stream()
    fig_cycle()
    fig_cal()
    fig_bias_sweep()
    fig_latency()
    fig_coverage()
