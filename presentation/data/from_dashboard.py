"""Turn dashboard exports into the CSVs the plots read (data/real/*.csv).

The dashboard (Code/STM32G474/host/dashboard.py) exports every reading with
"Download CSV" (columns: id,host_ts,host_time_iso,dev_ms,mode,valid,value,unit,
quality,spread,method,detail,flags) and keeps raw events in SQLite
(host/data/eswcap.sqlite3, table events(t, json)).

One sub-command per plot. Each appends one row (or writes one file) under
data/real/, so you can log part after part and re-run plots/make_plots.py.

  # accuracy table: one part per call (press Clear in the dashboard between parts,
  # or pass --since/--until to cut a time window out of one long export)
  python3 data/from_dashboard.py validation --kind c --part "100 pF C0G" --ref 99.4e-12 readings.csv
  python3 data/from_dashboard.py validation --kind r --part "1 MΩ" --ref 997.8e3 readings.csv

  # C under bias: one call per bias step
  python3 data/from_dashboard.py bias --part "1 µF X7R 0805 25 V" --vbias 10 readings.csv

  # calibration effect: same part measured before (uncal) and after (cal)
  python3 data/from_dashboard.py cal --state uncal --ref 99.4e-12 readings.csv
  python3 data/from_dashboard.py cal --state cal   --ref 99.4e-12 readings.csv

  # long stability log of one part (20 min)            -> stream_100n.csv
  python3 data/from_dashboard.py stream readings.csv [--temp temps.csv]
  # time per reading for one part (firmware stat.cycle_ms) -> latency.csv (appends)
  python3 data/from_dashboard.py latency --ref 100e-9 host/data/eswcap.sqlite3
  # samples behind the latest fused reading             -> cycle_4n7.csv
  python3 data/from_dashboard.py cycle host/data/eswcap.sqlite3
"""
import argparse
import csv
import json
import math
import pathlib
import sqlite3
import statistics as st

REAL = pathlib.Path(__file__).resolve().parent / "real"
REAL.mkdir(exist_ok=True)
RANGE_LABEL = {0: "98.9 Ω", 1: "993.6 Ω", 2: "98.6 kΩ", 3: "1.01 MΩ"}


def readings(path, mode=None, since=None, until=None):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["valid"] not in ("1", "true", "True") or not r["value"]:
                continue
            if mode and r["mode"] != mode:
                continue
            if since and r["host_time_iso"] < since:
                continue
            if until and r["host_time_iso"] > until:
                continue
            r["value"] = float(r["value"])
            r["host_ts"] = float(r["host_ts"])
            r["detail"] = json.loads(r["detail"]) if r.get("detail") else {}
            rows.append(r)
    if not rows:
        raise SystemExit(f"no valid readings in {path} for that filter")
    return rows


def append(name, header, row):
    p = REAL / name
    new = not p.exists()
    with open(p, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerow(row)
    print(f"{p.name}: {row}")


def method_of(rows, kind):
    if kind == "r":
        return st.mode(r["method"] for r in rows)          # kelvin / tia
    n_adc = sum(r["detail"].get("n_adc", 0) > 0 for r in rows)
    n_osc = sum(r["detail"].get("n_osc", 0) > 0 for r in rows)
    if n_adc and n_osc:
        return "fused"
    return "adc" if n_adc else "osc"


def cmd_validation(a):
    rows = readings(a.csv, "C" if a.kind == "c" else "R", a.since, a.until)
    v = [r["value"] for r in rows]
    mean, sd = st.fmean(v), (st.stdev(v) if len(v) > 1 else 0.0)
    err = 100 * (mean - a.ref) / a.ref
    unit = "F" if a.kind == "c" else "ohm"
    append(f"validation_{a.kind}.csv", ["part", f"ref_{unit}", f"meas_{unit}", f"std_{unit}", "n", "method", "err_pct"],
           [a.part, f"{a.ref:.6g}", f"{mean:.6g}", f"{sd:.4g}", len(v), method_of(rows, a.kind), f"{err:+.2f}"])


def cmd_bias(a):
    rows = readings(a.csv, "C", a.since, a.until)
    append("bias_sweep.csv", ["part", "v_bias", "c_F"], [a.part, f"{a.vbias:.1f}", f"{st.median(r['value'] for r in rows):.6g}"])


def cmd_cal(a):
    rows = readings(a.csv, "C", a.since, a.until)
    mean = st.fmean(r["value"] for r in rows)
    append("cal_runs.csv", ["state", "ref_F", "meas_F"], [a.state, f"{a.ref:.6g}", f"{mean:.6g}"])
    # pivot into cal_effect.csv whenever both states exist for a reference
    runs = list(csv.DictReader(open(REAL / "cal_runs.csv")))
    by = {}
    for r in runs:
        by.setdefault(r["ref_F"], {})[r["state"]] = float(r["meas_F"])
    out = [["c_F", "err_uncal_pct", "err_cal_pct"]]
    for ref, d in sorted(by.items(), key=lambda kv: float(kv[0])):
        if "uncal" in d and "cal" in d:
            c = float(ref)
            out.append([ref, f"{100 * (d['uncal'] - c) / c:.3f}", f"{100 * (d['cal'] - c) / c:.3f}"])
    csv.writer(open(REAL / "cal_effect.csv", "w", newline="")).writerows(out)
    print(f"cal_effect.csv: {len(out) - 1} references with both states")


def cmd_stream(a):
    rows = readings(a.csv, "C", a.since, a.until)
    t0 = rows[0]["host_ts"]
    temps = {}
    if a.temp:  # optional: t_s,temp_C from a thermometer log, matched by nearest second
        for r in csv.DictReader(open(a.temp)):
            temps[round(float(r["t_s"]))] = float(r["temp_C"])
    out = [["t_s", "fused_F", "adc_F", "osc_raw_F", "osc_F", "confidence_pct", "board_temp_C"]]
    for r in rows:
        d, t = r["detail"], r["host_ts"] - t0
        num = lambda k: "nan" if d.get(k) is None else f"{d[k]:.9g}"  # noqa: E731
        out.append([f"{t:.1f}", f"{r['value']:.6g}", num("adc"), num("osc"), num("osc"),
                    f"{100 * float(r['quality']):.1f}", temps.get(round(t), "nan")])
    csv.writer(open(REAL / "stream_100n.csv", "w", newline="")).writerows(out)
    print(f"stream_100n.csv: {len(out) - 1} readings over {(rows[-1]['host_ts'] - t0) / 60:.1f} min")


def cmd_latency(a):
    # cycle_ms from the firmware's own "stat" events (time spent measuring one reading),
    # not the gap between readings (that is the 1 s reporting interval)
    db = sqlite3.connect(a.db)
    q = "select json from events where t='stat'" + (" and host_ts>=?" if a.since_ts else "")
    ms = [json.loads(j)["cycle_ms"] for (j,) in db.execute(q, (a.since_ts,) if a.since_ts else ())]
    ms = [m for m in ms if m and m > 0]
    if not ms:
        raise SystemExit("no stat events with cycle_ms > 0 (send 'stat' while measuring)")
    append("latency.csv", ["c_F", "cycle_ms"], [f"{a.ref:.6g}", f"{st.median(ms[-20:]):.2f}"])


def cmd_cycle(a):
    db = sqlite3.connect(a.db)
    ev = [json.loads(j) for (j,) in db.execute("select json from events where t in ('sample','fuse') order by id")]
    last_fuse = max(i for i, e in enumerate(ev) if e["t"] == "fuse")
    start = max((i for i, e in enumerate(ev[:last_fuse]) if e["t"] == "fuse"), default=-1) + 1
    out = [["range", "method", "value_F", "quality"]]
    for e in ev[start:last_fuse]:
        if e["t"] == "sample" and e.get("valid") and e.get("c") and math.isfinite(e["c"]):
            out.append([RANGE_LABEL.get(e["range"], e.get("label", "")), e["method"], f"{e['c']:.6g}", f"{e['q']:.3f}"])
    csv.writer(open(REAL / "cycle_4n7.csv", "w", newline="")).writerows(out)
    print(f"cycle_4n7.csv: {len(out) - 1} samples")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("csv")
        p.add_argument("--since", help="ISO time, e.g. 2026-12-03T10:15:00")
        p.add_argument("--until")
        return p
    p = common(sub.add_parser("validation")); p.add_argument("--kind", choices=["c", "r"], required=True)
    p.add_argument("--part", required=True); p.add_argument("--ref", type=float, required=True)
    p = common(sub.add_parser("bias")); p.add_argument("--part", required=True); p.add_argument("--vbias", type=float, required=True)
    p = common(sub.add_parser("cal")); p.add_argument("--state", choices=["uncal", "cal"], required=True); p.add_argument("--ref", type=float, required=True)
    p = common(sub.add_parser("stream")); p.add_argument("--temp")
    p = sub.add_parser("latency"); p.add_argument("db"); p.add_argument("--ref", type=float, required=True)
    p.add_argument("--since-ts", type=float, help="unix time: only stat events after this")
    p = sub.add_parser("cycle"); p.add_argument("db")
    a = ap.parse_args()
    {"validation": cmd_validation, "bias": cmd_bias, "cal": cmd_cal, "stream": cmd_stream,
     "latency": cmd_latency, "cycle": cmd_cycle}[a.cmd](a)


if __name__ == "__main__":
    main()
