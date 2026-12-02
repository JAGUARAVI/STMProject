# End-evaluation presentation (Team 51 · Praise Claude)

| File | What it is |
| --- | --- |
| `ESWCap_End_Eval_Team51.pptx` | The deck (35 slides, 11 embedded Manim animations, speaker notes on every slide) |
| `ESWCap_End_Eval_Team51_preview.pdf` | Static preview rendered with LibreOffice (videos show as poster frames) |
| `video/ESWCap_demo.mp4` | 2:49 demo video (silent; narrate live from SCRIPT.md), embedded on slide 29 |
| `SCRIPT.md` | 10-minute talk: speaker split, timings, every line, demo voice-over, Q&A bank, checklist |
| `data/DATA_TEMPLATE.md` | Bench measurement plan, CSV formats, what real data should look like |
| `data/from_dashboard.py` | Converts dashboard CSV/SQLite exports into `data/real/*.csv` for the plots |

## How it is built

```
sims/run_sims.py        ngspice netlists of the Rev C.1 front end  -> data/sim_*.csv
ltspice/                the team's LTspice model (Draft1.asc + .raw, vendor libs) + read_raw.py
data/gen_mock.py        REPRESENTATIVE bench data (same columns as the real export) -> data/mock_*.csv
plots/make_plots.py     all figures -> figs/*.png
manim/scenes_*.py       11 animations -> media/<Scene>.mp4 + poster .png   (manim/render.sh)
deck/build_deck.js      pptxgenjs deck -> ESWCap_End_Eval_Team51.pptx (backup slides are hidden)
video/record_dashboard.js  scripted Playwright screen recording of dashboard.py (real board or sim_device.py)
video/build_video.py    assembles the demo: Manim clips + hardware stills + dashboard capture + captions
assets/                 dashboard screenshots (real dashboard.py + sim_device.py), KiCad/PCB/breadboard renders
```

## Replacing the mock data with bench logs

Plots marked *"representative data · bench logs pending"* come from `data/gen_mock.py`.
Put the real CSV in `data/real/` with the same columns and the name without the `mock_` prefix
(e.g. `data/real/validation_c.csv`), then re-run `plots/make_plots.py` and `deck/build_deck.js`.
The tag disappears automatically. Also update the numbers quoted in the text of slides 30–31.

```bash
python3 sims/run_sims.py            # needs ngspice
python3 plots/make_plots.py         # matplotlib, numpy
NODE_PATH=<dir with pptxgenjs> node deck/build_deck.js
```
