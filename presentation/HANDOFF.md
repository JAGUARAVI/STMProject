# Handoff: ESW end-evaluation presentation (Team 51, Praise Claude)

Paste this into a new Claude chat to continue.

## Project
ESWCap: an STM32G474 R/C meter. Four methods (RC-step ADC fit, COMP1 relaxation oscillator, 4-wire Kelvin, TIA with 10 MΩ feedback),
0–20 V DUT bias, fusion with a confidence value, USB CDC `@@EVT` JSON → dashboard.py → SQLite. KiCad Rev C.1 PCB, breadboard build.
Repos: github.com/ESW-M26/esw-m26-51_praise_claude (main) and github.com/JAGUARAVI/STMProject, branch `claude/compassionate-cannon-6xmmyu`,
folder `presentation/` (all deliverables below).

## Done
- `ESWCap_End_Eval_Team51.pptx`: 36 slides (22 visible, fits 10 min; 14 hidden backup), 11 embedded Manim animations, speaker notes
- `SCRIPT.md`: 10-min live talk (4 speakers, timed lines, demo voice-over, Q&A bank)
- `video/ESWCap_demo.mp4` (2:49), embedded on slide 29
- `video/ESWCap_submission.mp4`: 8:42 rough cut of the submission video, with 10 camera shots as placeholder cards
- `SUBMISSION_SCRIPT.md`: shot-by-shot submission video script, generated from `video/submission_shots.json`
- `data/DATA_TEMPLATE.md`: bench measurement plan, CSV formats, what realistic data looks like
- Synthetic data (`data/gen_synthetic.py`) in the dashboard's export format. Plots are tagged "representative data".
  It must be replaced by real bench logs via `data/from_dashboard.py` → `data/real/`.

## Open items
1. Check the course announcements (courses.iiit.ac.in → ESW → end evaluation): required slide headings, slide/video limits,
   file names, submission format. Paste them in.
2. Gaps against the course end-eval template found in the first draft: add **Deployment** (location, duration, evidence),
   **Data Collection** (fields, sampling, sample data), **3D enclosure / mechanical**, and say "SQLite database" explicitly.
3. User request: keep the animations, remove unnecessary info (trim to what the brief asks for).
4. Film camera shots A1, A4, B2, C3, C10, D2, D7, E6, G3, H4; re-record dashboard footage on the real board; replace the synthetic data; fix the ⟨update⟩ lines.
5. Presentation file name likely `51_Praise_Claude_End_Evaluation.pdf` in `Presentation/` (from the repo README); videos as public links in `Demos/`.
6. Security: an SSH private key was pasted into the earlier chat. Rotate it.
