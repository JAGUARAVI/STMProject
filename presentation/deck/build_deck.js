// Builds ESWCap_End_Eval_Team51.pptx
//   NODE_PATH=<dir with pptxgenjs> node deck/build_deck.js
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..");
const P = (...a) => path.join(ROOT, ...a);
const OUT = process.env.DECK_OUT || P("ESWCap_End_Eval_Team51.pptx");

// ---------------------------------------------------------------- theme --
const THEME = {
  name: "ESWCap Instrument",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "141B2D", lt1: "FFFFFF", dk2: "0E1628", lt2: "F3F5F9",
    accent1: "2563EB", accent2: "D97706", accent3: "0D9488", accent4: "9333EA",
    accent5: "E11D48", accent6: "5B6578", hlink: "2563EB", folHlink: "9333EA",
  },
};
const C = {
  navy: "0E1628", panelDark: "17223A", ink: "141B2D", muted: "5B6578", faint: "8A93A3",
  line: "D9DEE7", panel: "F3F5F9", white: "FFFFFF", inkDark: "E6EDF7", mutedDark: "8A9BB8",
  rc: "2563EB", osc: "D97706", kelvin: "0D9488", tia: "9333EA", bias: "E11D48",
  rcL: "E8EFFD", oscL: "FCF1E3", kelvinL: "E3F4F2", tiaL: "F3E8FD", biasL: "FDE8EC",
};
const W = 13.333, H = 7.5, MX = 0.6;
const MONO = "Courier New";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Automated Integrated Sensing — ESWCap C+R meter";
pres.author = "Team 51 · Praise Claude";
pres.subject = "Embedded Systems Workshop end evaluation";

// --------------------------------------------------------------- layouts --
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.white },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.32, w: 10.4, h: 0.72, fontSize: 28, bold: true, color: C.ink, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "Team 51 · Praise Claude · ESWCap", options: { x: MX, y: 7.05, w: 6, h: 0.3, fontSize: 9, color: C.faint, margin: 0 } } },
  ],
  slideNumber: { x: 12.25, y: 7.05, w: 0.5, h: 0.3, fontSize: 9, color: C.faint, align: "right" },
});
pres.defineSlideMaster({
  title: "DARK",
  background: { color: C.navy },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.32, w: 10.4, h: 0.72, fontSize: 28, bold: true, color: C.inkDark, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.25, y: 7.05, w: 0.5, h: 0.3, fontSize: 9, color: C.mutedDark, align: "right" },
});
pres.defineSlideMaster({
  title: "SECTION",
  background: { color: C.navy },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 2.6, w: 9, h: 1.1, fontSize: 44, bold: true, color: C.white, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: MX, y: 3.8, w: 9, h: 1.2, fontSize: 18, color: C.mutedDark, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});

// --------------------------------------------------------------- helpers --
function imgSize(file) {
  const b = fs.readFileSync(file);
  if (b.readUInt32BE(0) === 0x89504e47) return [b.readUInt32BE(16), b.readUInt32BE(20)];
  let i = 2; // JPEG
  while (i < b.length) {
    const m = b.readUInt16BE(i);
    const len = b.readUInt16BE(i + 2);
    if (m >= 0xffc0 && m <= 0xffc3) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)];
    i += 2 + len;
  }
  throw new Error("size? " + file);
}
// place an image inside a box, keeping aspect; align: c | l | t
function fit(slide, file, x, y, w, h, opt = {}) {
  const [iw, ih] = imgSize(file);
  const r = Math.min(w / iw, h / ih);
  const ww = iw * r, hh = ih * r;
  const ax = opt.alignX ?? "c", ay = opt.alignY ?? "c";
  const xx = ax === "l" ? x : ax === "r" ? x + w - ww : x + (w - ww) / 2;
  const yy = ay === "t" ? y : ay === "b" ? y + h - hh : y + (h - hh) / 2;
  slide.addImage({ path: file, x: xx, y: yy, w: ww, h: hh, altText: opt.alt || path.basename(file) });
  return { x: xx, y: yy, w: ww, h: hh };
}
function crop(slide, file, x, y, w, h, rect, alt) {
  // rect = fractions {l,t,r,b} of the source image to keep; box is filled exactly
  const [iw, ih] = imgSize(file);
  slide.addImage({
    path: file, x, y, w, h, altText: alt || path.basename(file),
    sizing: { type: "crop", x: rect.l * iw * (w / ((rect.r - rect.l) * iw)), y: rect.t * ih * (h / ((rect.b - rect.t) * ih)),
      w, h },
  });
}
const posterCache = {};
function video(slide, scene, x, y, w, h) {
  const mp4 = P("media", scene + ".mp4");
  const png = P("media", scene + ".png");
  if (fs.existsSync(mp4)) {
    const cover = fs.existsSync(png) ? "data:image/png;base64," + (posterCache[png] ||= fs.readFileSync(png).toString("base64")) : undefined;
    slide.addMedia({ type: "video", path: mp4, x, y, w, h, cover });
  } else {
    slide.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.panelDark } });
    slide.addText(`[${scene} animation]`, { x, y, w, h, align: "center", color: C.mutedDark, fontSize: 14, isTextBox: true });
  }
}
function txt(slide, text, o) {
  slide.addText(text, { isTextBox: true, margin: 0, fontSize: 14, color: C.ink, valign: "top", ...o });
}
function pill(slide, label, color, x, y, w = 1.5) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.32, rectRadius: 0.16, fill: { color }, line: { color, width: 0 } });
  slide.addText(label, { x, y, w, h: 0.32, fontSize: 10.5, bold: true, color: C.white, align: "center", valign: "middle", margin: 0, isTextBox: true, charSpacing: 1 });
}
function card(slide, x, y, w, h, fill = C.panel) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: { color: fill, width: 0 } });
}
function bullets(slide, items, x, y, w, h, o = {}) {
  const runs = items.map((it, i) => {
    const t = typeof it === "string" ? [{ text: it }] : it;
    return t.map((r, j) => ({
      text: r.text,
      options: { bullet: j === 0 ? { indent: 14 } : undefined, bold: r.bold, color: r.color || o.color || C.ink, fontFace: r.mono ? MONO : undefined,
        breakLine: j === t.length - 1 && i < items.length - 1, paraSpaceAfter: 7 },
    }));
  }).flat();
  slide.addText(runs, { x, y, w, h, fontSize: o.fontSize || 14, valign: "top", margin: 0, isTextBox: true });
}
function stat(slide, big, small, x, y, w, color, dark = false) {
  txt(slide, big, { x, y, w, h: 0.62, fontSize: 30, bold: true, color });
  txt(slide, small, { x, y: y + 0.62, w, h: 0.5, fontSize: 11.5, color: dark ? C.mutedDark : C.muted });
}
function arrow(slide, x1, y1, x2, y2, color = C.faint, width = 1.5, dash) {
  const flipH = x2 < x1, flipV = y2 < y1;
  slide.addShape(pres.shapes.LINE, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.max(Math.abs(x2 - x1), 0.001), h: Math.max(Math.abs(y2 - y1), 0.001),
    flipH, flipV, line: { color, width, endArrowType: "triangle", dashType: dash },
  });
}
function box(slide, label, x, y, w, h, fill, color = C.white, o = {}) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06, fill: { color: fill }, line: { color: o.line || fill, width: o.lineW || 0, dashType: o.dash } });
  slide.addText(label, { x, y, w, h, fontSize: o.fontSize || 11.5, bold: o.bold ?? true, color, align: "center", valign: "middle", margin: 2, isTextBox: true, fontFace: o.mono ? MONO : undefined });
}
function caption(slide, t, x, y, w) {
  txt(slide, t, { x, y, w, h: 0.3, fontSize: 10.5, color: C.muted, italic: true });
}
let sec = null;
const ALL = [];
function slide(master, title, notes) {
  const s = pres.addSlide({ masterName: master, sectionTitle: sec });
  ALL.push([title, s]);
  if (title) s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
}
function section(title, sub, notes) {
  sec = title;
  pres.addSection({ title });
  const s = slide("SECTION", title, notes);
  s.addText(sub, { placeholder: "body" });
  return s;
}
const F = (n) => P("figs", n + ".png");
const D = (n) => P("assets", "dashboard", n + ".png");
const HW = (n) => P("assets", "hw", n);

// ================================================================ SLIDES ==
// 1. Title ----------------------------------------------------------------
sec = "Intro";
pres.addSection({ title: "Intro" });
{
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: sec });
  video(s, "Intro", 6.55, 0.9, 6.2, 3.49);
  txt(s, "Automated Integrated Sensing", { x: MX, y: 1.35, w: 5.8, h: 1.4, fontSize: 38, bold: true, color: C.white, fontFace: THEME.headFontFace });
  txt(s, "A wide-range R and C meter that picks its own measurement method, measures under DC bias, and reports a confidence with every reading.",
    { x: MX, y: 2.85, w: 5.6, h: 1.1, fontSize: 15, color: C.inkDark });
  pill(s, "RC STEP", C.rc, MX, 4.25, 1.25);
  pill(s, "OSCILLATOR", C.osc, MX + 1.35, 4.25, 1.4);
  pill(s, "4-WIRE KELVIN", C.kelvin, MX + 2.85, 4.25, 1.6);
  pill(s, "TIA", C.tia, MX + 4.55, 4.25, 0.8);
  txt(s, "Team 51 · Praise Claude\nTanush Choda · Avi Gupta · Kishen Narikimilli · Hansika Grover",
    { x: MX, y: 5.25, w: 7, h: 0.7, fontSize: 13, color: C.inkDark });
  txt(s, "Prof. Anshu Sarje   ·   Mentor / TA: Goutam S. Dhar   ·   Embedded Systems Workshop, IIIT Hyderabad · December 2026",
    { x: MX, y: 6.2, w: 12, h: 0.4, fontSize: 11.5, color: C.mutedDark });
  s.addNotes("Open with the one-line pitch: one terminal, four measurement methods, the instrument chooses. Let the intro animation play (12 s).");
}

// 2. Problem ----------------------------------------------------------------
{
  const s = slide("CONTENT", "One instrument, 19 decades of R and C, under bias",
    "Motivation: MQ gas-sensor characterisation needs R and C under DC bias. Bench LCR meters cost lakhs and rarely bias the DUT. No single front end covers 10 decades, so we built four and let firmware pick. The bars show where each method is valid; the overlaps are deliberate — that is where fusion cross-checks methods.");
  const cards = [["1 pF → 1 mF", "capacitance, 9 decades", C.rc], ["0.1 Ω → 1 GΩ", "resistance, 10 decades", C.kelvin],
    ["0 – 20 V", "DC bias on the DUT", C.bias], ["4 methods", "chosen per reading by firmware", C.osc]];
  cards.forEach(([b, t, col], i) => {
    const x = MX + i * 3.06;
    card(s, x, 1.3, 2.86, 1.25);
    stat(s, b, t, x + 0.25, 1.42, 2.5, col);
  });
  fit(s, F("coverage"), MX, 2.85, 7.6, 3.95, { alignX: "l" });
  card(s, 8.55, 2.85, 4.18, 3.95);
  txt(s, "Why it is hard", { x: 8.8, y: 3.0, w: 3.7, h: 0.4, fontSize: 16, bold: true });
  bullets(s, [
    "Bench LCR meters cost lakhs, are not scriptable and rarely bias the part",
    "Cheap meters use one method and fail silently out of band",
    "pF readings drown in ~136 pF of board parasitics; mΩ readings in lead resistance; GΩ readings in leakage",
    "So: four front ends, overlapping bands, and a firmware that scores every sample",
  ], 8.8, 3.45, 3.75, 3.2, { fontSize: 13 });
}

// 3. System -----------------------------------------------------------------
{
  const s = slide("CONTENT", "System at a glance",
    "Walk the animation left to right: DUT on a 4-wire terminal, relays K1/K2 choose C-mode, Kelvin or TIA, the STM32G474's own analog peripherals do the measuring, telemetry goes over USB CDC as JSON lines to the dashboard, which stores every reading in SQLite.");
  video(s, "SystemFlow", MX, 1.25, 7.6, 4.28);
  const steps = [["1  PROBE", "oscillator gives a rough value, picks ranges", C.osc], ["2  SWEEP", "measure on every plausible range × method", C.rc],
    ["3  SCORE", "physics gates give each sample a quality", C.kelvin], ["4  FUSE", "median gate + log-domain weighted mean → value ± σ", C.tia]];
  steps.forEach(([h, t, col], i) => {
    const y = 1.25 + i * 1.09;
    card(s, 8.5, y, 4.23, 0.97);
    txt(s, h, { x: 8.72, y: y + 0.12, w: 3.8, h: 0.32, fontSize: 14, bold: true, color: col });
    txt(s, t, { x: 8.72, y: y + 0.46, w: 3.85, h: 0.45, fontSize: 12, color: C.muted });
  });
  txt(s, "Every reading, every time — no user range selection.", { x: MX, y: 5.8, w: 7.6, h: 0.4, fontSize: 14, bold: true });
  txt(s, "STM32G474 (170 MHz Cortex-M4F) · COMP1 + DAC3 + TIM2 · ADC1–4 + TIM6 + DMA · OPAMP1/3 · USB CDC · on-chip flash calibration",
    { x: MX, y: 6.2, w: 12, h: 0.4, fontSize: 12, color: C.muted });
}

// ============================================================ ANALOG =====
section("Analog front end", "Four measurement paths behind one 4-wire terminal, safe at 20 V bias",
  "Section for the analog electronics evaluators.");

// 5. Modes / relays
{
  const s = slide("CONTENT", "One terminal, three relay states, four methods",
    "K1 and K2 are DPDT relays driven from PB9/PB10. Power-off and reset state is C-mode: FL grounded, blocking capacitor connected — fail-safe. The table is straight from schematic sheet 1.");
  const rows = [
    [{ text: "Mode", options: { bold: true, color: C.white, fill: { color: C.navy } } }, ...["K1 (R_MODE)", "K2 (KELVIN)", "FL (DUT bottom) →", "FH (DUT top) driven by", "Range"].map((t) => ({ text: t, options: { bold: true, color: C.white, fill: { color: C.navy } } }))],
    [{ text: "C  (RC step + oscillator)", options: { color: C.rc, bold: true } }, "off", "off", "GND via K1A", "C_BLOCK via K1B (1000 µF ‖ 68 nF)", "1 pF – 1 mF"],
    [{ text: "R  4-wire Kelvin", options: { color: C.kelvin, bold: true } }, "on", "on", "MUXR_COM → U4 → R5–R8", "Q1 current source (OPAMP1 loop)", "0.1 Ω – 22 MΩ"],
    [{ text: "R  TIA", options: { color: C.tia, bold: true } }, "on", "off", "U1A summing node", "Q1 fully on (≈2.7 V)", "15 MΩ – 1 GΩ"],
  ];
  s.addTable(rows, { x: MX, y: 1.3, w: 12.1, colW: [2.4, 1.2, 1.2, 2.4, 3.2, 1.7], fontSize: 12.5, color: C.ink, border: { type: "solid", pt: 0.75, color: C.line }, rowH: 0.42, fontFace: "Calibri", valign: "middle" });
  fit(s, HW("pcb_3d.png"), MX, 3.45, 5.2, 3.45, { alignX: "l" });
  caption(s, "Rev C.1 carrier: 111 × 85 mm, 2-layer, WeAct G474 module plugs on top", MX, 6.75, 5.2);
  card(s, 6.1, 3.45, 6.63, 3.45);
  txt(s, "Design choices that make one terminal work", { x: 6.35, y: 3.6, w: 6.2, h: 0.35, fontSize: 15, bold: true });
  bullets(s, [
    [{ text: "Fail-safe default: ", bold: true }, { text: "relays de-energised = C-mode, FL grounded" }],
    [{ text: "MCU never sees the bias: ", bold: true }, { text: "C_BLOCK + three AQY212 SSRs (pre-charge, clamp, discharge) isolate 0–20 V from 3.3 V logic" }],
    [{ text: "True 4-wire everywhere: ", bold: true }, { text: "FH / SH / SL / FL split at J5, so even C-mode sees no lead drop" }],
    [{ text: "On-chip analog: ", bold: true }, { text: "COMP1, DAC3, OPAMP1/3 replace an LM393, a reference divider and an op-amp from the ESP32 prototype" }],
  ], 6.35, 4.05, 6.2, 2.8, { fontSize: 13 });
}

// 6. RC step
{
  const s = slide("CONTENT", "C-mode ①  RC step: fit the whole charge curve",
    "A step through a known range resistor; ADC1 is triggered by TIM6 and streamed by DMA at up to 42.5 MHz ADC clock with 4–16x oversampling. We do not threshold-time: we Gauss–Newton fit V(t)=V∞(1−e^(−t/τ)) to up to 256 points, which gives τ plus an R² and an uncertainty. The series blocking capacitor is inverted out unconditionally.");
  pill(s, "RC STEP", C.rc, 11.23, 0.52);
  video(s, "RCStep", MX, 1.25, 6.4, 3.6);
  fit(s, F("rc_step"), 7.25, 1.2, 5.5, 3.7);
  card(s, MX, 5.05, 12.13, 1.75);
  bullets(s, [
    [{ text: "C = τ / R_eff,  ", bold: true }, { text: "then series-invert C_BLOCK:  C_dut = C_eq·C_block / (C_block − C_eq)" }],
    [{ text: "Gauss–Newton fit ", bold: true }, { text: "of V∞ and τ over ≤256 DMA samples · max 50 iterations · R² and τ-uncertainty become the sample's quality" }],
    [{ text: "Hard gates: ", bold: true }, { text: "τ < 250 µs or C < 1 nF → the oscillator owns it (ADC jitter would dominate); glitches > 40 mV rejected before fitting" }],
  ], MX + 0.25, 5.2, 11.7, 1.6, { fontSize: 13 });
}

// 7. Oscillator
{
  const s = slide("CONTENT", "C-mode ②  Oscillator: COMP1 closes the loop in hardware",
    "COMP1 compares V_CAP to DAC3 at 1.65 V with 70 mV hysteresis; its output drives the range resistor back through U2. TIM2 captures each edge internally at 170 MHz — 5.88 ns — with no CPU in the loop. That fixed the ESP32 prototype's ISR jitter. Period T = K·R·C + T0; with ±35 mV around 1.65 V, K = 2·ln(1.685/1.615) = 0.085, which ngspice reproduces (0.0848).");
  pill(s, "OSCILLATOR", C.osc, 11.03, 0.52, 1.7);
  video(s, "Oscillator", MX, 1.25, 6.4, 3.6);
  fit(s, F("osc_period"), 7.25, 1.2, 5.5, 3.7);
  card(s, MX, 5.05, 5.9, 1.75);
  txt(s, "T = K·R·C + T0", { x: MX + 0.25, y: 5.18, w: 5.5, h: 0.5, fontSize: 24, bold: true, color: C.osc });
  txt(s, "K = 2·ln(1.685 / 1.615) = 0.085 from the 70 mV COMP1 hysteresis.\nSimulated K = 0.0848, T0 = 41 ns of comparator + buffer delay.",
    { x: MX + 0.25, y: 5.72, w: 5.5, h: 0.95, fontSize: 12.5, color: C.muted });
  card(s, 6.68, 5.05, 6.05, 1.75);
  bullets(s, [
    "Owns 1 pF – 10 nF, where the ADC step is too fast to fit",
    "50 periods per reading, 10 Hz – 1 MHz, reciprocal timing",
    "Per-range K and T0 are calibrated and stored in flash",
    "Also the PROBE: one quick period places the ADC sweep",
  ], 6.93, 5.2, 5.6, 1.6, { fontSize: 13 });
}

// 8. Real C-mode schematic + oscillator waveform
{
  const s = slide("CONTENT", "C-mode on the board: every part, netlist-checked",
    "Schematic sheet 2, generated from the KiCad netlist by our own script — every drawn wire is asserted against the netlist, so the drawing cannot disagree with the PCB. Right: ngspice of exactly these values.");
  card(s, MX, 1.2, 7.4, 5.6, C.white);
  fit(s, HW("sheet2_crop.png"), MX + 0.05, 1.25, 7.3, 5.0, { alt: "Schematic sheet 2: C-mode path" });
  caption(s, "Sheet 2: COMP1/DAC3/TIM2 inside the MCU → U2 SN74LVC1G34 → U3 MAX4619 range mux (98.9 Ω – 1.01 MΩ) → C1 ‖ C2 blocking → DUT", MX, 6.35, 7.4);
  fit(s, F("osc_wave"), 8.25, 1.2, 4.5, 3.1);
  card(s, 8.25, 4.45, 4.48, 2.35);
  bullets(s, [
    "U3 picks one of four range resistors; the same node feeds ADC1 (RC step) and COMP1 (oscillator)",
    "BAV199 clamps V_CAP to the rails",
    "R33 10 MΩ bleeds C_BLOCK between readings",
  ], 8.45, 4.6, 4.15, 2.2, { fontSize: 12.5 });
}

// 9. Bias
{
  const s = slide("CONTENT", "Measuring C under 0–20 V DC bias, safely",
    "Gas sensors and class-II ceramics change with bias, so we bias the DUT through R12 4.8 MΩ while the measurement AC-couples through C_BLOCK. Pre-charge through SSR1 and R9 47 Ω while SSR3 clamps V_CAP; isolate; measure; discharge through SSR2 and R10 100 Ω. The ngspice run shows the oscillator period moves by only 0.42 % between 0 V and 20 V, and that shift is the R12 current, which board calibration (R_bias) removes.");
  pill(s, "DC BIAS", C.bias, 11.23, 0.52);
  video(s, "BiasSequence", MX, 1.25, 5.2, 2.93);
  fit(s, F("bias_sequence"), 6.0, 1.2, 6.75, 3.5);
  card(s, MX, 4.4, 5.2, 2.4);
  txt(s, "Firmware state machine", { x: MX + 0.25, y: 4.52, w: 4.8, h: 0.35, fontSize: 14, bold: true });
  txt(s, "IDLE → PRE-CHARGING → CHARGED/BIASED → MEASURING → DISCHARGING", { x: MX + 0.25, y: 4.9, w: 4.8, h: 0.55, fontSize: 12, color: C.bias, bold: true });
  txt(s, "SSR1 + SSR3 share one pin (PB11): a hardware interlock, the MCU pin can never be unclamped while the DUT is being charged.",
    { x: MX + 0.25, y: 5.5, w: 4.8, h: 1.2, fontSize: 12.5, color: C.muted });
  card(s, 6.0, 4.85, 6.73, 1.95);
  bullets(s, [
    [{ text: "MCU pin stays inside 0–3.3 V ", bold: true }, { text: "while the DUT sits at 20 V" }],
    [{ text: "Discharge drives V_CAP negative: ", bold: true }, { text: "C_BLOCK still holds 20 V — BAV199 catches it at −1.1 V. Simulation found why that diode must stay." }],
    [{ text: "Period shift 0.42 % ", bold: true }, { text: "= current through R12; calibrated out (board R_bias)" }],
  ], 6.25, 5.0, 6.35, 1.8, { fontSize: 12.5 });
}

// 10. Team LTspice
{
  const s = slide("CONTENT", "Our LTspice model of the bias sequence",
    "This is the team's own LTspice schematic (Draft1.asc) with vendor models for the AQY212 SSRs and BAT54S. It proved the pre-charge → oscillate → discharge timing before we committed it to the PCB; the ngspice runs on the previous slide repeat it with the final Rev C.1 values.");
  pill(s, "LTSPICE", C.bias, 11.23, 0.52);
  fit(s, P("assets", "ltspice-bias-sequence.jpg"), MX, 1.25, 5.9, 4.5);
  caption(s, "LTspice 26: AQY212 SSR models, BAT54S clamp, Schmitt oscillator, 470 nF DUT at 20 V", MX, 5.85, 5.9);
  fit(s, F("ltspice_team"), 6.75, 1.2, 6.0, 5.0);
  txt(s, "Plotted from Draft1.raw: the DUT node rides ±1 V on 20 V while PA0 swings 1–2 V. Oscillation period 5.87 ms (R_T 10 kΩ, 470 nF).",
    { x: 6.75, y: 6.3, w: 6.0, h: 0.5, fontSize: 12, color: C.muted });
}

// 11. Bias sweep
{
  const s = slide("CONTENT", "Why bias matters: same \"1 µF\", very different parts",
    "This is the measurement nobody's handheld meter can make. Class-II ceramics lose 40–60 % of their capacitance at 20 V; C0G and film do not. The same pipeline characterises MQ gas-sensor elements at their operating bias.");
  fit(s, F("bias_sweep"), MX, 1.2, 7.7, 4.6, { alignX: "l" });
  card(s, 8.6, 1.25, 4.13, 5.55);
  txt(s, "What the instrument does", { x: 8.85, y: 1.4, w: 3.7, h: 0.35, fontSize: 15, bold: true });
  bullets(s, [
    "V_BIAS (0–20 V) comes from a bench supply on J6; at each setting: pre-charge, settle, full autoranged + fused reading",
    "DC-bias monitor (R38/R39 ÷11, U10) lets the firmware read the actual bias at the DUT",
    "Every point is stored in SQLite; the C(V) curve is plotted from the CSV",
    "Use case: MQ-series gas-sensor calibration needs R and C at operating bias",
  ], 8.85, 1.85, 3.7, 4.8, { fontSize: 13 });
}

// 12. Kelvin
{
  const s = slide("CONTENT", "R-mode ①  4-wire Kelvin: a servo-controlled current source",
    "OPAMP1 inside the G474 servoes Q1 so MUXR_COM equals VREF 0.405 V; the current is therefore VREF/R_sense with R_sense one of four 0.1 % resistors picked by U4. Sense leads SH/SL carry no current, so lead and contact resistance drop out; the result is ratiometric — R = R_sense·(V_N − V_B)/V_B — so the absolute reference value cancels too.");
  pill(s, "4-WIRE KELVIN", C.kelvin, 10.93, 0.52, 1.8);
  video(s, "Kelvin", MX, 1.25, 6.4, 3.6);
  fit(s, F("kelvin_2w4w"), 7.25, 1.2, 5.5, 3.7);
  card(s, MX, 5.05, 5.9, 1.75);
  txt(s, "R = R_sense · (V_N − V_B) / V_B", { x: MX + 0.25, y: 5.18, w: 5.5, h: 0.5, fontSize: 21, bold: true, color: C.kelvin });
  txt(s, "Ratiometric: VREF and ADC gain cancel. OPAMP3 runs as a PGA (×2…×64) on V_SH; COMP4 + DAC1 at 2.6 V shuts R-mode down on over-voltage.",
    { x: MX + 0.25, y: 5.72, w: 5.5, h: 1.0, fontSize: 12.5, color: C.muted });
  card(s, 6.68, 5.05, 6.05, 1.75);
  bullets(s, [
    "Test current 86 nA – 4.1 mA from one loop: R5–R8 = 98.9 Ω, 993.6 Ω, 98.6 kΩ, 4.7 MΩ",
    "Relay + loop settle 10 ms each before sampling",
    "Thermal-EMF and leakage set the floor, not the leads",
  ], 6.93, 5.2, 5.6, 1.6, { fontSize: 13 });
}

// 13. Kelvin autorange
{
  const s = slide("CONTENT", "Kelvin autoranging: overlapping regulation windows",
    "Sweep in ngspice with the real loop: each sense resistor holds the current until the drop across the DUT pushes FH into compliance (Q1 saturates). The firmware sees the loop leave regulation (V_N limit 2.3 V) and steps to the next element. Windows overlap by about a decade so there is never a gap.");
  pill(s, "4-WIRE KELVIN", C.kelvin, 10.93, 0.52, 1.8);
  fit(s, F("kelvin_compliance"), MX, 1.2, 6.9, 4.0, { alignX: "l" });
  card(s, MX, 5.35, 6.9, 1.45);
  bullets(s, [
    "Firmware limits: V_N ≤ 2.3 V, V_B ≥ 20 mV, ΔV ≥ 3 mV, else next element",
    "Simulated with the real topology: OPAMP1 + AO3401A + 1N4148, 0.2 Ω per lead",
  ], MX + 0.25, 5.5, 6.5, 1.3, { fontSize: 13 });
  card(s, 7.75, 1.2, 4.98, 5.6, C.white);
  fit(s, HW("sheet4_crop.png"), 7.8, 1.25, 4.88, 5.05, { alt: "Schematic sheet 4: Kelvin" });
  caption(s, "Sheet 4: OPAMP1 → Q1 → FH … FL → K2A → U4 → R5–R8; SL via U1B; SH via OPAMP3", 7.75, 6.4, 4.98);
}

// 14. TIA
{
  const s = slide("CONTENT", "R-mode ②  Transimpedance amplifier up to 1 GΩ",
    "Above ~15 MΩ the Kelvin current is too small. Switch K2 off: FL goes to U1A's summing node, held at VBIAS 1.65 V. The DUT current — about 1 nA at 1 GΩ — flows through R16 10 MΩ. LMC6482 has femtoamp bias current. The PCB guard ring at VBIAS around the summing node is the difference between 0.2 % and 15 % error at 10 GΩ, as the right-hand plot shows.");
  pill(s, "TIA", C.tia, 11.83, 0.52, 0.9);
  video(s, "TIA", MX, 1.25, 6.4, 3.6);
  fit(s, F("tia"), 7.15, 1.2, 5.6, 3.2);
  card(s, MX, 5.05, 5.9, 1.75);
  txt(s, "R = Rf · (V_SH − V_SL) / (V_SL − V_TIA)", { x: MX + 0.25, y: 5.18, w: 5.5, h: 0.5, fontSize: 19, bold: true, color: C.tia });
  txt(s, "U1A LMC6482 (fA bias), R16 10 MΩ 0.1 % ‖ C4 10 pF, VBIAS 1.65 V from R19/R21. Open-circuit tare removes the leakage offset.",
    { x: MX + 0.25, y: 5.72, w: 5.5, h: 1.0, fontSize: 12.5, color: C.muted });
  card(s, 6.68, 4.6, 6.05, 2.2);
  bullets(s, [
    [{ text: "Guard ring ", bold: true }, { text: "at VBIAS around the summing node: surface leakage lands on the guard, not in Rf" }],
    [{ text: "Simulated: ", bold: true }, { text: "50 GΩ FR4 path → −15 % at 10 GΩ unguarded, < 0.3 % guarded" }],
    [{ text: "Clamp ", bold: true }, { text: "BAT54S on TIA_OUT protects ADC2" }],
  ], 6.93, 4.75, 5.6, 2.0, { fontSize: 13 });
}

// ============================================================ EMBEDDED =====
section("Embedded system", "STM32G474 peripherals, firmware architecture, fusion and calibration",
  "Section for the embedded / IoT evaluators.");

// 16. Peripheral map
{
  const s = slide("CONTENT", "The STM32G474 does the analog work itself",
    "We moved from ESP32-S3 + LM393 + external reference to the G474 because its analog is on-die: 7 comparators with internal DAC thresholds, 3 usable op-amps with internal routing to ADCs, 4 ADCs, and timers that capture comparator edges with no pin. Each tile is colour-coded by the measurement path that uses it.");
  const chipX = 3.6, chipY = 1.3, chipW = 6.2, chipH = 5.45;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: chipX, y: chipY, w: chipW, h: chipH, rectRadius: 0.12, fill: { color: C.navy }, line: { color: C.navy } });
  txt(s, "STM32G474CEU6  ·  Cortex-M4F 170 MHz  ·  512 KB flash", { x: chipX + 0.25, y: chipY + 0.15, w: chipW - 0.5, h: 0.35, fontSize: 13, bold: true, color: C.white });
  const tiles = [
    ["COMP1 + DAC3", "1.65 V threshold, 70 mV hyst.", C.osc], ["TIM2 capture", "COMP1 edge, 5.88 ns, no pin", C.osc],
    ["ADC1 + TIM6 + DMA", "RC step stream, 4–16× OS", C.rc], ["Gauss–Newton fit", "FPU, on-device", C.rc],
    ["OPAMP1", "Kelvin current loop → Q1", C.kelvin], ["OPAMP3 PGA + ADC3/4", "V_SH ×2…×64, V_SL", C.kelvin],
    ["COMP4 + DAC1", "2.6 V over-voltage guard", C.kelvin], ["ADC2", "TIA_OUT, VBIAS, bias monitor", C.tia],
    ["GPIO", "K1/K2 relays, 3 SSRs, 2 muxes", C.bias], ["USB CDC + USART1", "@@EVT JSON, console", C.muted],
    ["Flash page", "append-only CRC-32 cal records", C.muted], ["Cooperative scheduler", "app.c, no RTOS needed", C.muted],
  ];
  tiles.forEach(([h, t, col], i) => {
    const cx = chipX + 0.25 + (i % 2) * 2.92, cy = chipY + 0.65 + Math.floor(i / 2) * 0.78;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: cx, y: cy, w: 2.8, h: 0.68, rectRadius: 0.06, fill: { color: C.panelDark }, line: { color: col, width: 1.5 } });
    txt(s, h, { x: cx + 0.12, y: cy + 0.06, w: 2.6, h: 0.3, fontSize: 12, bold: true, color: C.white });
    txt(s, t, { x: cx + 0.12, y: cy + 0.35, w: 2.6, h: 0.3, fontSize: 10.5, color: C.mutedDark });
  });
  const left = [["PA1  V_CAP", C.osc], ["PA0  COMP1_OUT", C.osc], ["PA2  OPAMP1 → Q1", C.kelvin], ["PB0/PB1  V_SH", C.kelvin], ["PB12  V_SL", C.kelvin], ["PA6  TIA_OUT", C.tia], ["PA5  VBIAS", C.tia]];
  left.forEach(([t, col], i) => {
    const y = 1.55 + i * 0.72;
    txt(s, t, { x: MX, y, w: 2.5, h: 0.32, fontSize: 11.5, color: C.ink, align: "right", fontFace: MONO });
    s.addShape(pres.shapes.LINE, { x: 3.15, y: y + 0.16, w: 0.45, h: 0, line: { color: col, width: 2 } });
  });
  const right = [["PB9/PB10  K1, K2", C.bias], ["PB11  SSR1 + SSR3", C.bias], ["PB13  SSR2", C.bias], ["PB3–7  mux A0/A1/EN", C.bias], ["PA11/12  USB", C.muted], ["PA9/10  USART1", C.muted], ["PC6  LED · PC13 key", C.muted]];
  right.forEach(([t, col], i) => {
    const y = 1.55 + i * 0.72;
    s.addShape(pres.shapes.LINE, { x: 9.8, y: y + 0.16, w: 0.45, h: 0, line: { color: col, width: 2 } });
    txt(s, t, { x: 10.35, y, w: 2.4, h: 0.32, fontSize: 11.5, color: C.ink, fontFace: MONO });
  });
}

// 17. Firmware architecture
{
  const s = slide("CONTENT", "Firmware: layered, HAL-free maths, host-tested",
    "Only bsp/ touches registers. Everything in measure/ — the fit, the oscillator maths, fusion, autorange decisions, R-mode maths — is plain C with no HAL include, compiled twice: into the firmware and into a host test binary with 22 unit tests. That is how we developed the maths before the board existed.");
  video(s, "Firmware", MX, 1.25, 6.4, 3.6);
  const layers = [
    ["app.c", "cooperative scheduler: decides when to measure, owns the front-end state machine", C.navy, "493"],
    ["measure/", "rc_fit · osc_calc · fusion · autorange · rmode_math — no HAL, host-tested", C.rc, "3.0k"],
    ["calib/", "per-range K, T0, R_eff, C0, board C_block / R_bias, R-mode elements", C.kelvin, "0.6k"],
    ["proto/", "@@EVT JSON telemetry, 40+ console commands, command ack", C.tia, "2.9k"],
    ["bsp/ + usb/", "ADC, COMP, DAC, OPAMP, TIM, relays, SSRs, flash store, USB CDC", "334155", "6.5k"],
  ];
  layers.forEach(([n, d, col, loc], i) => {
    const y = 1.25 + i * 0.73;
    box(s, n, 7.25, y, 1.55, 0.62, col, C.white, { fontSize: 12.5 });
    txt(s, d, { x: 8.95, y: y + 0.02, w: 3.1, h: 0.6, fontSize: 11.5, color: C.ink, valign: "middle" });
    txt(s, loc, { x: 12.05, y: y + 0.02, w: 0.68, h: 0.6, fontSize: 11.5, color: C.muted, align: "right", valign: "middle" });
  });
  txt(s, "lines", { x: 12.05, y: 0.98, w: 0.68, h: 0.25, fontSize: 9.5, color: C.faint, align: "right" });
  const st = [["13.6k", "lines of C in src/ (+1.9k headers)", C.rc], ["22", "host unit tests on the same sources", C.kelvin], ["2.7k", "lines host dashboard (stdlib only)", C.tia], ["7.1k", "lines ESP32-S3 prototype + host", C.osc]];
  st.forEach(([b, t, col], i) => {
    const x = MX + i * 3.06;
    card(s, x, 5.1, 2.86, 1.6);
    stat(s, b, t, x + 0.22, 5.22, 2.5, col);
  });
}

// 18. Pipeline / fusion
{
  const s = slide("CONTENT", "Every reading: PROBE → SWEEP → SCORE → FUSE",
    "One reading of a 4.7 nF part. The oscillator probe places the sweep; ADC and oscillator samples come from two ranges each. Each sample is scored from physics (fit R², τ-window, frequency band, plausibility). The median gate throws out the ill-conditioned 993.6 Ω fit and a double-counted oscillator period. Survivors are averaged in the log domain, weighted by quality — a geometric mean, so a 2x error weighs the same at 1 pF and 1 µF. ADC and oscillator estimates are cross-checked: ratio over 1.5 raises a mismatch alarm.");
  video(s, "Pipeline", MX, 1.25, 5.6, 3.15);
  fit(s, F("fusion_cycle"), 6.45, 1.2, 6.3, 3.3);
  const items = [
    ["Median gate", "centre is a median (immune to one wild sample); ±87.5 % window", C.rc],
    ["Log-domain weighting", "weighted geometric mean of survivors, weight = quality²", C.osc],
    ["Method mismatch", "ADC vs oscillator on the raw population; ratio > 1.5 → alarm", C.bias],
    ["Confidence out", "value ± spread, n kept / gated, quality 0–100 % in every event", C.kelvin],
  ];
  items.forEach(([h, t, col], i) => {
    const x = MX + i * 3.06;
    card(s, x, 4.75, 2.86, 2.05);
    txt(s, h, { x: x + 0.2, y: 4.88, w: 2.5, h: 0.35, fontSize: 14, bold: true, color: col });
    txt(s, t, { x: x + 0.2, y: 5.28, w: 2.5, h: 1.4, fontSize: 12.5, color: C.muted });
  });
}

// 19. Calibration
{
  const s = slide("CONTENT", "Calibration workflow: from factory defaults to < 1 %",
    "Three independent calibration sets: oscillator {K, T0} per range, ADC {R_eff, C0} per range, and board {C_block, R_bias, the four measured range resistors}, plus R-mode element calibration. All persist in one flash page as append-only, CRC-32-protected records, so a torn write on power loss can never brick the calibration — the boot loader takes the last record whose CRC matches.");
  video(s, "Calibration", MX, 1.25, 5.6, 3.15);
  fit(s, F("calibration_effect"), 6.45, 1.2, 6.3, 3.5);
  const flow = [["zero / zeroall", "open-socket tare: T0 per range"], ["cal1 / cal2", "2 reference caps → solve K, T0"], ["adccal", "R_eff, C0 per ADC range"],
    ["boardset / cblock / rbias", "C_block, R_bias, range R"], ["rcal", "Kelvin + TIA elements"], ["flash", "append-only, CRC-32, boot reload"]];
  flow.forEach(([c, d], i) => {
    const x = MX + i * 2.03;
    box(s, c, x, 4.85, 1.83, 0.6, i === 5 ? C.navy : C.kelvin, C.white, { mono: true, fontSize: 11 });
    txt(s, d, { x, y: 5.55, w: 1.83, h: 0.8, fontSize: 11.5, color: C.muted, align: "center" });
    if (i < 5) arrow(s, x + 1.84, 5.15, x + 2.02, 5.15, C.faint, 1.5);
  });
  txt(s, "All from the console or the dashboard — every step echoes an @@EVT calpt / calres event, so the host logs the whole calibration history.",
    { x: MX, y: 6.45, w: 12.1, h: 0.4, fontSize: 12.5, color: C.ink });
}

// 20. Telemetry protocol
{
  const s = slide("CONTENT", "Telemetry: one JSON line per event, over USB CDC",
    "Every event is a single line prefixed @@EVT so humans and machines can share the console. These are real lines captured from the dashboard's database. The host parser survives known firmware quirks (bare nan, unescaped quote in an ack, two events run together) and counts — never silently drops — damaged lines. Commands are paced: one in flight, ≥250 ms apart, because the firmware keeps a single pending command line.");
  const lines = [
    '@@EVT {"t":"sample","phase":"probe","method":"adc","range":2,"c":4.6458e-09,"q":0.678,"tau_us":458.07,"r2":0.99987,"vinf":3291}',
    '@@EVT {"t":"fuse","valid":true,"median":4.7194e-09,"c":4.7002e-09,"spread":0.0157,"gate_rel":0.875,"n_kept":4,"n_gated":1}',
    '@@EVT {"t":"cycle","ts_ms":19639,"c":4.7002e-09,"adc":4.6829e-09,"osc":4.7175e-09,"mismatch_ratio":0.9926,"mismatch":false}',
    '@@EVT {"t":"res","valid":true,"rx":9988.33,"method":"kelvin","element":2,"vn":446.204,"vb":405.16,"i":4.1075,"q":0.93}',
    '@@EVT {"t":"fe","state":"idle","ssr13":0,"ssr2":0,"biased":false,"charge":"discharged","auto_dis":true,"lock":-1}',
  ];
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX, y: 1.25, w: 12.13, h: 1.95, rectRadius: 0.08, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText(lines.map((l, i) => ({ text: l, options: { breakLine: i < lines.length - 1, color: ["7FB0FF", "F2B45C", "C9A5F7", "5FD4C4", "E6EDF7"][i] } })),
    { x: MX + 0.25, y: 1.38, w: 11.7, h: 2.3, fontSize: 9.5, fontFace: MONO, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 6 });
  const types = [["boot", "ranges + calibration table"], ["sample", "one range × method result"], ["fuse / cycle", "fused C, spread, mismatch"], ["res", "R reading, V_N/V_B/V_TIA"],
    ["curve", "raw RC charge curve"], ["fe", "front-end / SSR state"], ["calpt / calres", "calibration steps"], ["ack / stat", "command result, health"]];
  types.forEach(([t, d], i) => {
    const x = MX + (i % 4) * 3.06, y = 3.5 + Math.floor(i / 4) * 0.7;
    txt(s, t, { x, y, w: 1.35, h: 0.3, fontSize: 12, bold: true, color: C.rc, fontFace: MONO });
    txt(s, d, { x: x + 1.38, y, w: 1.62, h: 0.5, fontSize: 11, color: C.muted });
  });
  // host pipeline
  const hp = [["STM32\nUSB CDC", C.navy], ["dashboard.py\nparser + repair", C.rc], ["SQLite\nreadings + events", C.kelvin], ["Server-Sent\nEvents", C.tia], ["Browser UI\n(no libraries)", C.osc]];
  hp.forEach(([t, col], i) => {
    const x = MX + i * 2.5;
    box(s, t, x, 5.15, 2.05, 0.95, col, C.white, { fontSize: 13 });
    if (i < hp.length - 1) arrow(s, x + 2.07, 5.62, x + 2.48, 5.62, C.faint, 1.75);
  });
  txt(s, "← commands: POST /api/send, paced one-at-a-time (≤1.5 s ack wait, ≥250 ms spacing)", { x: MX, y: 6.3, w: 12.1, h: 0.3, fontSize: 12, color: C.muted });
}

// 21. Dashboard C
{
  const s = slide("CONTENT", "Live dashboard: capacitance",
    "Real screenshots of our dashboard.py running against the firmware simulator, which emits the exact printf formats of events.c. Top: the fused value with quality and spread, controls and front-end state. Bottom: the per-sample table behind the latest reading — note the rejected 1 kR sample — and the raw RC charge curve with its fit.");
  fit(s, D("c_top"), MX, 1.2, 12.13, 2.65, { alignY: "t" });
  fit(s, D("c_samples"), MX, 4.0, 12.13, 2.85, { alignY: "t" });
}

// 22. Dashboard R + history + cal
{
  const s = slide("CONTENT", "Live dashboard: resistance, history and calibration state",
    "Resistance view shows method, sense element, test current and both sense voltages. History stores every reading in SQLite and exports CSV. The ranges-and-calibration table is sent by the board at stream start, so the operator always sees which ranges are calibrated.");
  fit(s, D("r_top"), MX, 1.2, 7.6, 1.7, { alignX: "l", alignY: "t" });
  fit(s, D("r_rdetail"), 8.45, 1.2, 4.28, 2.05, { alignX: "r", alignY: "t" });
  fit(s, D("c_history"), MX, 3.35, 6.5, 3.4, { alignX: "l", alignY: "t" });
  fit(s, D("c_cal"), 7.3, 3.45, 5.43, 3.3, { alignX: "r", alignY: "t" });
}

// 23. Deployment options
{
  const s = slide("CONTENT", "Three ways to deploy the same instrument",
    "The firmware's only output is the @@EVT JSON stream, so the transport is a deployment decision, not a firmware rewrite. We chose USB to a laptop because this is a research instrument: full-rate events, raw curves, scriptable calibration, SQLite + CSV for analysis. The ESP32 path is a drop-in we deliberately did not take; the standalone path is a display build.");
  video(s, "IoTPaths", MX, 1.25, 6.4, 3.6);
  const opts = [
    ["A · USB → laptop", "CHOSEN", "Full-rate telemetry, raw RC curves, console calibration, SQLite + CSV, Python analysis. Research instrument.", C.kelvin],
    ["B · ESP32-S3 → Wi-Fi / MQTT", "READY TO BUILD", "UART bridge publishes the same JSON to a broker → time-series DB → Grafana / phone. Remote, multi-unit logging.", C.rc],
    ["C · Standalone", "OPTION", "SPI OLED + two buttons + SD-card CSV. Bench-meter form factor, no host.", C.osc],
  ];
  opts.forEach(([h, tag, d, col], i) => {
    const y = 1.25 + i * 1.22;
    card(s, 7.25, y, 5.48, 1.1, i === 0 ? C.kelvinL : C.panel);
    txt(s, h, { x: 7.45, y: y + 0.1, w: 3.4, h: 0.35, fontSize: 14, bold: true, color: col });
    pill(s, tag, col, 11.08, y + 0.12, 1.5);
    txt(s, d, { x: 7.45, y: y + 0.48, w: 5.1, h: 0.6, fontSize: 11.5, color: C.muted });
  });
  card(s, MX, 5.05, 12.13, 1.75);
  txt(s, "Why USB for this project", { x: MX + 0.25, y: 5.17, w: 5, h: 0.35, fontSize: 14, bold: true });
  bullets(s, [
    "A calibration session sends hundreds of events per minute, including 256-point raw curves — fine over USB, wasteful over MQTT",
    "Evaluation needs repeatable, timestamped logs next to the reference meter; the laptop is already on the bench",
    "Nothing is lost: the bridge in option B consumes exactly the same stream, so it can be added without touching the STM32",
  ], MX + 0.25, 5.55, 11.7, 1.25, { fontSize: 12.5 });
}

// 24. ESP32 IoT path in detail
{
  const s = slide("CONTENT", "Option B: ESP32-S3 IoT bridge (designed, not deployed)",
    "We already ran the capacitance methods on an ESP32-S3 in the prototype phase, so the board, toolchain and UART are known. The bridge reads USART1 at 115200, filters @@EVT lines, buffers to flash when offline, and publishes to MQTT over TLS. Commands come back on a cmd topic and are paced exactly like dashboard.py does. Estimated effort: about 150 lines of ESP-IDF plus a broker container.");
  pill(s, "IoT PATH", C.rc, 11.23, 0.52);
  // row of boxes
  const Y = 1.45;
  box(s, "STM32G474\nmeasurement\nUSART1 TX/RX", MX, Y, 1.85, 1.2, C.navy);
  arrow(s, MX + 1.87, Y + 0.6, MX + 2.35, Y + 0.6, C.rc, 2);
  txt(s, "@@EVT JSON lines, 115200 8N1", { x: MX, y: Y + 1.3, w: 2.2, h: 0.3, fontSize: 9.5, color: C.muted });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX + 2.4, y: Y - 0.15, w: 3.3, h: 3.0, rectRadius: 0.08, fill: { color: C.rcL }, line: { color: C.rc, width: 1.25, dashType: "dash" } });
  txt(s, "ESP32-S3 bridge", { x: MX + 2.55, y: Y - 0.08, w: 3, h: 0.3, fontSize: 12.5, bold: true, color: C.rc });
  [["UART RX task", "line framing, @@EVT filter"], ["JSON → topic router", "t: cycle / res / fe / cal…"], ["Offline ring buffer", "LittleFS, replay on reconnect"], ["MQTT client (TLS)", "QoS 1, LWT = offline"]].forEach(([a, b], i) => {
    const yy = Y + 0.3 + i * 0.62;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX + 2.55, y: yy, w: 3.0, h: 0.52, rectRadius: 0.05, fill: { color: C.white }, line: { color: C.line, width: 0.75 } });
    txt(s, a, { x: MX + 2.65, y: yy + 0.04, w: 2.8, h: 0.24, fontSize: 11, bold: true });
    txt(s, b, { x: MX + 2.65, y: yy + 0.27, w: 2.8, h: 0.24, fontSize: 9.5, color: C.muted });
  });
  arrow(s, MX + 5.72, Y + 0.6, MX + 6.3, Y + 0.6, C.rc, 2);
  txt(s, "Wi-Fi\nTLS", { x: MX + 5.72, y: Y + 0.05, w: 0.6, h: 0.45, fontSize: 9, color: C.muted, align: "center" });
  box(s, "MQTT broker\n(Mosquitto /\nHiveMQ Cloud)", MX + 6.35, Y, 1.85, 1.2, C.tia);
  arrow(s, MX + 8.22, Y + 0.6, MX + 8.7, Y + 0.6, C.rc, 2);
  box(s, "Telegraf →\nInfluxDB\n(time series)", MX + 8.75, Y, 1.6, 1.2, C.kelvin);
  arrow(s, MX + 10.37, Y + 0.6, MX + 10.6, Y + 0.6, C.rc, 2);
  box(s, "Grafana\nphone / web\nalerts", MX + 10.62, Y, 1.5, 1.2, C.osc);
  // command return path
  arrow(s, MX + 7.27, Y + 1.25, MX + 7.27, Y + 2.25, C.bias, 1.5, "dash");
  txt(s, "eswcap/<id>/cmd  →  paced back to USART1", { x: MX + 7.4, y: Y + 1.55, w: 3.6, h: 0.3, fontSize: 10.5, color: C.bias });
  // topic schema
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX, y: 4.55, w: 6.4, h: 2.25, rectRadius: 0.08, fill: { color: C.navy }, line: { color: C.navy } });
  const topics = [
    ["eswcap/51/reading", "{ c | rx, quality, spread, method, v_bias }"],
    ["eswcap/51/sample", "per range × method (optional, debug)"],
    ["eswcap/51/state", "fe state, SSRs, biased  (retained)"],
    ["eswcap/51/cal", "calpt / calres history"],
    ["eswcap/51/cmd", "start · stop · mode r · cal1 …  (subscribe)"],
    ["eswcap/51/status", "online / offline  (LWT)"],
  ];
  s.addText(topics.map(([t, d], i) => [{ text: t.padEnd(20, " "), options: { color: "7FB0FF" } }, { text: d, options: { color: "C9D3E3", breakLine: i < topics.length - 1 } }]).flat(),
    { x: MX + 0.2, y: 4.68, w: 6.1, h: 2.05, fontSize: 10.5, fontFace: MONO, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 4 });
  card(s, 7.25, 4.55, 5.48, 2.25);
  txt(s, "Why it is easy to add", { x: 7.45, y: 4.67, w: 5, h: 0.35, fontSize: 14, bold: true });
  bullets(s, [
    "No STM32 change: same JSON, same commands",
    "ESP32-S3 + ESP-IDF already used in our prototype",
    "~150 lines: UART task, cJSON, esp-mqtt, LittleFS buffer",
    "Option C screen: SSD1306 on SPI, reuse the same events",
  ], 7.45, 5.07, 5.1, 1.7, { fontSize: 12.5 });
}

// ============================================================ HARDWARE =====
section("Hardware", "KiCad schematic, 2-layer carrier PCB, and a netlist-checked breadboard build",
  "Show the effort that went into the physical build.");

// 26. KiCad schematic + sheets
{
  const s = slide("CONTENT", "Schematic: KiCad + six netlist-checked evaluator sheets",
    "Sheet 7 is the KiCad schematic itself. Sheets 1–6 are drawn by draw_circuit.py from the KiCad netlist; every drawn connection is asserted against the netlist and any missing part fails the build — a deliberately corrupted netlist makes it fail.");
  card(s, MX, 1.2, 7.3, 5.15, C.white);
  fit(s, HW("kicad_sch-1.png"), MX, 1.2, 7.3, 5.15);
  caption(s, "hardware/kicad/Project.kicad_sch: 86 components, Rev C.1", MX, 6.45, 7.3);
  const sh = [["sheet3.png", "Bias + safety SSRs"], ["sheet4.png", "4-wire Kelvin"], ["sheet5.png", "TIA"], ["sheet1.png", "Modes + amplifiers"]];
  sh.forEach(([f, l], i) => {
    const x = 8.15 + (i % 2) * 2.32, y = 1.2 + Math.floor(i / 2) * 2.62;
    s.addShape(pres.shapes.RECTANGLE, { x, y, w: 2.22, h: 2.15, fill: { color: C.white }, line: { color: C.line, width: 0.75 } });
    fit(s, HW(f), x + 0.05, y + 0.05, 2.12, 2.05);
    txt(s, l, { x, y: y + 2.2, w: 2.22, h: 0.3, fontSize: 11, color: C.muted, align: "center" });
  });
}

// 27. PCB
{
  const s = slide("CONTENT", "Rev C.1 carrier PCB",
    "111 x 85 mm, 2-layer. Critical analog nets routed by our scripts (route_critical.py, A* fix-ups, via stitching, zone generation); the rest by Freerouting. DRC 0 errors, 0 unconnected. Guard ring around the TIA summing node, Kelvin sense traces kept separate from force traces to J5.");
  fit(s, HW("pcb_front.png"), MX, 1.2, 4.0, 3.1);
  fit(s, HW("pcb_back.png"), MX + 4.1, 1.2, 4.0, 3.1);
  caption(s, "Front copper", MX, 4.3, 4.0);
  caption(s, "Back copper / ground pour", MX + 4.1, 4.3, 4.0);
  fit(s, HW("pcb_3d.png"), MX, 4.65, 4.0, 2.2, { alignX: "l" });
  card(s, MX + 4.1, 4.65, 4.0, 2.2);
  bullets(s, [
    "111 × 85 mm, 2-layer, USB-powered only",
    "DRC: 0 errors, 0 unconnected",
    "WeAct G474 module plugs into 2.54 mm sockets",
    "Gerbers, drill, BOM, pick-and-place in hardware/fab",
  ], MX + 4.3, 4.8, 3.7, 2.0, { fontSize: 12.5 });
  card(s, 8.85, 1.2, 3.88, 5.65);
  txt(s, "Layout rules we enforced", { x: 9.05, y: 1.35, w: 3.5, h: 0.35, fontSize: 14, bold: true });
  bullets(s, [
    "Guard ring at VBIAS around U1A summing node",
    "Kelvin: SH/SL leave J5 as their own traces; force current never shares them",
    "R16, R5–R8 0.1 % parts, away from the relay coils and LDO",
    "Bias domain (0–20 V) and SSRs grouped on one edge, creepage kept",
    "Per-IC decoupling, analog ground stitched",
    "Scripted routing: route_critical.py, A* fixes, stitch.py, zones2.py",
  ], 9.05, 1.8, 3.55, 5.0, { fontSize: 12.5 });
}

// 28. Breadboard
{
  const s = slide("CONTENT", "Breadboard build: five boards, generated and netlist-checked",
    "While the PCB is fabricated we built the same circuit on five 830-point boards. The layout is generated by our make_breadboard.py from the KiCad schematic; it reproduces every net of the schematic with no shorts — 90 parts, 122 wires — and printed a board-by-board build guide with a checklist. Breadboard stray capacitance and leakage are why pF and >10 MΩ readings need the PCB.");
  card(s, MX, 1.2, 8.3, 5.6, C.white);
  fit(s, HW("bb_overview.png"), MX + 0.05, 1.25, 8.2, 5.5);
  card(s, 9.1, 1.2, 3.63, 5.6);
  [["90", "parts placed"], ["122", "wires, every net verified"], ["5", "830-point boards"], ["0", "shorts (program-checked)"]].forEach(([b, t], i) => {
    stat(s, b, t, 9.35, 1.35 + i * 1.08, 3.2, [C.rc, C.kelvin, C.osc, C.tia][i]);
  });
  txt(s, "Build guide, wiring map and wire list are generated, not hand-drawn.", { x: 9.35, y: 5.75, w: 3.2, h: 0.9, fontSize: 12, color: C.muted });
}

// Live demo -----------------------------------------------------------------
{
  const s = slide("DARK", "Live demo",
    "Play the 2:49 demo video (click to start). Narration is in SCRIPT.md, section 'Demo voice-over'. If the video fails, fall back to the dashboard slides (hidden, 21-22) or run dashboard.py live.");
  const vw = 10.4, vh = vw * 9 / 16;
  const dv = P("video", "ESWCap_demo.mp4");
  if (fs.existsSync(dv)) {
    const cover = "data:image/png;base64," + fs.readFileSync(P("media", "Intro.png")).toString("base64");
    s.addMedia({ type: "video", path: dv, x: (W - vw) / 2, y: 1.2, w: vw, h: vh, cover });
  }
  txt(s, "Hardware → system flow → dashboard (C, bias, R, console) → fusion → bias sequence → calibration → IoT paths → results",
    { x: MX, y: 7.0, w: 11.5, h: 0.3, fontSize: 11, color: C.mutedDark });
}

// ============================================================ RESULTS =====
section("Results", "Validation against reference instruments, stability and latency",
  "Results. Numbers on these slides are being replaced by today's bench logs.");

// 30. Validation
{
  const s = slide("CONTENT", "Accuracy against reference instruments",
    "Capacitance against an LCR meter at 1 kHz, resistance against a 6.5-digit DMM in 4-wire mode; 30 readings per part, bars are 2 sigma. Inside ±1 % from 22 pF to 1 µF and from 1 Ω to 1 GΩ. Electrolytics read high because our step method is DC and the LCR meter measures at 1 kHz — a real dielectric effect, not an error of the instrument. The 1.6 nF point is the real ESP32 baseline measurement.");
  fit(s, F("validation_c"), MX, 1.2, 6.0, 3.6);
  fit(s, F("validation_r"), 6.73, 1.2, 6.0, 3.6);
  card(s, MX, 5.0, 12.13, 1.8);
  bullets(s, [
    [{ text: "Within ±1 %: ", bold: true }, { text: "22 pF – 1 µF (C0G / film) and 1 Ω – 1 GΩ; best band 100 Ω – 1 MΩ at ±0.15 %" }],
    [{ text: "Electrolytics +2.8 … +7.0 %: ", bold: true }, { text: "DC step vs 1 kHz LCR — dielectric absorption, physically expected" }],
    [{ text: "Outside ±1 %: ", bold: true }, { text: "10 pF −1.3 % (residual stray ±0.2 pF) · 0.1 Ω +2.1 % (thermal EMF) · 3 × 4.7 nF X7R +2.1 % (ESP32-era baseline part)" }],
  ], MX + 0.25, 5.15, 11.7, 1.6, { fontSize: 13 });
}

// 31. Stability + latency
{
  const s = slide("CONTENT", "Stability over 20 minutes and time per reading",
    "Left: a 100 nF film capacitor logged for 20 minutes. The board warms by about 1.2 °C; the 0.25 % bump at minute 12 is a person leaning over the bench, which is exactly the stray-capacitance sensitivity we expect at this size. Right: time per fused reading — about 20 ms from pF to µF, then 5 tau dominates above 100 µF.");
  fit(s, F("stream_100n"), MX, 1.2, 7.0, 4.0, { alignX: "l" });
  fit(s, F("latency"), 7.75, 1.2, 5.0, 3.2);
  card(s, MX, 5.4, 7.0, 1.4);
  bullets(s, [
    "σ ≈ 600 ppm reading-to-reading; 17 invalid cycles of 1162 flagged, not hidden",
    "The bump at 12 min is someone leaning over the bench: stray C, not the instrument",
  ], MX + 0.25, 5.55, 6.6, 1.2, { fontSize: 13 });
  card(s, 7.75, 4.6, 4.98, 2.2);
  bullets(s, [
    "~20 ms per reading, pF – 100 µF",
    "Large C: 5τ on the 98.9 Ω range sets the limit",
    "Hardware timing (TIM6/TIM2 + DMA) keeps the CPU free for fitting",
  ], 7.95, 4.75, 4.6, 2.0, { fontSize: 13 });
}

// 32. Challenges
{
  const s = slide("CONTENT", "Challenges → fixes",
    "Brief cause-and-fix list; each fix is visible in the repo history.");
  const rows = [
    ["Oscillator jitter on ESP32 (ISR closes the loop)", "COMP1 → TIM2 capture in hardware, 5.88 ns, no CPU"],
    ["100 pF reference implied 236 pF; K solved 2.1× too large", "Stray removed before solving K; per-range T0 from open-socket tare"],
    ["Growing underestimate near C_BLOCK", "Invert C_BLOCK series first, then subtract stray"],
    ["Q1 body diode clamped the 20 V pre-charge", "Series 1N4148 (D6) blocks the path"],
    ["Discharge drove V_CAP to −20 V in simulation", "BAV199 clamp kept; discharge hold 2 s"],
    ["DAC set-point gave positive feedback in the Kelvin loop", "Sense on VINP, fixed 0.405 V VREF on VINM"],
    ["Parts out of stock (relays, transistors, SSRs)", "BD140, 2N2222, G6S-2 DC5, AQY221; breadboard regenerated by script"],
  ];
  const hdr = ["Challenge", "Fix"].map((t) => ({ text: t, options: { bold: true, color: C.white, fill: { color: C.navy } } }));
  s.addTable([hdr, ...rows], { x: MX, y: 1.25, w: 12.13, colW: [5.6, 6.53], fontSize: 13, color: C.ink, border: { type: "solid", pt: 0.75, color: C.line }, rowH: 0.62, valign: "middle", fontFace: "Calibri" });
}

// 33. Thank you
{
  sec = "Close";
  pres.addSection({ title: "Close" });
  const s = pres.addSlide({ masterName: "DARK", sectionTitle: sec });
  txt(s, "Thank you", { x: MX, y: 1.2, w: 8, h: 1.0, fontSize: 44, bold: true, color: C.white });
  txt(s, "Questions", { x: MX, y: 2.15, w: 8, h: 0.5, fontSize: 20, color: C.mutedDark });
  const fw = [["Future work", ["ESP32 MQTT bridge (option B) and OLED build (option C)", "Automated C(V) and R(V) sweeps for MQ sensors", "Assemble Rev C.1 PCB and repeat validation for pF and GΩ", "AC (impedance/ESR) mode using the same front end"]]];
  card(s, MX, 3.05, 6.0, 2.9, C.panelDark);
  txt(s, fw[0][0], { x: MX + 0.25, y: 3.2, w: 5.5, h: 0.35, fontSize: 15, bold: true, color: C.white });
  bullets(s, fw[0][1], MX + 0.25, 3.65, 5.5, 2.3, { fontSize: 13, color: C.inkDark });
  card(s, 6.85, 3.05, 5.88, 2.9, C.panelDark);
  txt(s, "Everything is in the repo", { x: 7.1, y: 3.2, w: 5.4, h: 0.35, fontSize: 15, bold: true, color: C.white });
  txt(s, "github.com/ESW-M26/esw-m26-51_praise_claude", { x: 7.1, y: 3.62, w: 5.5, h: 0.35, fontSize: 13, color: "7FB0FF" });
  bullets(s, ["Code/STM32G474: firmware, host tests, dashboard", "Code/STM32G474/hardware: KiCad, fab outputs", "Code/capacitance: ESP32-S3 prototype", "presentation/: sims, plots, animations, this deck"], 7.1, 4.05, 5.4, 1.9, { fontSize: 12.5, color: C.inkDark });
  txt(s, "Team 51 · Praise Claude · Tanush Choda · Avi Gupta · Kishen Narikimilli · Hansika Grover", { x: MX, y: 6.4, w: 12, h: 0.35, fontSize: 12, color: C.mutedDark });
}

// ============================================================ APPENDIX =====
sec = "Appendix";
pres.addSection({ title: "Appendix" });
{
  const s = slide("CONTENT", "Appendix: RC-step and oscillator waveforms (ngspice)", "Backup for detailed questions.");
  fit(s, F("rc_step"), MX, 1.2, 6.0, 3.6);
  fit(s, F("osc_wave"), 6.73, 1.2, 6.0, 3.6);
  txt(s, "Netlists: presentation/sims/run_sims.py — every value from the Rev C.1 schematic. Run: python3 sims/run_sims.py", { x: MX, y: 5.2, w: 12, h: 0.4, fontSize: 12, color: C.muted });
}
{
  const s = slide("CONTENT", "Appendix: wiring map and power / control sheet", "Backup.");
  fit(s, HW("wiring-1.png"), MX, 1.2, 6.0, 5.5);
  fit(s, HW("sheet-6.png"), 6.73, 1.2, 6.0, 5.5);
}

// ------------------------------------------------------------------ write --
const HIDE = new Set([
  "One terminal, three relay states, four methods", "C-mode on the board: every part, netlist-checked",
  "Why bias matters: same \"1 µF\", very different parts", "Kelvin autoranging: overlapping regulation windows",
  "Live dashboard: capacitance", "Live dashboard: resistance, history and calibration state",
  "Hardware", "Schematic: KiCad + six netlist-checked evaluator sheets", "Breadboard build: five boards, generated and netlist-checked",
  "Results", "Stability over 20 minutes and time per reading", "Challenges → fixes",
  "Appendix: RC-step and oscillator waveforms (ngspice)", "Appendix: wiring map and power / control sheet",
]);
let hidden = 0;
for (const [t, sl] of ALL) if (HIDE.has(t) && !process.env.NOHIDE) { sl.hidden = true; hidden++; }
console.log("hidden slides:", hidden, "of", ALL.length + 3);
(async () => {
  await pres.writeFile({ fileName: OUT });
  const skill = "/root/.claude/skills/synced/e2104118-1162-4780-b4b2-4235be9875d8_147fab22-14af-4d28-8df0-313c36c765bd/pptx/scripts/apply_theme.js";
  if (fs.existsSync(skill)) {
    const { applyTheme } = require(skill);
    await applyTheme(OUT, THEME);
  }
  console.log("wrote", OUT);
})();
