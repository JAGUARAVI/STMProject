# Bench data: what to measure, what it should look like

This is the template for the real measurements that replace the representative
(mock) data in the deck. There are three parts:

1. **Measurement plan.** Which parts, how many readings, and in what order.
2. **File formats.** One CSV per plot. Empty templates are in `data/templates/`, and the mock versions with realistic values are `data/mock_*.csv`.
3. **What real data looks like.** Expected ranges, normal scatter, and red flags.

Workflow: run the dashboard → **Download CSV** → `data/from_dashboard.py` writes
`data/real/*.csv` → `python3 plots/make_plots.py` → `node deck/build_deck.js`.
Any plot that has a `data/real/` file loses its *"representative data"* tag automatically.

---

## 1. Measurement plan (about 2.5 hours on the bench)

### Before anything: calibrate (15 min)

Run these console commands in this order, and keep the console log:

| Step | Command | What to connect |
| --- | --- | --- |
| 1 | `zeroall` | Nothing in the socket (open), leads in their final position |
| 2 | `cal1` / `cal2` | 100 pF and 1 nF C0G 1 % parts (measure them on the LCR meter first) |
| 3 | `adccal` | 100 nF and 1 µF film |
| 4 | `boardset` / `cblock` / `rbias` | Values from the LCR/DMM for C_BLOCK, R12 and the four range resistors |
| 5 | `rcal` | 100 Ω, 10 kΩ and 1 MΩ 0.1 % parts for Kelvin; 100 MΩ for TIA |

`cal?`, `adccal?` and `rcal?` must then show **calibrated** for every range.
Take a screenshot of the dashboard's *Ranges and calibration* table. It replaces the cal slide's table.

### Reference values

Measure every DUT on the lab **LCR meter at 1 kHz** (C) or the **DMM in 4-wire mode** (R) first.
Write the reference value on a sticky note on the part. That number is `--ref`.

### Capacitance validation: 12 parts, 30 readings each (≈ 40 min)

| Part (suggested) | Expected method | Typical error after cal | Notes |
| --- | --- | --- | --- |
| 10 pF C0G | osc | ±1–3 % | Residual stray ±0.2 pF dominates. Keep the leads still |
| 22 pF C0G | osc | ±0.5–1.5 % | |
| 100 pF C0G | osc | ±0.3–1 % | Calibration part: expect very small error |
| 470 pF C0G | osc | ±0.3–1 % | |
| 1 nF C0G | fused | ±0.3 % | Both methods agree here: show the mismatch ratio ≈ 1.00 |
| 3 × 4.7 nF (series) | fused | ±1–2 % | The ESP32 baseline (1.6 nF vs 1.567 nF) |
| 10 nF film | fused | ±0.5 % | |
| 100 nF film | adc | ±0.3 % | |
| 1 µF film | adc | ±0.3 % | |
| 10 µF electrolytic | adc | **+2 … +5 %** | DC step vs 1 kHz LCR: reads HIGH, which is expected |
| 100 µF electrolytic | adc | **+3 … +7 %** | Same effect, larger |
| 470 µF electrolytic | adc | **+5 … +10 %** | Same effect, plus C_BLOCK inversion sensitivity |

For each part: **Clear** → place the part → **Start** → wait for 30 readings → **Stop** → **Download CSV**:

```bash
python3 data/from_dashboard.py validation --kind c --part "100 pF C0G" --ref 99.4e-12 eswcap-readings-*.csv
```

### Resistance validation: 13 parts, 30 readings each (≈ 35 min)

| Part | Method | Typical error | Notes |
| --- | --- | --- | --- |
| 0.1 Ω shunt | kelvin | ±1–3 % | Thermal EMF (~10–20 µV) / 4 mA is about 0.4 mΩ. Let the part settle 30 s |
| 1 Ω, 10 Ω | kelvin | ±0.3 % | Compare 2-wire (DMM) vs ours to show lead cancellation |
| 100 Ω … 1 MΩ | kelvin | ±0.1–0.2 % | Best band: 0.1 % sense resistors |
| 4.7 MΩ | kelvin | ±0.3 % | Top element, 86 nA test current |
| 22 MΩ, 100 MΩ | tia | ±0.3–0.5 % | Overlap region: also log Kelvin at 22 MΩ if the firmware allows `range` lock |
| 470 MΩ | tia | ±0.5–1 % | Breadboard leakage shows up here first |
| 1 GΩ | tia | ±1–3 % | Clean, dry part. Do not touch the board. PCB guard ring matters |

```bash
python3 data/from_dashboard.py validation --kind r --part "1 MΩ" --ref 997.8e3 eswcap-readings-*.csv
```

### C under DC bias: 4 parts × 0, 2, 4 … 20 V (≈ 30 min)

The parts are 1 µF X7R 0805 25 V, 1 µF X5R 0603 25 V, 100 nF C0G 50 V and 1 µF film.
Set the bench supply on J6, press **Precharge** (confirm), take 10 readings, then **Discharge**.

```bash
python3 data/from_dashboard.py bias --part "1 µF X7R 0805 25 V" --vbias 10 eswcap-readings-*.csv
```

### Calibration effect: 6 parts, before vs after (≈ 15 min)

Do this before step 1 above, or after `calclear` + `adccalclear`. Measure 10 pF, 100 pF, 1 nF, 100 nF, 10 µF and 470 µF
with **factory defaults** (`--state uncal`). Then calibrate, and measure the same parts again (`--state cal`).

### Stability: one 100 nF film part for 20 minutes (runs while you do other things)

**Start**, leave it alone, then **Download CSV**. A thermometer log is optional (`t_s,temp_C`).

```bash
python3 data/from_dashboard.py stream eswcap-readings-*.csv [--temp temps.csv]
```

### Latency and one fusion cycle (5 min)

While measuring 10 pF, 1 nF, 100 nF, 10 µF and 470 µF, type `stat` a few times. Then run:

```bash
python3 data/from_dashboard.py latency --ref 100e-9 Code/STM32G474/host/data/eswcap.sqlite3
python3 data/from_dashboard.py cycle   Code/STM32G474/host/data/eswcap.sqlite3      # with a 4.7 nF part in
```

---

## 2. File formats (`data/real/`)

All values are SI units: F, Ω, s, V. Signed percentages keep their `+`.

| File | Columns | One row = | Plot / slide |
| --- | --- | --- | --- |
| `validation_c.csv` | `part,ref_F,meas_F,std_F,n,method,err_pct` | one part (mean of n readings); `method` ∈ osc / adc / fused | Accuracy (slide 31) |
| `validation_r.csv` | `part,ref_ohm,meas_ohm,std_ohm,n,method,err_pct` | one part; `method` ∈ kelvin / tia | Accuracy (slide 31) |
| `bias_sweep.csv` | `part,v_bias,c_F` | one part at one bias | C(V) (slide 11) |
| `cal_effect.csv` | `c_F,err_uncal_pct,err_cal_pct` | one reference part | Calibration (slide 19) |
| `stream_100n.csv` | `t_s,fused_F,adc_F,osc_raw_F,osc_F,confidence_pct,board_temp_C` | one reading; `nan` allowed for temp | Stability (slide 32) |
| `latency.csv` | `c_F,cycle_ms` | one part | Latency (slide 32) |
| `cycle_4n7.csv` | `range,method,value_F,quality` | one sample inside one fused reading | Fusion (slide 18) |

---

## 3. What realistic data looks like

**Scatter (σ of 30 readings, relative):**

| Region | Normal σ | Red flag |
| --- | --- | --- |
| 10–100 pF (osc) | 0.2–0.5 % (≈ 0.03–0.05 pF) | > 2 %: loose lead or a hand near the DUT |
| 1 nF – 1 µF | 0.05–0.15 % | > 0.5 %: check the ADC fit R² (< 0.999 is bad) |
| electrolytics | 0.1–0.3 %, slow drift upward | Drift > 1 %/min: still soaking from pre-charge |
| 1 Ω – 1 MΩ | 0.02–0.1 % | Bimodal values: relay contact or range hunting |
| 1 GΩ | 0.5–1 % | Steady drift: leakage drying out, or humidity |

**Systematic errors you should expect, and can explain:**

- **Electrolytics read 3–10 % high** against a 1 kHz LCR meter. That's the DC step versus a 1 kHz measurement (dielectric absorption, oxide dispersion). It isn't a bug; say so.
- **10 pF carries a ±0.2–0.3 pF offset.** That's breadboard stray after tare, and it is larger on the breadboard than on the PCB.
- **0.1 Ω reads 1–3 % high.** That's thermal EMF, which the firmware does not cancel with current reversal (future work).
- **1 GΩ reads 0.5–2 % high or low.** That's op-amp bias current plus surface leakage. Compare guard and no-guard if you have both builds.

**Sanity checks before you trust a CSV:**

- Every row has `valid = 1` and quality ≥ 0.5 (the converter already drops invalid rows).
- In the fused region (1–10 nF), `mismatch_ratio` in `detail` is between 0.97 and 1.03.
- `n` is at least 20 for each validation row.
- C(V) at 0 V matches the validation reading of the same part within 1 %.
- The R-mode `flags` column must **not** say `uncal` for the final validation run.

**After the real data is in, update the text** on slides 31 (accuracy bullets) and 32 (σ and latency).
The script lines in `SCRIPT.md` that quote numbers are marked `⟨update⟩`.

---

## 4. The synthetic data set (dress rehearsal of this whole pipeline)

`data/gen_synthetic.py` writes **per-reading logs in the dashboard's exact export format**
(`data/synthetic_dashboard/`), then runs the unchanged `from_dashboard.py` on them to produce
`mock_validation_c/r.csv`, `mock_bias_sweep.csv` and `mock_stream_100n.csv`. Open any log next to a real
export: the columns, the `detail` JSON and the `valid=0` rows are identical. That shows what your files
should look like and proves the converter works before bench day.

| Log | Contents |
| --- | --- |
| `validation_c/*.csv` | 12 parts × 32–34 cycles, ≈3 % invalid cycles, quality 0.55–0.99 |
| `validation_r/*.csv` | 13 parts × 32 readings, Kelvin element / V_N / V_B / current, or TIA voltages |
| `bias/<part>_<V>V.csv` | 4 parts × 11 bias steps × 10 readings |
| `stream_100nF_film_20min.csv` + `stream_board_temp.csv` | 1162 readings over 20 min plus a thermometer log |

What makes it look like a bench and not a textbook (all of it has a physical reason you can explain):

| Feature | Where | Why it happens |
| --- | --- | --- |
| 10 pF reads −1.3 % | validation_c | residual stray after tare |
| 22 pF has 3 readings +0.4 pF | validation_c | someone's hand near the leads |
| electrolytics creep up over the first ~20 readings, then read +2.8 / +4.6 / +7.0 % | validation_c | dielectric soak after pre-charge; DC vs 1 kHz |
| 3 × 4.7 nF reads +2.1 % | validation_c | X7R parts in series; the ESP32-era baseline number |
| 0.1 Ω reads +2.1 % | validation_r | ≈9 µV thermal EMF at 4.1 mA |
| 1 GΩ drifts −0.4 % over the run, ends +0.8 % | validation_r | leakage settling, op-amp bias current |
| the 1–470 MΩ errors grow with R | validation_r | bias current ∝ 1/I_DUT |
| X-class parts show +0.4 % offset when biased | bias | hysteresis after the first pre-charge |
| 0.25 % bump at minute 12 | stream | a person leaning over the bench |
| board warms 1.2 °C, C follows at −150 ppm/K | stream | film tempco |

Regenerate it with `python3 data/gen_synthetic.py` (seeded, so the output is reproducible). **None of this replaces the
measurements.** Plots made from it carry the "representative data" tag until `data/real/` files exist.
