"""Representative (MOCK) bench data for the deck, until the real logs are in.

Every file written here has the same columns the real export will have, so
make_plots.py does not change when real data replaces it: drop the real CSV in
data/real/<same name>.csv and make_plots.py prefers it.

The error model is physical, not random decoration:
  * small C: residual stray after tare (~0.25 pF breadboard, drifts with
    hand position), comparator jitter, K/T0 calibration residual
  * large electrolytics: the DC step method reads higher than an LCR meter at
    1 kHz (dielectric absorption + frequency dependence of the oxide)
  * C near C_block (1000 uF): series-inversion amplifies C_block tolerance
  * low R: thermal EMF (~15 uV) and contact/relay resistance on the sense path
  * high R: op-amp bias current, surface leakage, Rf tolerance (0.1 %)
"""
import json
import pathlib

import numpy as np

rng = np.random.default_rng(51)
D = pathlib.Path(__file__).resolve().parent


def w(name, header, rows, fmt="%.6g"):
    np.savetxt(D / name, np.array(rows, dtype=object), delimiter=",", header=header,
               comments="", fmt="%s")
    print("wrote", name)


def fmt(x):
    return f"{x:.6g}"


# --- 1. capacitance validation vs LCR meter (1 kHz) -----------------------
C_PARTS = [  # label, LCR reference value (F), part type, method chosen
    ("10 pF C0G", 10.08e-12, "C0G", "osc"),
    ("22 pF C0G", 21.86e-12, "C0G", "osc"),
    ("100 pF C0G", 99.4e-12, "C0G", "osc"),
    ("470 pF C0G", 468.1e-12, "C0G", "osc"),
    ("1 nF C0G", 1.003e-9, "C0G", "fused"),
    ("3 × 4.7 nF", 1.567e-9, "X7R", "fused"),
    ("10 nF film", 9.93e-9, "film", "fused"),
    ("100 nF film", 101.2e-9, "film", "adc"),
    ("1 µF film", 0.9962e-6, "film", "adc"),
    ("10 µF elec.", 10.41e-6, "elec", "adc"),
    ("100 µF elec.", 96.8e-6, "elec", "adc"),
    ("470 µF elec.", 452.0e-6, "elec", "adc"),
]
rows = []
for label, ref, kind, method in C_PARTS:
    abs_err = rng.normal(0.0, 0.22e-12)                 # post-tare stray residual
    rel = rng.normal(0.0, 0.0022)                        # K / R_range calibration residual
    if kind == "elec":
        rel += {10.41e-6: 0.031, 96.8e-6: 0.046, 452.0e-6: 0.072}[ref]  # DC vs 1 kHz
    if ref > 300e-6:
        rel += 0.012                                     # C_block series inversion
    if label == "3 × 4.7 nF":
        rel = 0.021                                      # real ESP32 baseline: 1.6 nF vs 1.567 nF
        abs_err = 0
    meas = ref * (1 + rel) + abs_err
    n = 30
    sd = ref * 0.0009 + 0.03e-12
    rows.append([label, fmt(ref), fmt(meas), fmt(sd), n, method,
                 f"{100 * (meas - ref) / ref:+.2f}"])
w("mock_validation_c.csv", "part,ref_F,meas_F,std_F,n,method,err_pct", rows)

# --- 2. resistance validation vs 6.5-digit DMM (4-wire) -------------------
R_PARTS = [
    ("0.1 Ω shunt", 0.1003, "kelvin"), ("1 Ω", 0.9987, "kelvin"), ("10 Ω", 10.012, "kelvin"),
    ("100 Ω", 99.93, "kelvin"), ("1 kΩ", 1000.4, "kelvin"), ("10 kΩ", 9991.0, "kelvin"),
    ("100 kΩ", 100.08e3, "kelvin"), ("1 MΩ", 0.9978e6, "kelvin"), ("4.7 MΩ", 4.712e6, "kelvin"),
    ("22 MΩ", 21.93e6, "tia"), ("100 MΩ", 100.6e6, "tia"), ("470 MΩ", 466.0e6, "tia"),
    ("1 GΩ", 1.012e9, "tia"),
]
rows = []
for label, ref, method in R_PARTS:
    if method == "kelvin":
        i = 0.405 / (98.9 if ref < 30 else 993.6 if ref < 2.5e3 else 98.6e3 if ref < 300e3 else 4.7e6)
        emf = rng.normal(12e-6, 4e-6)                    # thermal EMF in sense loop
        rel = rng.normal(0, 0.0012)
        meas = ref * (1 + rel) + emf / i
    else:
        ib = 25e-15 + 4e-15 * rng.standard_normal()
        i_dut = 1.05 / ref
        rel = rng.normal(0, 0.0015) + ib / i_dut + (ref / 1e9) * 0.009
        meas = ref * (1 + rel)
    sd = ref * (0.0006 + (0.004 if ref > 4e8 else 0) + (0.003 if ref < 0.5 else 0))
    rows.append([label, fmt(ref), fmt(meas), fmt(sd), 30, method,
                 f"{100 * (meas - ref) / ref:+.2f}"])
w("mock_validation_r.csv", "part,ref_ohm,meas_ohm,std_ohm,n,method,err_pct", rows)

# --- 3. 20-minute stream of a 100 nF film cap (one fused reading / 1.6 s) --
t = np.arange(0, 1200, 1.6)
temp = 24.0 + 1.4 * (1 - np.exp(-t / 400)) + 0.15 * np.sin(t / 90)      # board warm-up
true = 101.2e-9 * (1 - 150e-6 * (temp - 24))                            # film tempco ~ -150 ppm/K
adc = true * (1 + 0.00045 * rng.standard_normal(t.size))
osc = true * (1 + 0.0009 + 0.0008 * rng.standard_normal(t.size))        # small systematic K residual
w_adc, w_osc = 0.8, 0.35
fused = np.exp((w_adc * np.log(adc) + w_osc * np.log(osc)) / (w_adc + w_osc))
conf = 100 * np.clip(0.93 + 0.02 * rng.standard_normal(t.size), 0.7, 0.99)
glitch = rng.choice(t.size, 9, replace=False)
raw_osc = osc.copy()
raw_osc[glitch] *= rng.choice([0.6, 1.7, 2.3], 9)                     # comparator glitches, gated out
rows = [[f"{a:.1f}", fmt(b), fmt(c), fmt(d), fmt(e), f"{f:.1f}", f"{g:.2f}"]
        for a, b, c, d, e, f, g in zip(t, fused, adc, raw_osc, osc, conf, temp)]
w("mock_stream_100n.csv", "t_s,fused_F,adc_F,osc_raw_F,osc_F,confidence_pct,board_temp_C", rows)

# --- 4. one measurement cycle on a 4.7 nF DUT (samples behind one result) --
true = 4.683e-9
samples = []
for rng_name, method, n, rel_sd, bias, q in [
    ("1.01 MΩ", "adc", 4, 0.0012, 0.0004, 0.97),
    ("98.6 kΩ", "adc", 4, 0.0021, -0.0010, 0.92),
    ("1.01 MΩ", "osc", 3, 0.0018, 0.0031, 0.88),
    ("98.6 kΩ", "osc", 3, 0.0030, 0.0042, 0.81),
    ("993.6 Ω", "adc", 2, 0.09, -0.21, 0.18),      # tau 4.7 us: badly conditioned, gated out
]:
    for _ in range(n):
        v = true * (1 + bias + rel_sd * rng.standard_normal())
        samples.append([rng_name, method, fmt(v), f"{q * (1 + 0.03 * rng.standard_normal()):.3f}"])
samples.append(["98.6 kΩ", "osc", fmt(true * 2.04), "0.640"])   # double-count glitch
w("mock_cycle_4n7.csv", "range,method,value_F,quality", samples)

# --- 5. calibration effect: error vs C before / after ---------------------
cs = np.logspace(-11, -3.3, 40)
pre, post = [], []
for c in cs:
    if c < 1e-9:                                              # osc owns sub-nF
        e_pre = (136e-12 - 12e-12) / c * 0.02 + 0.06 + 0.4e-12 / c   # untared T0 + stray + nominal K
        e_pre = 100 * (0.085 / 0.0812 - 1) + 100 * (12.4e-12 / c)
        e_post = 100 * (0.25e-12 / c) * rng.standard_normal() * 0.6 + rng.normal(0, 0.25)
    else:
        e_pre = 100 * (-0.011 + 2.5 * c / 1e-3 * 0.02) + 100 * (c / 1.0e-3) * 1.0   # R tolerance + no C_block inversion
        e_post = rng.normal(0, 0.3) + (3.5 if c > 5e-6 else 0) * (np.log10(c / 5e-6) / 2.3) * 0.25
    pre.append(e_pre)
    post.append(e_post)
w("mock_cal_effect.csv", "c_F,err_uncal_pct,err_cal_pct",
  [[fmt(a), f"{b:.3f}", f"{c:.3f}"] for a, b, c in zip(cs, pre, post)])

# --- 6. capacitance vs DC bias 0..20 V ------------------------------------
vb = np.arange(0, 20.5, 1.0)
parts = {
    "1 µF X7R 0805 25 V": lambda v: 1.02e-6 * (1 - 0.62 * (v / 25) ** 1.6 / (1 + 0.25 * (v / 25) ** 1.6)),
    "1 µF X5R 0603 25 V": lambda v: 0.98e-6 * (1 - 0.80 * (v / 25) ** 1.25 / (1 + 0.1 * (v / 25) ** 1.25)),
    "100 nF C0G 50 V": lambda v: 100.3e-9 * (1 - 0.0002 * v / 20),
    "1 µF film 63 V": lambda v: 0.9962e-6 * (1 - 0.0008 * v / 20),
}
rows = []
for name, f in parts.items():
    for v in vb:
        c = f(v) * (1 + 0.0015 * rng.standard_normal())
        rows.append([name, f"{v:.1f}", fmt(c)])
w("mock_bias_sweep.csv", "part,v_bias,c_F", rows)

# --- 7. cycle time (latency per reading) vs DUT ---------------------------
cs = np.logspace(-11, -3, 33)
rows = []
for c in cs:
    probe = 0.012 + min(50 * 0.085 * 98.6e3 * (c + 12e-12), 0.02)
    tau = min(c * r for r in (1.01e6, 98.6e3, 993.6, 98.9) if c * r < 0.12) if c > 1e-9 else 0
    adc = 2 * 6 * tau + 0.004 if c > 1e-9 else 0
    osc = 50 * 0.085 * 98.6e3 * (c + 12e-12) * 2 if c < 2e-8 else 0
    io = 0.006
    total = (probe + adc + osc + io) * (1 + 0.05 * rng.standard_normal())
    rows.append([fmt(c), f"{1000 * total:.2f}"])
w("mock_latency.csv", "c_F,cycle_ms", rows)

json.dump({"source": "mock", "note": "Representative data generated by gen_mock.py; replace with bench logs."},
          open(D / "SOURCE.json", "w"), indent=1)
