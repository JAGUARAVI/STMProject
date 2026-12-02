# Submission video: shot-by-shot script

**Runtime 8:42 of the 10:00 limit.** Generated from `video/submission_shots.json` by `video/build_submission.py`. Edit the JSON (narration, durations, order), not this file, then rebuild.

Lines marked ⟨update⟩ quote numbers from the **synthetic** data set (`data/gen_synthetic.py`). Replace them with what the bench shows when you film. The narration has to match the footage.

## Who records what

| Kind | Count | Source |
| --- | --- | --- |
| camera | 10 | you film (phone, 1080p30, landscape): A1, A4, B2, C3, C10, D2, D7, E6, G3, H4 |
| manim | 11 | animations (media/): A2, B1, C1, C2, C8, D1, D3, E1, E3, E5, F1 |
| slide | 11 | deck slides (video/slides/): A3, B3, C11, D8, E7, F2, G1, G2, H1, H2, H3 |
| screen | 9 | screen recordings (scripts in video/): C4, C5, C6, C7, D4, D5, D6, E2, E8 |
| fig | 2 | plots (figs/): C9, E4 |


## 1. Opening

| Time | Shot | Visual | Narration (voice-over) |
| --- | --- | --- | --- |
| 0:00–0:07 | **A1** (7 s, 14 w) | **CAMERA**<br>*caption:* ESWCap · automated R and C measurement | This is ESWCap, measuring a hundred-picofarad capacitor. It picks its own method, every reading. |
| 0:07–0:21 | **A2** (14.7 s, 38 w) | Animation `Intro` | We're Team 51, Praise Claude. One four-wire terminal, four measurement methods, DC bias up to twenty volts, and a confidence attached to every number, from picofarads to millifarads and from a tenth of an ohm to a gigaohm. |
| 0:21–0:41 | **A3** (20 s, 50 w) | Slide 2 | The motivation is gas-sensor characterisation. MQ sensors need resistance and capacitance at their operating bias. A bench LCR meter that does that costs lakhs, and a cheap meter uses one method and fails silently out of range. No single circuit covers ten decades, so we built four, with deliberate overlaps. |
| 0:41–0:47 | **A4** (6 s, 12 w) | **CAMERA**<br>*caption:* Tanush Choda · Avi Gupta · Kishen Narikimilli · Hansika Grover | Tanush, Avi, Kishen and Hansika. Prof. Anshu Sarje, mentor Goutam S. Dhar. |

## 2. System

| Time | Shot | Visual | Narration (voice-over) |
| --- | --- | --- | --- |
| 0:47–1:03 | **B1** (16.1 s, 40 w) | Animation `SystemFlow` | The part sits on a Kelvin terminal. Two relays route it to the capacitance front end, the Kelvin current source, or the transimpedance amplifier. The STM32's own peripherals measure, and every reading streams over USB to our dashboard and database. |
| 1:03–1:21 | **B2** (18 s, 43 w) | **CAMERA**<br>*caption:* Breadboard build · five boards · generated from the KiCad netlist | Here's the build. The STM32 module; the range multiplexer and oscillator buffer; the two mode relays and the solid-state relays for the bias; the Kelvin current source; the transimpedance amplifier with its ten-meg feedback resistor; and the four-wire terminal with the bias input. |
| 1:21–1:37 | **B3** (16 s, 38 w) | Slide 16 | We chose the G474 because its analog is on-die: a comparator with a DAC threshold and timer capture for the oscillator, a timer-triggered ADC with DMA for the step response, and two internal op-amps for the Kelvin loop. |

## 3. Capacitance

| Time | Shot | Visual | Narration (voice-over) |
| --- | --- | --- | --- |
| 1:37–1:56 | **C1** (19.1 s, 48 w) | Animation `RCStep` | From a nanofarad up, we step the part through a known range resistor. The ADC samples the whole charge curve with no CPU in the loop, and Gauss–Newton fits the exponential: tau, R-squared and an uncertainty. C is tau over R, with the series blocking capacitor inverted out. |
| 1:56–2:13 | **C2** (16.7 s, 30 w) | Animation `Oscillator` | Below a nanofarad, COMP1 closes a relaxation oscillator around the part. Seventy millivolts of hysteresis gives K equal to 0.085, and TIM2 captures every edge in hardware at 5.88 nanoseconds. |
| 2:13–2:20 | **C3** (7 s, 9 w) | **CAMERA**<br>*caption:* Reference: LCR meter at 1 kHz | First the reference: the LCR meter reads 99.4 picofarads. ⟨update⟩ |
| 2:20–2:32 | **C4** (11.5 s, 23 w) | Screen rec `dashboard_parts.webm` @ 9.5 s<br>*caption:* 100 pF C0G · oscillator method · fused from 2–3 samples | ESWCap reads within a quarter of a percent using the oscillator only, because the step is too fast to fit at this size. ⟨update⟩ |
| 2:32–2:40 | **C5** (8 s, 8 w) | Screen rec `dashboard_parts.webm` @ 30 s<br>*caption:* 1 µF film · both methods available | A one-microfarad film capacitor: the RC step dominates. |
| 2:40–2:49 | **C6** (9 s, 22 w) | Screen rec `dashboard_parts.webm` @ 48 s<br>*caption:* 100 µF electrolytic · reads high vs a 1 kHz LCR meter | And a hundred-microfarad electrolytic, which reads about four percent above the LCR meter: we measure at DC, it measures at a kilohertz. ⟨update⟩ |
| 2:49–2:58 | **C7** (9 s, 22 w) | Screen rec `dashboard_capture.webm` @ 30.5 s<br>*caption:* The samples behind one reading · live RC charge curve | Under every reading, the dashboard shows each range and method, which samples were rejected, and the raw charge curve with its fit. |
| 2:58–3:16 | **C8** (18 s, 43 w) | Animation `BiasSequence` | Capacitance under bias. The part sits at up to twenty volts through 4.8 meg, while the blocking capacitor keeps the microcontroller pin between zero and 3.3. Solid-state relays pre-charge, clamp and discharge, and pre-charge and clamp share a pin as a hardware interlock. |
| 3:16–3:24 | **C9** (8 s, 16 w) | Figure `figs/ltspice_team.png` | We modelled the whole sequence in LTspice with vendor relay models before committing it to hardware. |
| 3:24–3:40 | **C10** (16 s, 25 w) | **CAMERA**<br>*caption:* 1 µF X7R ceramic · 0 V → 10 V → 20 V bias | Here's why that matters. A one-microfarad X7R ceramic: at zero volts, 1.02 microfarads. At ten volts, 0.89. At twenty, 0.65: more than a third gone. ⟨update⟩ |
| 3:40–3:50 | **C11** (10 s, 23 w) | Slide 11 | Across four parts, class-two ceramics lose forty to sixty percent, while C0G and film stay flat. A handheld meter can't show you this. |

## 4. Resistance

| Time | Shot | Visual | Narration (voice-over) |
| --- | --- | --- | --- |
| 3:50–4:04 | **D1** (14.6 s, 35 w) | Animation `Kelvin` | For resistance, OPAMP1 servoes a MOSFET to force a constant current set by one of four 0.1 percent resistors. The sense leads carry no current, so lead resistance drops out, and the result is ratiometric. |
| 4:04–4:17 | **D2** (13 s, 20 w) | **CAMERA**<br>*caption:* 0.1 Ω shunt on long leads · 2-wire DMM vs 4-wire ESWCap | Proof: a 0.1-ohm shunt on long leads. The multimeter in two-wire mode reads almost half an ohm. Ours reads 0.102. ⟨update⟩ |
| 4:17–4:30 | **D3** (13 s, 33 w) | Animation `TIA` | Above fifteen meg, a relay hands the part to a transimpedance amplifier with a ten-meg feedback resistor and a guard ring at the bias voltage, so surface leakage doesn't reach the summing node. |
| 4:30–4:36 | **D4** (6 s, 6 w) | Screen rec `dashboard_parts.webm` @ 70.5 s<br>*caption:* 10 kΩ · 4-wire Kelvin · 98.6 kΩ sense element | Ten kilohms on the Kelvin path, |
| 4:36–4:41 | **D5** (5 s, 5 w) | Screen rec `dashboard_parts.webm` @ 86 s<br>*caption:* 1 MΩ · Kelvin top element, 86 nA | one meg at 86 nanoamps, |
| 4:41–4:47 | **D6** (6 s, 14 w) | Screen rec `dashboard_parts.webm` @ 100 s<br>*caption:* 100 MΩ · transimpedance amplifier | and a hundred meg, where the firmware has switched to the TIA by itself. |
| 4:47–4:56 | **D7** (9 s, 21 w) | **CAMERA**<br>*caption:* 1 GΩ · hands off · reading settles as leakage dries | At a gigaohm you can watch it settle for a few seconds as surface leakage dries out. That's physics, not noise. |
| 4:56–5:06 | **D8** (10 s, 24 w) | Slide 13 | Kelvin autoranging: each sense resistor holds the current until the loop hits compliance, then the firmware steps up. The windows overlap by a decade. |

## 5. Embedded system and data path

| Time | Shot | Visual | Narration (voice-over) |
| --- | --- | --- | --- |
| 5:06–5:19 | **E1** (12.5 s, 27 w) | Animation `Firmware` | The firmware is layered. Only the board-support layer touches registers. All the measurement maths is HAL-free and compiles into both the firmware and a host test binary. |
| 5:19–5:36 | **E2** (17.5 s, 32 w) | Screen rec `terminal_tests.webm` @ 0 s<br>*caption:* Real run: 13.6 k lines of C · 22 host unit tests | That's thirteen and a half thousand lines of C, and twenty-two unit tests for the fit, the oscillator model, fusion, calibration and the resistance equations. They all pass, without the board attached. |
| 5:36–5:53 | **E3** (16.9 s, 42 w) | Animation `Pipeline` | Every reading runs probe, sweep, score, fuse. Each sample gets a quality score from physics. A median gate removes outliers, and the survivors are averaged in the log domain, so a two-times error weighs the same at a picofarad and a microfarad. |
| 5:53–6:01 | **E4** (8 s, 17 w) | Figure `figs/fusion_cycle.png` | Here, fourteen of seventeen samples are kept. A badly conditioned fit and a double-counted period are rejected. |
| 6:01–6:16 | **E5** (14.7 s, 34 w) | Animation `Calibration` | Calibration: open-socket tare, a two-point solve with reference capacitors, ADC and board values, resistance elements. All of it goes into flash as append-only records with a CRC, so a power cut never corrupts it. |
| 6:16–6:29 | **E6** (13 s, 32 w) | **CAMERA**<br>*caption:* Calibration from the console: zeroall → cal1 → cal2 | This is a real calibration: tare with the socket open, then two reference capacitors. The calibration table turns green, and the 10-picofarad error drops from over a hundred percent to about one. ⟨update⟩ |
| 6:29–6:41 | **E7** (12 s, 26 w) | Slide 20 | Telemetry is one JSON line per event. The host repairs known quirks, counts damaged lines instead of dropping them, and paces commands one at a time. |
| 6:41–6:44 | **E8** (3 s, 7 w) | Screen rec `dashboard_capture.webm` @ 93 s<br>*caption:* Every reading → SQLite → CSV export | Everything lands in SQLite, exportable as CSV. |

## 6. IoT deployment options

| Time | Shot | Visual | Narration (voice-over) |
| --- | --- | --- | --- |
| 6:44–6:58 | **F1** (14.5 s, 36 w) | Animation `IoTPaths` | The firmware only emits that JSON stream, so deployment is a choice. We chose USB to a laptop for research-grade data. The same stream can feed an ESP32 Wi-Fi bridge or a standalone OLED meter, unchanged. |
| 6:58–7:13 | **F2** (15 s, 38 w) | Slide 24 | The bridge is designed, not deployed: an ESP32-S3, which we already used in the prototype, publishes each event type to MQTT over TLS, buffers when offline, and feeds InfluxDB and Grafana. Commands come back on their own topic. |

## 7. Hardware design

| Time | Shot | Visual | Narration (voice-over) |
| --- | --- | --- | --- |
| 7:13–7:21 | **G1** (8 s, 15 w) | Slide 26 | The KiCad schematic, with six evaluator sheets generated from its netlist and checked against it. |
| 7:21–7:31 | **G2** (10 s, 25 w) | Slide 27 | The Rev C.1 carrier PCB: two layers, guard ring on the TIA, Kelvin sense traces kept separate, critical nets routed by our scripts, DRC clean. |
| 7:31–7:38 | **G3** (7 s, 14 w) | **CAMERA**<br>*caption:* Rev C.1 PCB next to the breadboard prototype | The breadboard build was generated from the same netlist: 122 wires, checked by program. |

## 8. Results and close

| Time | Shot | Visual | Narration (voice-over) |
| --- | --- | --- | --- |
| 7:38–8:02 | **H1** (24 s, 59 w) | Slide 31 | Results, at least thirty readings per part against an LCR meter and a four-wire DMM. Within one percent from 22 picofarads to a microfarad, and from one ohm to a gigaohm. Electrolytics read three to seven percent high, which is DC against one kilohertz. The extremes are where physics says: stray at ten picofarads, thermal EMF at 0.1 ohm. ⟨update⟩ |
| 8:02–8:15 | **H2** (13 s, 31 w) | Slide 32 | Over twenty minutes, about six hundred ppm reading to reading. The bump at minute twelve is one of us leaning over the bench, which shows exactly the stray sensitivity you'd expect. ⟨update⟩ |
| 8:15–8:27 | **H3** (12 s, 31 w) | Slide 33 | What broke and how we fixed it: oscillator jitter on the ESP32, a calibration that double-counted stray, a body diode that clamped the pre-charge, and parts that went out of stock. |
| 8:27–8:36 | **H4** (9 s, 18 w) | **CAMERA**<br>*caption:* github.com/ESW-M26/esw-m26-51_praise_claude | Next: the Wi-Fi bridge and automated C-V sweeps for gas sensors. Everything is in our repository. Thank you. |

## Camera shot list (film these)

- **A1** (7 s, at 0:00): Cold open, close-up (phone on a small tripod, 1080p30). The Kelvin clips close onto a 100 pF C0G capacitor; the laptop with the dashboard is visible and in focus behind the board. The big blue number updates once.  
  Save as `video/camera/A1.mp4`.
- **A4** (6 s, at 0:41): Wide shot of the four of you at the bench, the build in front. Each person says their own name (sync sound) or just waves while the narration names you.  
  Save as `video/camera/A4.mp4`.
- **B2** (18 s, at 1:03): Slow handheld or slider pan across the build, top-down, 15–20 cm above it. Pause 3 s on each block and point at it with a pen: (1) WeAct STM32G474 module, (2) range mux + oscillator buffer, (3) relays K1/K2 and the AQY SSRs, (4) Kelvin MOSFET + op-amp, (5) TIA with the 10 MΩ resistor, (6) DUT terminal and bias input J6.  
  Save as `video/camera/B2.mp4`.
- **C3** (7 s, at 2:13): Close-up of the LCR meter display (1 kHz, series C) while measuring the 100 pF C0G reference. Hold 3 s on the stable number. Then move the part to the ESWCap terminal in one take.  
  Save as `video/camera/C3.mp4`.
- **C10** (16 s, at 3:24): Split framing: bench supply display on the left of frame, laptop on the right. 1 µF X7R 0805 in the terminal. Set 0 V, press Precharge (confirm), read; raise to 10 V, Precharge, read; then 20 V. Say the reading out loud or let the dashboard show it. End by pressing Discharge.  
  Save as `video/camera/C10.mp4`.
- **D2** (13 s, at 4:04): 0.1 Ω shunt on 50 cm leads. First the DMM in 2-wire mode across the far ends of the leads (it reads ~0.4–0.5 Ω), then the same leads on the ESWCap terminal with the dashboard in frame (≈0.102 Ω).  
  Save as `video/camera/D2.mp4`.
- **D7** (9 s, at 4:47): 1 GΩ resistor placed with plastic tweezers, hands off the board; time-lapse or real time of the reading settling over ~20 s (it drifts ~0.4 % then settles).  
  Save as `video/camera/D7.mp4`.
- **E6** (13 s, at 6:16): Screen recording (OBS) of the dashboard console while running: zeroall (socket open) → insert 100 pF ref → cal1 → insert 1 nF ref → cal2 → cal?  Then the Ranges & calibration table turning green.  
  Save as `video/camera/E6.mp4`.
- **G3** (7 s, at 7:31): PCB (or its 3D render on screen if not yet back) held next to the breadboard build; slow tilt to catch the copper.  
  Save as `video/camera/G3.mp4`.
- **H4** (9 s, at 8:27): Same wide shot as A4. One person says the closing line to camera; others nod. Hold 2 s of silence at the end for the cut.  
  Save as `video/camera/H4.mp4`.

### Filming tips
- Phone in landscape, 1080p at 30 fps, exposure locked on the board (tap and hold), fluorescent flicker off (use 50 Hz anti-flicker).
- Film each camera shot 2–3 s longer than its duration; the builder trims from `ss` (add `"ss": 1.5` in the JSON if needed).
- Record the voice-over separately (phone voice memo in a quiet room, 20 cm from the mouth), one file per section. Then lay it over the rendered video in any editor (CapCut, DaVinci Resolve, Shotcut) or with ffmpeg:
  `ffmpeg -i video/ESWCap_submission.mp4 -i voiceover.m4a -c:v copy -c:a aac -shortest final.mp4`
- Keep hands out of frame during pF and GΩ readings. Stray capacitance and leakage are real, and the narration mentions them.
- Show the reference instrument and our reading in the **same** shot where you can (C3→C4, D2, C10). That's what makes the numbers credible.

### Re-record the dashboard footage on the real board
```bash
python3 Code/STM32G474/host/dashboard.py --port /dev/ttyACM0
node presentation/video/record_parts.js http://127.0.0.1:8000 /tmp/parts     # prompts you to swap each part
cp /tmp/parts/*.webm presentation/video/dashboard_parts.webm
cp /tmp/parts/marks.json presentation/video/dashboard_parts_marks.json      # then adjust the C4–C6, D4–D6 "ss" values
node presentation/video/record_dashboard.js http://127.0.0.1:8000 /dev/ttyACM0 /tmp/tour
cp /tmp/tour/*.webm presentation/video/dashboard_capture.webm                 # C7, E8
```
Once both are real, remove the two names from `SIM_SOURCES` in `build_submission.py` so the "sim_device" tag disappears.

### Rebuild
```bash
python3 data/gen_synthetic.py && python3 plots/make_plots.py      # or drop real CSVs into data/real/
NODE_PATH=<pptxgenjs> node deck/build_deck.js
NOHIDE=1 DECK_OUT=/tmp/all.pptx NODE_PATH=<pptxgenjs> node deck/build_deck.js
soffice --headless --convert-to pdf --outdir /tmp /tmp/all.pptx
pdftoppm -png -scale-to-x 1920 -scale-to-y 1080 /tmp/all.pdf video/slides/slide
python3 video/build_submission.py
```
