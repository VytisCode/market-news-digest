"""Rinkų video: epizodo JSON -> vertikalus MP4 su balsu ir subtitrais.

python video/render.py video/episodes/2027-01-01.json            # su balsu (edge-tts)
python video/render.py EPIZODAS.json --silent                    # be balso
python video/render.py EPIZODAS.json --sheet kadrai.png          # tik kadrų apžvalga
"""
import argparse, json, math, subprocess, sys, tempfile, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
VOICE = "lt-LT-LeonasNeural"
INK, GOLD, MUTE, CARD = "#f5efe6", "#e0a84e", "#a99d90", "#332922"
GREEN, RED, GRID = "#8fc295", "#e58a70", "#4a3e35"
_fonts = {}


def font(size, style="Regular"):
    if (size, style) not in _fonts:
        path, index = subprocess.check_output(
            ["fc-match", "-f", "%{file}|%{index}", f"Inter:style={style}"]).decode().split("|")
        f = ImageFont.truetype(path, size, index=int(index) & 0xFFFF)
        try:
            f.set_variation_by_name(style)
        except Exception:
            pass
        _fonts[(size, style)] = f
    return _fonts[(size, style)]


def text(d, x, y, s, size, color=INK, style="Regular", anchor="ls"):
    d.text((x, y), s, font=font(size, style), fill=color, anchor=anchor)


def background():
    g = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / H
        g.putpixel((0, y), (int(42 - 18 * t), int(32 - 13 * t), int(27 - 10 * t)))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((500, -300, 1400, 600), fill=60)
    return Image.composite(Image.new("RGB", (W, H), (170, 115, 60)), g.resize((W, H)),
                           glow.filter(ImageFilter.GaussianBlur(170)))


BASE = None


def pct(v):
    if v is None:
        return "–"
    return ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):.1f} %".replace(".", ",")


def color(v):
    return MUTE if not v else GREEN if v > 0 else RED


def heading(d, sc):
    d.rectangle((80, 150, 150, 158), fill=GOLD)
    y = 250
    for line in textwrap.wrap(sc["title"], 24):
        text(d, 80, y, line, 62, style="Bold")
        y += 76
    if sc.get("note"):
        text(d, 80, 1870, sc["note"], 28, MUTE)
    return y


def sc_title(im, d, sc, p):
    d.rectangle((80, 330, 150, 338), fill=GOLD)
    text(d, 80, 420, sc["kicker"], 34, GOLD, "SemiBold")
    y = 560
    for line in textwrap.wrap(sc["title"], 17):
        text(d, 80, y, line, 92, style="Bold")
        y += 112
    for k, (label, value, tone) in enumerate(sc["cards"]):
        top = 1080 + k * 160
        d.rounded_rectangle((80, top, 1000, top + 138), 24, fill=CARD)
        text(d, 120, top + 86, label, 40, MUTE)
        text(d, 960, top + 92, value, 62, color(tone), "Bold", "rs")


def sc_bars(im, d, sc, p):
    heading(d, sc)
    rows = sc["rows"]
    top, gap = 520, min(190, 900 // len(rows))
    biggest = max(abs(v) for _, v in rows) or 1
    grow = 1 - (1 - p) ** 3
    d.line((660, top - 60, 660, top + gap * len(rows) - 80), fill=MUTE, width=2)
    for k, (name, v) in enumerate(rows):
        y = top + k * gap
        text(d, 80, y + 14, name, 40, style="SemiBold")
        length = abs(v) / biggest * 210 * grow
        if length > 2:
            box = (660 - length, y - 28, 660, y + 28) if v < 0 else (660, y - 28, 660 + length, y + 28)
            d.rounded_rectangle(box, min(8, length / 2), fill=color(v))
        text(d, 1000, y + 16, pct(v), 42, color(v), "Bold", "rs")


def sc_table(im, d, sc, p):
    heading(d, sc)
    xs = (560, 780, 1000)
    for x, label in zip(xs, ("Diena", "Mėnuo", "Nuo metų pr.")):
        text(d, x, 480, label, 30, MUTE, "SemiBold", "rs")
    rows = sc["rows"]
    gap = min(150, 900 // len(rows))
    for k, (name, *values) in enumerate(rows):
        if p < k / (len(rows) + 2):
            break
        y = 590 + k * gap
        d.line((80, y - 75, 1000, y - 75), fill=GRID, width=2)
        text(d, 80, y, name, 36, style="SemiBold")
        for x, v in zip(xs, values):
            text(d, x, y, pct(v), 40, color(v), "Bold", "rs")


def sc_line(im, d, sc, p):
    heading(d, sc)
    pts = sc["points"]
    lo, hi = sc["range"]
    x0, x1, y0, y1 = 200, 1000, 520, 1300
    X = lambda i: x0 + i / (len(pts) - 1) * (x1 - x0)
    Y = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0)
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        d.line((x0, Y(v), x1, Y(v)), fill=GRID, width=2)
        text(d, x0 - 20, Y(v) + 10, f"{v:,.0f}".replace(",", " "), 30, MUTE, anchor="rs")
    for i in (0, len(pts) // 2, len(pts) - 1):
        text(d, X(i), y1 + 55, pts[i][0], 30, MUTE, anchor="ms")
    xy = [(X(i), Y(v)) for i, (_, v) in enumerate(pts)]
    n = min(1, p) * (len(xy) - 1)
    i = int(n)
    vis = xy[: i + 1]
    if i < len(xy) - 1:
        (ax, ay), (bx, by), f = xy[i], xy[i + 1], n - i
        vis.append((ax + (bx - ax) * f, ay + (by - ay) * f))
    S = 2
    mask = Image.new("L", (W * S, H * S), 0)
    m = ImageDraw.Draw(mask)
    if len(vis) > 1:
        m.line([(x * S, y * S) for x, y in vis], fill=255, width=8 * S, joint="curve")
    ex, ey = vis[-1]
    m.ellipse(((ex - 12) * S, (ey - 12) * S, (ex + 12) * S, (ey + 12) * S), fill=255)
    im.paste(GOLD, (0, 0), mask.resize((W, H), Image.LANCZOS))


def sc_chain(im, d, sc, p):
    heading(d, sc)
    items = sc["items"]
    gap = 1000 // len(items)
    for k, (head, body) in enumerate(items):
        if p < k / (len(items) + 1):
            break
        y = 450 + k * gap
        d.rounded_rectangle((80, y, 1000, y + gap - 60), 28, fill=CARD)
        d.rectangle((80, y + 30, 90, y + gap - 90), fill=GOLD)
        mid = y + (gap - 60) // 2
        text(d, 140, mid - 18, head, 36, GOLD, "SemiBold")
        text(d, 140, mid + 48, body, 42)
        if sc.get("arrows") and k < len(items) - 1:
            d.polygon([(510, y + gap - 48), (570, y + gap - 48), (540, y + gap - 14)], fill=GOLD)


SCENES = {"title": sc_title, "bars": sc_bars, "table": sc_table, "line": sc_line, "chain": sc_chain}


def frame(scene, p, caption="", done=0.0):
    im = BASE.copy()
    d = ImageDraw.Draw(im)
    SCENES[scene["type"]](im, d, scene, p)
    if caption:
        lines = textwrap.wrap(caption, 40)
        lh = 54
        top = 1700 - len(lines) * lh // 2
        d.rounded_rectangle((50, top - 30, 1030, top + len(lines) * lh + 14), 22, fill="#15110f")
        for k, line in enumerate(lines):
            text(d, 540, top + 24 + k * lh, line, 40, anchor="ms")
    d.rectangle((0, H - 10, int(W * done), H), fill=GOLD)
    return im


def run(*cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


def seconds(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]))


def main():
    global BASE
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--out", default="video.mp4")
    ap.add_argument("--silent", action="store_true")
    ap.add_argument("--sheet")
    args = ap.parse_args()
    BASE = background()
    episode = json.loads(Path(args.episode).read_text(encoding="utf-8"))
    scenes = episode["scenes"]

    if args.sheet:
        sheet = Image.new("RGB", (270 * len(scenes), 480))
        for k, sc in enumerate(scenes):
            say = sc["say"][0]
            sheet.paste(frame(sc, 1, say if isinstance(say, str) else say[0]).resize((270, 480)), (270 * k, 0))
        sheet.save(args.sheet)
        return

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        parts = []  # (scena, subtitras, kadrų skaičius, garsas)
        for sc in scenes:
            for sentence in sc["say"]:
                # sakinys arba [subtitras, kaip ištarti]
                shown, spoken = (sentence, sentence) if isinstance(sentence, str) else sentence
                i = len(parts)
                if args.silent:
                    audio, dur = None, max(2.4, len(shown) / 15.5 + 0.4)
                else:
                    audio = tmp / f"s{i}.mp3"
                    run("edge-tts", "--voice", VOICE, "--text", spoken, "--write-media", str(audio))
                    dur = seconds(audio) + 0.15
                parts.append((sc, shown, math.ceil(dur * FPS), audio))
        total = sum(n for _, _, n, _ in parts)
        print(f"Trukmė: {total / FPS:.1f} s")
        if total / FPS > 180:
            sys.exit("Video ilgesnis nei 3 min., trumpinkite tekstą.")

        silent_mp4 = tmp / "v.mp4"
        enc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
             "-pix_fmt", "yuv420p", str(silent_mp4)], stdin=subprocess.PIPE)
        first = frame(parts[0][0], 1, parts[0][1])
        done, scene, t, previous = 0, None, 0, None
        for sc, caption, n, _ in parts:
            if sc is not scene:
                scene, t, before = sc, 0, previous
            for _ in range(n):
                # pirma scena rodoma iškart pilna, kad sutaptų su paskutiniu kadru
                p = 1 if sc is scenes[0] else min(1, t / (2 * FPS))
                im = frame(sc, p, caption, done / total)
                if before is not None and t < 8:
                    im = Image.blend(before, im, (t + 1) / 9)
                if total - done <= 12:  # ratas: pabaiga susilieja su pradžia
                    im = Image.blend(im, first, (13 - (total - done)) / 12)
                enc.stdin.write(im.tobytes())
                previous = im
                done += 1
                t += 1
        enc.stdin.close()
        if enc.wait():
            sys.exit("ffmpeg nepavyko")

        if args.silent:
            silent_mp4.replace(args.out) if silent_mp4.stat().st_dev == Path(args.out).resolve().parent.stat().st_dev \
                else run("cp", str(silent_mp4), args.out)
            return
        padded = []
        for i, (_, _, n, audio) in enumerate(parts):
            wav = tmp / f"p{i}.wav"
            run("ffmpeg", "-y", "-loglevel", "error", "-i", str(audio), "-af", "apad", "-t", f"{n / FPS:.4f}",
                "-ar", "48000", "-ac", "1", str(wav))
            padded.append(f"file '{wav}'")
        (tmp / "list.txt").write_text("\n".join(padded))
        run("ffmpeg", "-y", "-loglevel", "error", "-i", str(silent_mp4), "-f", "concat", "-safe", "0", "-i",
            str(tmp / "list.txt"), "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", args.out)


if __name__ == "__main__":
    main()
