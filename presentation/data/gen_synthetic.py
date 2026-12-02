"""SYNTHETIC per-reading logs in the dashboard's exact export format, and the
summary tables the plots read, computed from those logs.

This is a dress rehearsal of the real pipeline:

    synthetic_dashboard/*.csv  --(from_dashboard.py, unchanged)-->  mock_*.csv  -->  plots

so when the bench logs arrive, the same converter turns them into data/real/*.csv.
The logs model the physics and the bench, not a perfect instrument:
  * per-part systematic error (residual stray, K/R calibration residual,
    DC-vs-1 kHz for electrolytics, thermal EMF, op-amp bias current)
  * per-reading noise that scales with the region (see DATA_TEMPLATE.md)
  * dielectric soak after pre-charge on electrolytics (reading creeps up)
  * a hand-near-the-DUT disturbance on the 22 pF run and during the 20-min log
  * ~3 % invalid cycles (dashboard exports them with valid=0, empty value)
  * slow settling drift on 1 GΩ (surface leakage / dielectric absorption)
  * jittered reporting interval, quality and spread that vary per cycle

Every output file name starts with mock_ or lives in synthetic_dashboard/, and the
plots tag them "representative data". Replace with bench logs before submitting.

    python3 data/gen_synthetic.py
"""
import csv
import importlib.util
import json
import math
import pathlib
import re
import shutil
import sys
import tempfile

import numpy as np

D = pathlib.Path(__file__).resolve().parent
LOGS = D / "synthetic_dashboard"
rng = np.random.default_rng(2026_12_03)
T_START = 1796280000.0  # 2026-12-03 ~10:40 IST, bench session start
HDR = ["id", "host_ts", "host_time_iso", "dev_ms", "mode", "valid", "value", "unit", "quality", "spread",
       "method", "detail", "flags"]

spec = importlib.util.spec_from_file_location("fd", D / "from_dashboard.py")
fd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fd)


def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", s.replace("µ", "u").replace("Ω", "ohm")).strip("_")


class Clock:
    def __init__(self):
        self.t = T_START
        self.dev = 12_000

    def step(self, mean=1.0):
        dt = mean + abs(rng.normal(0, 0.04))
        self.t += dt
        self.dev += int(dt * 1000)
        return self.t, self.dev

    def gap(self, s):  # changing parts, typing commands
        self.t += s
        self.dev += int(s * 1000)


CLK = Clock()


def iso(t):  # the dashboard writes local time; the bench is in IST
    import datetime as dt
    return dt.datetime.fromtimestamp(t, dt.timezone(dt.timedelta(hours=5, minutes=30))).strftime("%Y-%m-%dT%H:%M:%S")


def write_log(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HDR)
        for i, r in enumerate(rows, 1):
            w.writerow([i] + r)


# ------------------------------------------------------------- capacitance --
def c_reading(c, region, bump=0.0, invalid_p=0.03):
    t, dev = CLK.step()
    if rng.random() < invalid_p:
        det = {"n_adc": 0, "n_osc": 0, "raw": 5, "adc": None, "osc": None, "mismatch": False,
               "mismatch_ratio": None, "weight": 0}
        return [f"{t:.3f}", iso(t), dev, "C", 0, "", "F", "0.0", f"{abs(rng.normal(0.012, 0.004)):.6g}",
                "fusion", json.dumps(det, separators=(",", ":")), ""]
    sd_rel = {"osc": 0.0022, "fused": 0.0009, "adc": 0.0006, "elec": 0.0014}[region]
    sd_abs = 0.035e-12 if region == "osc" else 0.0
    val = c * (1 + bump + rng.normal(0, sd_rel)) + rng.normal(0, sd_abs)
    n_adc = 0 if region == "osc" else int(rng.choice([2, 2, 3]))
    n_osc = 0 if region in ("adc", "elec") else int(rng.choice([2, 3, 3]))
    if n_adc and n_osc:   # fused region: the two method estimates straddle the fused value
        adc, osc = val * (1 + rng.normal(-0.0008, 0.0010)), val * (1 + rng.normal(0.0010, 0.0013))
    else:                 # single-method region: the fused value IS that method's estimate
        adc, osc = (val if n_adc else None), (val if n_osc else None)
    ratio = adc / osc if (adc and osc) else None
    q = float(np.clip(rng.normal({"osc": 0.86, "fused": 0.91, "adc": 0.93, "elec": 0.88}[region], 0.03), 0.55, 0.99))
    spread = abs(rng.normal(0, sd_rel * 2.5)) + sd_rel
    det = {"n_adc": n_adc, "n_osc": n_osc, "raw": n_adc + n_osc + int(rng.integers(0, 2)),
           "adc": float(f"{adc:.9g}") if adc else None, "osc": float(f"{osc:.9g}") if osc else None,
           "mismatch": bool(ratio and abs(ratio - 1) > 0.5), "mismatch_ratio": round(ratio, 6) if ratio else None,
           "weight": round(q * (n_adc + n_osc) * 0.9, 3)}
    return [f"{t:.3f}", iso(t), dev, "C", 1, f"{val:.9g}", "F", f"{q:.2f}", f"{spread:.6g}", "fusion",
            json.dumps(det, separators=(",", ":")), ""]


C_PARTS = [  # label, LCR ref (F), region, systematic rel error, systematic abs error (F)
    ("10 pF C0G", 10.08e-12, "osc", -0.004, -0.10e-12),
    ("22 pF C0G", 21.86e-12, "osc", 0.002, 0.06e-12),
    ("100 pF C0G", 99.40e-12, "osc", -0.0021, 0.0),
    ("470 pF C0G", 468.1e-12, "osc", 0.0036, 0.0),
    ("1 nF C0G", 1.003e-9, "fused", -0.0019, 0.0),
    ("3 × 4.7 nF", 1.567e-9, "fused", 0.021, 0.0),      # ESP32-era baseline: 1.6 nF vs 1.567 nF
    ("10 nF film", 9.93e-9, "fused", 0.0043, 0.0),
    ("100 nF film", 101.2e-9, "adc", -0.0031, 0.0),
    ("1 µF film", 0.9962e-6, "adc", 0.0007, 0.0),
    ("10 µF elec.", 10.41e-6, "elec", 0.029, 0.0),     # DC step vs 1 kHz LCR
    ("100 µF elec.", 96.8e-6, "elec", 0.047, 0.0),
    ("470 µF elec.", 452.0e-6, "elec", 0.071, 0.0),    # + C_block inversion sensitivity
]


def gen_c_validation():
    out = []
    for label, ref, region, rel, ab in C_PARTS:
        c = ref * (1 + rel) + ab
        rows = []
        for k in range(34):
            bump = 0.0
            if region == "elec":
                bump = -0.006 * math.exp(-k / 6)                    # dielectric soak, creeps up
            if label == "22 pF C0G" and 14 <= k <= 16:
                bump = 0.4e-12 / c                                  # hand near the leads
            rows.append(c_reading(c, region, bump))
        p = LOGS / "validation_c" / f"{slug(label)}.csv"
        write_log(p, rows)
        out.append((label, ref, p))
        CLK.gap(rng.uniform(40, 90))
    return out


# ------------------------------------------------------------- resistance --
RSENSE = [98.9, 993.6, 98.6e3, 4.7e6]


def r_reading(r, method):
    t, dev = CLK.step(0.62)
    if method == "kelvin":
        e = next(i for i, rs in enumerate(RSENSE) if r * 0.405 / rs < 1.9)
        i_a = 0.405 / RSENSE[e]
        vb = 405.0 + rng.normal(0, 0.25)
        vn = vb + r * i_a * 1e3
        det = {"element": e, "vn": round(vn, 3), "vb": round(vb, 3), "vtia": None, "i": round(i_a * 1e6, 5)}
        q = float(np.clip(rng.normal(0.93, 0.02), 0.6, 0.99))
    else:
        vsl, vfh = 1650.0 + rng.normal(0, 0.2), 2702.0 + rng.normal(0, 0.3)
        vtia = vsl - (vfh - vsl) * 10e6 / r
        det = {"element": -1, "vn": round(vfh, 3), "vb": round(vsl, 3), "vtia": round(vtia, 3),
               "i": round((vfh - vsl) / r * 1e3, 6)}
        q = float(np.clip(rng.normal(0.86 if r < 5e8 else 0.74, 0.03), 0.5, 0.97))
    return [f"{t:.3f}", iso(t), dev, "R", 1, f"{r:.9g}", "ohm", f"{q:.2f}", "", method,
            json.dumps(det, separators=(",", ":")), ""]


R_PARTS = [  # label, DMM ref, method, systematic rel, abs offset (Ω), reading noise rel
    ("0.1 Ω shunt", 0.1003, "kelvin", 0.0, 0.0021, 0.0035),   # thermal EMF ~ 8.6 µV / 4.1 mA
    ("1 Ω", 0.9987, "kelvin", 0.0012, 0.0011, 0.0009),
    ("10 Ω", 10.012, "kelvin", 0.0019, 0.0, 0.0004),
    ("100 Ω", 99.93, "kelvin", -0.0009, 0.0, 0.0002),
    ("1 kΩ", 1000.4, "kelvin", 0.0004, 0.0, 0.0002),
    ("10 kΩ", 9991.0, "kelvin", -0.0007, 0.0, 0.0002),
    ("100 kΩ", 100.08e3, "kelvin", 0.0013, 0.0, 0.0003),
    ("1 MΩ", 0.9978e6, "kelvin", 0.0009, 0.0, 0.0004),
    ("4.7 MΩ", 4.712e6, "kelvin", 0.0026, 0.0, 0.0009),
    ("22 MΩ", 21.93e6, "tia", -0.0004, 0.0, 0.0011),
    ("100 MΩ", 100.6e6, "tia", 0.0034, 0.0, 0.0018),
    ("470 MΩ", 466.0e6, "tia", 0.0058, 0.0, 0.0036),
    ("1 GΩ", 1.012e9, "tia", 0.0117, 0.0, 0.0055),
]


def gen_r_validation():
    out = []
    for label, ref, method, rel, ab, sd in R_PARTS:
        rows = []
        for k in range(32):
            drift = -0.004 * (1 - math.exp(-k / 10)) if ref > 5e8 else 0.0   # settling on 1 GΩ
            r = ref * (1 + rel + drift + rng.normal(0, sd)) + ab
            rows.append(r_reading(r, method))
        p = LOGS / "validation_r" / f"{slug(label)}.csv"
        write_log(p, rows)
        out.append((label, ref, p))
        CLK.gap(rng.uniform(30, 70))
    return out


# --------------------------------------------------------------- C(V) bias --
BIAS_PARTS = {
    "1 µF film 63 V": lambda v: 0.9969e-6 * (1 - 0.0007 * v / 20),
    "100 nF C0G 50 V": lambda v: 100.1e-9 * (1 - 0.0003 * v / 20),
    "1 µF X7R 0805 25 V": lambda v: 1.024e-6 * (1 - 0.62 * (v / 25) ** 1.6 / (1 + 0.25 * (v / 25) ** 1.6)),
    "1 µF X5R 0603 25 V": lambda v: 0.981e-6 * (1 - 0.80 * (v / 25) ** 1.25 / (1 + 0.1 * (v / 25) ** 1.25)),
}


def gen_bias():
    out = []
    for name, f in BIAS_PARTS.items():
        for v in range(0, 21, 2):
            # bench supply setting error and a little hysteresis on class-II parts
            c = f(max(0.0, v + rng.normal(0, 0.05))) * (1 + (0.004 if ("X" in name and v > 0) else 0))
            rows = [c_reading(c, "adc", invalid_p=0.02) for _ in range(10)]
            p = LOGS / "bias" / f"{slug(name)}_{v:02d}V.csv"
            write_log(p, rows)
            out.append((name, v, p))
            CLK.gap(rng.uniform(8, 15))
    return out


# ------------------------------------------------------------ 20 min log ---
def gen_stream():
    rows, temps = [], []
    c0 = 101.2e-9 * (1 - 0.0031)
    t_first = CLK.t
    while CLK.t - t_first < 1200:
        tt = CLK.t - t_first
        temp = 24.1 + 1.3 * (1 - math.exp(-tt / 420)) + 0.12 * math.sin(tt / 95)
        bump = 0.0025 * math.exp(-((tt - 735) / 9) ** 2)            # someone leaned over the bench
        c = c0 * (1 - 150e-6 * (temp - 24.1)) * (1 + bump)
        rows.append(c_reading(c, "adc", invalid_p=0.015))
        temps.append([f"{tt:.1f}", f"{temp + rng.normal(0, 0.03):.2f}"])
    p = LOGS / "stream_100nF_film_20min.csv"
    write_log(p, rows)
    with open(LOGS / "stream_board_temp.csv", "w", newline="") as f:
        csv.writer(f).writerows([["t_s", "temp_C"]] + temps)
    return p, LOGS / "stream_board_temp.csv"


def run_converter(args):
    sys.argv = ["from_dashboard.py"] + [str(a) for a in args]
    fd.main()


def main():
    if LOGS.exists():
        shutil.rmtree(LOGS)
    cval = gen_c_validation()
    rval = gen_r_validation()
    bias = gen_bias()
    stream, temps = gen_stream()

    tmp = pathlib.Path(tempfile.mkdtemp())
    fd.REAL = tmp
    for label, ref, p in cval:
        run_converter(["validation", "--kind", "c", "--part", label, "--ref", ref, p])
    for label, ref, p in rval:
        run_converter(["validation", "--kind", "r", "--part", label, "--ref", ref, p])
    for name, v, p in bias:
        run_converter(["bias", "--part", name, "--vbias", v, p])
    run_converter(["stream", stream, "--temp", temps])
    for name in ["validation_c", "validation_r", "bias_sweep", "stream_100n"]:
        shutil.copy(tmp / f"{name}.csv", D / f"mock_{name}.csv")
    print("mock_validation_c/r, mock_bias_sweep, mock_stream_100n rebuilt from synthetic_dashboard/ logs")


if __name__ == "__main__":
    main()
