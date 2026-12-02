"""Build the submission video (<= 10 min) and its script from video/submission_shots.json.

    python3 video/build_submission.py            # video + script
    python3 video/build_submission.py --script   # script only (fast)

Shot types
  manim   media/<src>.mp4 (ss, dur)
  slide   video/slides/slide-NN.png   (render: see SUBMISSION_SCRIPT.md, "Rebuild")
  fig     any PNG under presentation/
  screen  a screen recording under video/ (ss, dur, speed)
  camera  video/camera/<ID>.mp4 if it exists, otherwise a placeholder card that says what to film

Outputs: video/ESWCap_submission.mp4 and SUBMISSION_SCRIPT.md
"""
import json
import pathlib
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_video as bv  # noqa: E402  (shared ffmpeg helpers: clip, still, caption_filter)

ROOT = bv.ROOT
V = ROOT / "video"
SHOTS = json.load(open(V / "submission_shots.json"))
OUT = V / "ESWCap_submission.mp4"
WPS = 2.6  # comfortable narration speed, words per second
SIM_SOURCES = {"dashboard_parts.webm", "dashboard_capture.webm"}
SIM_TAG = "Dashboard driven by sim_device.py · re-record on the bench board"


def tc(t):
    return f"{int(t // 60)}:{int(t % 60):02d}"


def placeholder(shot, out):
    W, H = bv.W, bv.H
    im = Image.new("RGB", (W, H), (24, 20, 12))
    d = ImageDraw.Draw(im)
    d.rectangle([60, 60, W - 60, H - 60], outline=(222, 132, 16), width=6)
    fb = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 62)
    fr = ImageFont.truetype(bv.FONT_R, 36)
    fs = ImageFont.truetype(bv.FONT, 34)
    d.text((130, 120), f"CAMERA SHOT {shot['id']}  ·  {shot['dur']:g} s", font=fb, fill=(245, 176, 70))
    d.text((130, 215), "Placeholder: film this and save it as video/camera/" + shot["id"] + ".mp4", font=fs, fill=(230, 237, 247))
    y = 320
    for line in textwrap.wrap(shot["film"], 86):
        d.text((130, y), line, font=fr, fill=(200, 210, 225))
        y += 52
    if shot.get("caption"):
        d.text((130, H - 190), "On-screen caption: " + shot["caption"], font=fr, fill=(138, 155, 184))
    png = bv.TMP / f"ph_{shot['id']}.png"
    im.save(png)
    n = int(shot["dur"] * bv.FPS)
    bv.ff("-loop", "1", "-i", png, "-frames:v", n, *bv.ENC, out)
    return out


def render(shot, out):
    caps = [(0.3, shot["dur"] - 0.2, shot["caption"])] if shot.get("caption") else []
    t = shot["type"]
    if t == "manim":
        return bv.clip(ROOT / "media" / f"{shot['src']}.mp4", out, ss=shot.get("ss", 0), dur=shot["dur"], caps=caps)
    if t == "slide":
        return bv.still(V / "slides" / f"slide-{shot['slide']:02d}.png", out, shot["dur"], zoom=0.025, caps=caps)
    if t == "fig":
        return bv.still(ROOT / shot["src"], out, shot["dur"], zoom=0.04, caps=caps)
    if t == "screen":
        tag = SIM_TAG if shot["src"] in SIM_SOURCES else None
        return bv.clip(V / shot["src"], out, ss=shot.get("ss", 0), dur=shot["dur"], speed=shot.get("speed", 1.0),
                       caps=caps, tag=tag)
    if t == "camera":
        real = V / "camera" / f"{shot['id']}.mp4"
        if real.exists():
            return bv.clip(real, out, ss=shot.get("ss", 0), dur=shot["dur"], caps=caps)
        return placeholder(shot, out)
    raise ValueError(t)


def visual(shot):
    t = shot["type"]
    return {"manim": f"Animation `{shot.get('src')}`", "slide": f"Slide {shot.get('slide')}",
            "fig": f"Figure `{shot.get('src')}`", "screen": f"Screen rec `{shot.get('src')}` @ {shot.get('ss', 0):g} s",
            "camera": "**CAMERA**"}[t]


def write_script(timeline, total):
    L = []
    L.append("# Submission video: shot-by-shot script\n")
    L.append(f"**Runtime {tc(total)} of the 10:00 limit.** Generated from `video/submission_shots.json` by "
             "`video/build_submission.py`. Edit the JSON (narration, durations, order), not this file, then rebuild.\n")
    L.append("Lines marked ⟨update⟩ quote numbers from the **synthetic** data set (`data/gen_synthetic.py`). "
             "Replace them with what the bench shows when you film. The narration has to match the footage.\n")
    L.append("## Who records what\n")
    L.append("| Kind | Count | Source |\n| --- | --- | --- |")
    kinds = {}
    for _, _, s in timeline:
        kinds.setdefault(s["type"], []).append(s["id"])
    names = {"camera": "you film (phone, 1080p30, landscape)", "screen": "screen recordings (scripts in video/)",
             "manim": "animations (media/)", "slide": "deck slides (video/slides/)", "fig": "plots (figs/)"}
    for k, ids in kinds.items():
        L.append(f"| {k} | {len(ids)} | {names[k]}: {', '.join(ids)} |")
    L.append("")
    sec = None
    for t0, sname, s in timeline:
        if sname != sec:
            sec = sname
            L.append(f"\n## {sname}\n")
            L.append("| Time | Shot | Visual | Narration (voice-over) |\n| --- | --- | --- | --- |")
        words = len(s["say"].replace("⟨update⟩", "").split())
        warn = " ⚠️ long" if words > s["dur"] * WPS else ""
        say = s["say"].replace("|", "/")
        vis = visual(s) + (f"<br>*caption:* {s['caption']}" if s.get("caption") else "")
        L.append(f"| {tc(t0)}–{tc(t0 + s['dur'])} | **{s['id']}** ({s['dur']:g} s, {words} w{warn}) | {vis} | {say} |")
    L.append("\n## Camera shot list (film these)\n")
    for t0, _, s in timeline:
        if s["type"] == "camera":
            L.append(f"- **{s['id']}** ({s['dur']:g} s, at {tc(t0)}): {s['film']}  \n  Save as `video/camera/{s['id']}.mp4`.")
    L.append("""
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
""")
    (ROOT / "SUBMISSION_SCRIPT.md").write_text("\n".join(L))
    print("wrote SUBMISSION_SCRIPT.md")


def main():
    timeline, t = [], 0.0
    for sec in SHOTS["sections"]:
        for s in sec["shots"]:
            timeline.append((t, sec["name"], s))
            t += s["dur"]
    total = t + 2.6 + 3.0  # title card + end card
    assert total <= SHOTS["max_seconds"], f"runtime {total:.0f} s exceeds the limit"
    write_script(timeline, total)
    if "--script" in sys.argv:
        return
    segs = [bv.card(bv.TMP / "000_title.mp4", "ESWCap", "Automated Integrated Sensing  ·  Team 51 · Praise Claude", 2.6)]
    for i, (_, _, s) in enumerate(timeline, 1):
        segs.append(render(s, bv.TMP / f"{i:03d}_{s['id']}.mp4"))
        print(f"  {s['id']:4s} {s['type']:6s} {s['dur']:5.1f} s", flush=True)
    segs.append(bv.card(bv.TMP / "999_end.mp4", "Thank you", "github.com/ESW-M26/esw-m26-51_praise_claude", 3.0))
    lst = bv.TMP / "sub_list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in segs))
    bv.ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", OUT)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", OUT],
                               capture_output=True, text=True).stdout)
    print(f"wrote {OUT} ({tc(dur)})")


if __name__ == "__main__":
    main()
