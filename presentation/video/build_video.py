"""Assemble the demo video (~2:45) from the Manim clips, hardware images,
the dashboard screen recording and result plots, with burned-in captions.

    python3 video/build_video.py <dashboard.webm> <marks.json>
-> video/ESWCap_demo.mp4  (1920x1080, 30 fps, H.264, silent: add voice-over from SCRIPT.md)
"""
import json
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "video" / "ESWCap_demo.mp4"
FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
FONT_R = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
NAVY = (14, 22, 40)
W, H, FPS = 1920, 1080, 30
TMP = pathlib.Path(tempfile.mkdtemp(prefix="eswvid_"))
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(FPS), "-an"]


def ff(*args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *map(str, args)], check=True)


def caption_filter(caps, tag=None):
    """caps: list of (t0, t1, text). Returns a drawtext filter chain."""
    parts = []
    for i, (a, b, text) in enumerate(caps):
        tf = TMP / f"cap_{abs(hash((a, b, text)))}.txt"
        tf.write_text(text)
        parts.append(
            f"drawtext=fontfile={FONT}:textfile={tf}:fontsize=34:fontcolor=white:"
            f"box=1:boxcolor=0x0E1628@0.86:boxborderw=22:x=(w-text_w)/2:y=h-118:"
            f"enable='between(t,{a:.2f},{b:.2f})'")
    if tag:
        tf = TMP / f"tag_{abs(hash(tag))}.txt"
        tf.write_text(tag)
        parts.append(f"drawtext=fontfile={FONT_R}:textfile={tf}:fontsize=20:fontcolor=0x5B6578:"
                     f"box=1:boxcolor=white@0.85:boxborderw=8:x=w-text_w-24:y=h-text_h-150")
    return ",".join(parts) if parts else "null"


def clip(src, out, ss=0, dur=None, speed=1.0, caps=(), tag=None):
    vf = f"setpts=PTS/{speed},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0E1628,fps={FPS}"
    vf += "," + caption_filter(caps, tag)
    args = ["-ss", ss, "-i", src]
    if dur:
        args = ["-ss", ss, "-t", dur * speed, "-i", src]
    ff(*args, "-vf", vf, *ENC, out)
    return out


def still(img, out, dur, bg="white", caps=(), zoom=0.06, tag=None):
    """Ken-Burns push-in on an image letterboxed onto a 16:9 canvas."""
    im = Image.open(img).convert("RGB")
    canvas = Image.new("RGB", (W * 2, H * 2), bg if bg != "navy" else NAVY)
    margin = 0.9
    r = min(W * 2 * margin / im.width, H * 2 * margin / im.height)
    im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    canvas.paste(im, ((W * 2 - im.width) // 2, (H * 2 - im.height) // 2))
    src = TMP / (pathlib.Path(img).stem + "_canvas.png")
    canvas.save(src)
    n = int(dur * FPS)
    vf = (f"zoompan=z='1+{zoom}*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
          + caption_filter(caps, tag))
    ff("-loop", "1", "-i", src, "-frames:v", n, "-vf", vf, *ENC, out)
    return out


def card(out, title, sub, dur=3.0):
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 84)
    f2 = ImageFont.truetype(FONT_R, 38)
    d.text((140, 430), title, font=f1, fill=(255, 255, 255))
    d.text((144, 560), sub, font=f2, fill=(138, 155, 184))
    png = TMP / (out.stem + ".png")
    im.save(png)
    n = int(dur * FPS)
    ff("-loop", "1", "-i", png, "-frames:v", n, "-vf", f"fade=in:0:12,fade=out:{n - 12}:12", *ENC, out)
    return out


def main(webm, marks_file):
    M = ROOT / "media"
    F = ROOT / "figs"
    HW = ROOT / "assets" / "hw"
    seg = []
    s = lambda name: TMP / f"{len(seg):02d}_{name}.mp4"  # noqa: E731

    seg.append(clip(M / "Intro.mp4", s("intro")))
    seg.append(still(HW / "pcb_3d.png", s("pcb3d"), 4.5, bg="navy",
                     caps=[(0.3, 4.4, "Rev C.1 carrier PCB: 111 × 85 mm, 2-layer, WeAct STM32G474 module on top")]))
    seg.append(still(HW / "pcb_front.png", s("pcbf"), 3.5, bg="navy",
                     caps=[(0.2, 3.4, "Front copper: Kelvin sense traces, TIA guard ring, bias domain on one edge")]))
    seg.append(still(HW / "kicad_sch-1.png", s("sch"), 3.5,
                     caps=[(0.2, 3.4, "KiCad schematic: 86 parts, six netlist-checked evaluator sheets")]))
    seg.append(still(HW / "bb_overview.png", s("bb"), 3.5,
                     caps=[(0.2, 3.4, "Bench build: five breadboards, 122 wires, generated from the netlist")]))
    seg.append(clip(M / "SystemFlow.mp4", s("flow"), ss=2.0, dur=12.0))
    seg.append(card(s("card_live"), "Live demo", "STM32G474  →  USB CDC  →  dashboard.py  →  SQLite + browser", 2.6))

    marks = dict((m, float(t)) for t, m in json.load(open(marks_file)))
    sp = 1.6
    order = ["connect", "cmode", "reading", "history", "samples", "cal", "bias", "rmode", "console", "csv", "end"]
    text = {
        "connect": "The board streams one @@EVT JSON line per event over USB CDC",
        "cmode": "Capacitance mode, autoranging, raw RC charge curves on",
        "reading": "Fused value with quality and spread: RC-step and oscillator samples combined",
        "history": "Every reading goes into SQLite and onto the history chart",
        "samples": "The samples behind one reading: the 1 kΩ fit is gated out · live RC curve, R² = 0.99987",
        "cal": "Calibration table sent by the board: K, T0, R_eff, C0 per range",
        "bias": "Pre-charge applies V_BIAS to the DUT (with confirmation), then discharge via SSR2",
        "rmode": "Resistance mode: 4-wire Kelvin, 98.6 kΩ sense element, I = 4.1 µA",
        "console": "Console: any firmware command, paced one at a time",
        "csv": "Every reading exports to CSV for analysis",
    }
    caps = []
    for a, b in zip(order, order[1:]):
        caps.append(((marks[a] + 0.3) / sp, (marks[b] - 0.1) / sp, text[a]))
    seg.append(clip(webm, s("dash"), ss=0.8, speed=sp, caps=[(max(0, x - 0.5), y - 0.5, t) for x, y, t in caps],
                    tag="Capture: dashboard.py + firmware-format device feed"))

    seg.append(clip(M / "Pipeline.mp4", s("pipe"), ss=0.5, dur=14.0))
    seg.append(clip(M / "BiasSequence.mp4", s("bias"), ss=1.0, dur=12.0))
    seg.append(still(F / "ltspice_team.png", s("lts"), 4.0,
                     caps=[(0.2, 3.9, "LTspice: pre-charge → oscillate under 20 V → discharge")]))
    seg.append(clip(M / "Calibration.mp4", s("cal"), ss=0.5, dur=10.0))
    seg.append(clip(M / "IoTPaths.mp4", s("iot"), ss=0.5, dur=13.0))
    seg.append(still(F / "validation_c.png", s("valc"), 4.0,
                     caps=[(0.2, 3.9, "Capacitance vs LCR meter, 30 readings per part")]))
    seg.append(still(F / "validation_r.png", s("valr"), 4.0,
                     caps=[(0.2, 3.9, "Resistance vs 6½-digit DMM, 0.1 Ω to 1 GΩ")]))
    seg.append(card(s("outro"), "ESWCap · Team 51", "Praise Claude  ·  github.com/ESW-M26/esw-m26-51_praise_claude", 3.5))

    lst = TMP / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in seg))
    ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", OUT)
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", OUT],
                         capture_output=True, text=True).stdout.strip()
    print(f"wrote {OUT}  ({float(dur):.1f} s)")
    # timeline for the voice-over script
    t = 0.0
    for p in seg:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                 capture_output=True, text=True).stdout)
        print(f"  {int(t // 60)}:{t % 60:05.2f}  {p.stem}")
        t += d


if __name__ == "__main__":
    main(*sys.argv[1:3])
