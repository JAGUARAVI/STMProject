# ESWCap: end-evaluation script (10 minutes)

**Total: 9:45 talk + demo, with 15 s of slack.** 22 visible slides. The other 14 are hidden backup slides for Q&A:
right-click → *Go to slide*, or type the slide number and press Enter in slideshow mode.

**Speakers.** The split below is a suggestion; change it to match who built what. Each person owns one story:

| Speaker | Part | Slides | Time |
| --- | --- | --- | --- |
| **A** | Opening, demo narration, results, close | 1–3, 29, 31, 34 | 4:29 |
| **B** | C-mode analog: RC step, oscillator, bias, LTspice | 4–10 | 1:33 |
| **C** | R-mode analog: Kelvin, TIA, plus PCB | 12–14, 27 | 1:10 |
| **D** | Embedded + IoT: MCU, firmware, fusion, calibration, telemetry, deployment | 15–24 | 2:33 |

Speak at about 150 words a minute, so each 25 s slide is about 60 words. The lines below are written to that length.
**Don't read the slide; say the sentence the slide can't.** Point at the animation while it plays.

Numbers marked ⟨update⟩ come from representative data. Replace them with the bench numbers before you present
(see `data/DATA_TEMPLATE.md`). Don't quote a mock number as measured.

---

## Opening (Speaker A, 1:05)

**Slide 1: Title (0:15).** *The intro animation plays.*
> "We built ESWCap: one four-wire terminal, four measurement methods, and firmware that picks between them on every reading. It measures R and C under DC bias and attaches a confidence to every number."

**Slide 2: One instrument, 19 decades (0:25)**
> "The motivation is gas-sensor characterisation. MQ sensors need resistance and capacitance at their operating bias, and a bench LCR meter that biases the part costs lakhs. No single circuit covers picofarads to millifarads or milliohms to gigaohms. So we built four front ends with overlapping bands. The overlaps are on purpose: that's where the firmware cross-checks one method against another."

**Slide 3: System at a glance (0:25).** *The animation shows the signal path.*
> "The part sits on a Kelvin terminal. Two relays choose capacitance mode, four-wire Kelvin or the transimpedance amplifier. The measuring itself is done by the STM32G474's own comparators, DACs, op-amps and timers. Every reading goes through probe, sweep, score and fuse. It's streamed as JSON over USB to our dashboard, which stores it in SQLite."

---

## Analog front end: capacitance (Speaker B, 1:33)

**Slide 4: Section (0:03).** Click through.

**Slide 6: RC step (0:25)**
> "For nanofarads and up we step the part through a known range resistor. TIM6 triggers ADC1, and DMA streams the curve with no CPU involved. We don't time a threshold crossing. We fit the whole exponential with Gauss–Newton, which gives tau, R-squared and an uncertainty. C is tau over R, and then we invert the series blocking capacitor out."

**Slide 7: Oscillator (0:25)**
> "Below a nanofarad the step is too fast to fit, so COMP1 closes a relaxation oscillator around the part. The DAC3 threshold is 1.65 V with 70 mV of hysteresis, which makes K equal to two times ln of 1.685 over 1.615. That's 0.085, and our ngspice run gives 0.0848. TIM2 captures every edge in hardware at 5.88 nanoseconds. That fixed the interrupt jitter that limited our ESP32 prototype."

**Slide 9: DC bias (0:30)**
> "The part can sit at up to 20 V while the MCU pin stays between 0 and 3.3. Bias enters through 4.8 meg. The measurement is AC-coupled through the blocking capacitor. Three solid-state relays pre-charge, clamp and discharge it, and pre-charge and clamp share one pin, which makes a hardware interlock. Simulation found two things: on discharge the pin is driven to minus 20 V, and only the BAV199 diode holds it at minus 1.1. The bias shifts the period by 0.4 %, and calibration removes that."

**Slide 10: Our LTspice model (0:10)**
> "This is our LTspice model of the same sequence, with the vendor SSR models: pre-charge, oscillate on top of 20 V, discharge."

---

## Analog front end: resistance (Speaker C, 0:50)

**Slide 12: Kelvin (0:25)**
> "For resistance, OPAMP1 inside the STM32 servoes a P-MOSFET until the sense node equals a 0.405 V reference. That gives a constant current set by one of four 0.1 % resistors. The sense leads carry no current, so lead resistance drops out: two-wire reads a 0.1 Ω part five times too high, and four-wire doesn't. The result is ratiometric, so the reference value cancels as well."

**Slide 14: TIA (0:25)**
> "Above about 15 meg the Kelvin current is too small, so a relay moves the bottom of the part onto a transimpedance amplifier. The LMC6482 has femtoamp bias current and a 10 meg feedback resistor. At 1 GΩ that's one nanoamp. The guard ring at the bias voltage matters: in simulation, an unguarded board leaks enough to cause a 15 % error at 10 GΩ."

---

## Embedded system and IoT (Speaker D, 2:33)

**Slide 15: Section (0:03).** Click through.

**Slide 16: STM32G474 peripheral map (0:20)**
> "We moved from an ESP32 to the G474 because its analog is on-die. Each tile is a peripheral we use, coloured by the method it serves: comparator plus DAC plus timer for the oscillator, timer-triggered ADC with DMA for the step, two op-amps for Kelvin, a second comparator as an over-voltage guard. GPIO drives the relays and SSRs, and USB carries the telemetry."

**Slide 17: Firmware (0:25)**
> "The firmware is layered. Only the board-support layer touches registers. The measurement maths — the fit, the oscillator model, fusion, autoranging, the R-mode equations — has no HAL include. It compiles into both the firmware and a host test binary with 22 unit tests, so we developed and tested it before the board existed. A cooperative scheduler in app.c runs everything; we didn't need an RTOS."

**Slide 18: Probe → sweep → score → fuse (0:30)**
> "This is one reading. The oscillator probe gives a rough value that chooses which ranges to sweep. Every sample gets a quality score from physics: fit R-squared, whether tau is in a well-conditioned window, frequency band. A median gate removes outliers; here, the badly-conditioned 1 kΩ fit and a double-counted period. The survivors are averaged in the log domain, so a factor-two error weighs the same at a picofarad and a microfarad. If the two methods disagree by more than 1.5×, it raises an alarm."

**Slide 19: Calibration (0:20)**
> "Calibration has three independent sets: oscillator K and T0 per range, ADC resistance and offset per range, and board values like the blocking capacitor. All of it is written to flash as append-only records with a CRC-32, so losing power mid-write can never corrupt the calibration. ⟨update⟩ It takes the error from over 100 % at 10 pF to under 1 %."

**Slide 20: Telemetry (0:15)**
> "Every event is one JSON line prefixed with @@EVT. These lines are real. The host parser repairs known quirks and counts damaged lines instead of dropping them. It paces commands one at a time, because the firmware keeps a single command buffer."

**Slide 23: Three deployment paths (0:25)**
> "Because the firmware only emits that JSON stream, the transport is a deployment choice. We chose USB to a laptop because this is a research instrument: full-rate events, raw curves, scripted calibration, SQLite and CSV. An ESP32 Wi-Fi bridge or a standalone OLED build consume the same stream and need no change to the STM32."

**Slide 24: ESP32 IoT bridge (0:15)**
> "Option B in detail. An ESP32-S3, which we already used in the prototype, reads the UART, routes each event type to an MQTT topic over TLS, buffers to flash when offline, and feeds InfluxDB and Grafana. Commands come back on a cmd topic. That's about 150 lines of ESP-IDF."

---

## Hardware and demo (Speaker C → Speaker A, 3:09)

**Slide 27: PCB (0:20) — Speaker C**
> "This is the Rev C.1 carrier: 111 by 85 mm, two layers, USB-powered, DRC clean. Critical analog nets were routed by our own scripts — the Kelvin sense traces, the guard ring and the bias domain — and the rest by Freerouting. We also generated a five-breadboard build from the same netlist, checked by program: 122 wires, no shorts."

**Slide 29: Live demo (2:49) — Speaker A narrates.** Click the video and talk over it using the voice-over below.

---

## Demo voice-over (Speaker A, keyed to the video timer)

| Time | On screen | Say |
| --- | --- | --- |
| 0:00 | Intro animation | "Here's the full system." *(pause; let it play)* |
| 0:15 | PCB 3D, copper, schematic, breadboard | "Carrier PCB, its copper, the KiCad schematic, and the breadboard build we validated on." |
| 0:30 | System flow animation | "The signal path again: DUT, relays, on-chip analog, USB, dashboard." |
| 0:42 | *Live demo* card | "Now the dashboard, live." |
| 0:45 | Dashboard, C mode starts | "Capacitance mode, autoranging on, raw charge curves on. The board is streaming JSON events." |
| 0:55 | Big reading appears | "Each reading is fused from two RC-step and two oscillator samples. Here's the quality score and the spread." |
| 1:00 | History chart | "Every reading goes into SQLite and onto the history chart." |
| 1:04 | Samples table + RC curve | "These are the samples behind one reading. The 1 kΩ fit is marked rejected: tau is too short to fit well. On the right is the actual charge curve, R-squared 0.9999." |
| 1:09 | Calibration table | "The board sends its own calibration table: K, T0, resistance and offset per range." |
| 1:13 | Precharge → confirm → discharge | "Pre-charge puts the bias on the part. The dashboard asks for confirmation and shows the DUT as biased. Discharge bleeds it through SSR2." |
| 1:23 | Resistance mode | "Switching to resistance: four-wire Kelvin, 98.6 kΩ sense element, 4.1 microamps, both sense voltages shown." |
| 1:36 | Console | "Any firmware command works from the console. Commands are paced, one at a time." |
| 1:43 | Pipeline animation | "What happens inside each reading: probe, sweep, score, median gate, weighted mean." |
| 1:58 | Bias animation | "The bias sequence: pre-charge, isolate, measure, discharge." |
| 2:10 | LTspice plot | "And our LTspice run of the same." |
| 2:14 | Calibration animation | "Calibration: tare, two-point solve, board values, all stored in flash with a CRC." |
| 2:24 | IoT paths | "And the three deployment paths from one JSON stream." |
| 2:37 | Validation plots | "⟨update⟩ Against the LCR meter and the six-and-a-half-digit DMM, we're within 1 % across the core range." |
| 2:45 | Outro | *(click to the next slide)* |

The dashboard segment in `video/ESWCap_demo.mp4` was captured against `sim_device.py`, which emits the
firmware's exact event formats, and it carries a small "device feed" label. **Re-record it on the real board before
the evaluation.** That takes two commands, and the rest of the video rebuilds automatically:

```bash
python3 Code/STM32G474/host/dashboard.py --port /dev/ttyACM0     # board connected, DUT in the socket
node presentation/video/record_dashboard.js http://127.0.0.1:8000 /dev/ttyACM0 /tmp/rec
python3 presentation/video/build_video.py /tmp/rec/*.webm /tmp/rec/marks.json
```

Then remove the `tag=` argument on the dashboard clip in `build_video.py`.

---

## Results and close (Speaker A, 0:35)

**Slide 31: Accuracy (0:25)**
> "⟨update⟩ Thirty readings per part against an LCR meter and a 4-wire DMM. Within 1 % from 22 pF to 1 µF and from 1 Ω to 470 MΩ. Electrolytics read 3 to 8 % high, and that's physics, not error: we measure at DC and the LCR meter at 1 kHz. The extremes are limited by what we expected: stray capacitance at 10 pF, thermal EMF at 0.1 Ω, leakage at 1 GΩ."

**Slide 34: Thank you (0:10)**
> "Next: the ESP32 bridge, automated C-V sweeps for gas sensors, and validating on the assembled PCB. Everything is in the repository. Thank you, we're happy to take questions."

---

## Q&A bank (jump to the hidden slide in brackets)

### Analog

**Why not a normal AC LCR method?**
An AC bridge needs a sine source, phase detection and good analog bandwidth. We wanted DC bias on the DUT, ten decades, and only the MCU's own analog. Time-domain methods (step and oscillator) do that cheaply. AC/ESR mode is listed as future work.

**Where does K = 0.085 come from?** [7]
The comparator toggles at 1.65 V ± 35 mV. Each half-period is RC·ln(1.685/1.615), so T = 2·ln(1.685/1.615)·RC = 0.085·RC. Comparator and buffer delay add T0, which we calibrate per range. ngspice gives K = 0.0848.

**Why is the blocking capacitor 1000 µF?**
It must be much larger than the DUT so the series combination stays close to C_DUT. We still invert it exactly: C_dut = C_eq·C_b/(C_b − C_eq). Near 470 µF that inversion amplifies C_BLOCK's tolerance, which is why the board calibration measures C_BLOCK.

**How is the MCU protected at 20 V?** [9]
The blocking capacitor isolates DC. SSR3 clamps V_CAP during pre-charge and shares a pin with SSR1 (hardware interlock). The BAV199 clamps V_CAP to the rails; simulation showed it takes −20 V during discharge. D6 blocks Q1's body diode. The COMP4 over-voltage guard shuts R-mode down above 2.6 V.

**How does Kelvin autoranging decide?** [13]
Each sense resistor regulates a window. When V_N exceeds 2.3 V (compliance), V_B falls under 20 mV, or ΔV is under 3 mV, the firmware steps to the next element. The windows overlap by about a decade.

**TIA bandwidth and settling?**
Rf·Cf = 10 MΩ × 10 pF = 100 µs, so we wait more than 10 time constants. C4 keeps the loop stable against the input capacitance.

**Thermal EMF at 0.1 Ω?**
At 4 mA, 10–20 µV of thermocouple voltage is 2.5–5 mΩ, which is a 1–3 % error at 0.1 Ω. Current reversal would cancel it; that's a firmware addition the hardware already allows.

**Why do electrolytics read high?**
The step method measures charge at DC. The LCR meter uses 1 kHz, where the oxide's effective capacitance is lower (dielectric absorption and dispersion). Datasheets specify capacitance at 120 Hz for the same reason.

**What limits 10 pF?**
The residual stray after tare, about ±0.2 pF, and how stable the lead position is. On the breadboard there's about 136 pF of parasitic capacitance; tare removes it, but its variation remains.

### Embedded

**Why STM32G474 and not ESP32?** [16]
On-die COMP + DAC + OPAMP + timers with internal routing. The comparator edge goes straight to the timer capture without a pin, so there's no ISR in the timing loop. On the ESP32, the interrupt that closed the oscillator loop set the jitter floor and froze the device at MHz rates.

**Why no RTOS?**
Every measurement is hardware-timed (TIM6 + DMA, TIM2 capture), so the CPU only sequences and computes. A cooperative scheduler is deterministic and easier to test, and we never needed preemption.

**ADC resolution?**
12-bit SAR with hardware oversampling 4–16× by range. The ADC clock is 42.5 MHz, and samples are triggered by TIM6.

**How do you test firmware without hardware?** [17]
measure/ and calib/ have no HAL includes. `make -C test/host` builds them with a HAL shim and runs 22 unit tests (fit convergence, oscillator maths, fusion gating, autorange decisions, R-mode maths). The dashboard has a device simulator that emits the exact event formats.

**What's the quality score?**
Physics gates per sample: fit R² and τ-uncertainty, τ inside the well-conditioned window, oscillator frequency inside its band, plausibility against the probe. Fusion weights each survivor by quality².

**Why the log domain?**
Capacitance spans six or more decades and errors are multiplicative. An arithmetic mean would let one µF sample swamp pF samples. The weighted geometric mean is scale-invariant.

**What happens on power loss during calibration?**
Records are append-only in the reserved top flash page, with a CRC-32 over the payload. Boot takes the last record whose CRC matches, so a torn write is ignored and the previous calibration survives.

**Throughput / baud?**
USB CDC full-speed; the UART console fallback is 115200 baud. A typical event is 150–250 bytes. The host paces commands (≥250 ms apart, ≤1.5 s ack wait) because the firmware keeps one pending command line.

**IoT security for option B?** [24]
MQTT over TLS on port 8883, per-device credentials, retained state topic, LWT for offline detection, and commands only on a cmd topic the bridge subscribes to. No inbound port on the device.

**Why didn't you build the ESP32 path?**
It adds a radio and a broker but no measurement capability. For validation we needed full-rate raw data next to the reference meter. It's a drop-in because the stream is the same.

### Process / honesty questions

**What doesn't work yet?**
Be direct. Accuracy at the extremes (10 pF, 0.1 Ω, 1 GΩ) on the breadboard; the PCB is ⟨fabricated / pending⟩; no current reversal for thermal EMF; no AC/ESR mode.

**What did you do yourselves vs. AI?**
Point to `AI_USAGE.md` in the repo, and be specific about who did what.

---

## Before you walk in (checklist)

- [ ] Real bench data is in `data/real/`; plots and deck rebuilt; ⟨update⟩ lines rewritten
- [ ] Dashboard segment re-recorded on the real board
- [ ] Open the .pptx in **PowerPoint desktop** (embedded videos don't play in Google Slides), and click every video once
- [ ] Copy `video/ESWCap_demo.mp4` to the laptop separately as a fallback
- [ ] Board, USB cable, 4 known parts (100 pF, 1 µF, 100 Ω, 1 MΩ) ready in case they ask for a live measurement
- [ ] One full timed rehearsal: target 9:30–9:45
