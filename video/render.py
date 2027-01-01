"""Rinkų video: epizodo failas + istorijos duomenys -> vertikalus MP4 su balsu.

python video/render.py video/episodes/2027-01-01.py              # su balsu (edge-tts)
python video/render.py EPIZODAS.py --silent                    # be balso
python video/render.py EPIZODAS.py --sheet kadrai.png          # kadrai kas sakinį, be video

Principas: kiekvienas sakinys turi savo vaizdo įvykį (žr. .claude/skills/rinku-video).
Scenos funkcija gauna c: c.b(i) – i-tojo sakinio progresas 0..1, c.t – sekundės nuo scenos pradžios.
"""
import argparse, importlib.util, json, math, subprocess, sys, tempfile
from datetime import date
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
VOICE, RATE = "lt-LT-LeonasNeural", "+6%"
INK, GOLD, MUTE, CARD = "#f5efe6", "#e0a84e", "#a99d90", "#332922"
GREEN, RED, GRID, BLUE = "#8fc295", "#e58a70", "#4a3e35", "#8fb3d9"
MONTHS = "saus. vas. kov. bal. geg. birž. liep. rugp. rugs. spal. lapkr. gruod.".split()
_fonts = {}
DATA = {}


def font(size, style="Regular"):
    size = int(size)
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


def clamp(v):
    return max(0.0, min(1.0, v))


def ease(v):
    v = clamp(v)
    return v * v * (3 - 2 * v)


def back(v):  # su nedideliu „atšokimu“
    v = clamp(v) - 1
    return 1 + v * v * (2.4 * v + 1.4)


def lerp(a, b, p):
    return a + (b - a) * p


def num(v, dec=1, sign=False):
    s = f"{abs(v):,.{dec}f}".replace(",", " ").replace(".", ",")
    return ("−" if v < 0 and s.strip("0, ") else "+" if sign else "") + s


def day(s):
    return date.fromisoformat(s).toordinal()


def series(key, start="2025-12-31", end="2026-12-31"):
    """Eilutė grafikui; end – paskutinė epizodo duomenų diena."""
    rows = DATA[key]
    base = [r for r in rows if r[0] <= start][-1:]
    return [(day(max(d, start)), v) for d, v in base + [r for r in rows if start < r[0] <= end]]


# ---------- piešimo primityvai ----------
def stroke(im, pts, color, width, box, head=True):
    """Glotni linija, apkarpyta stačiakampiu box."""
    x0, y0, x1, y1 = [int(v) for v in box]
    if len(pts) < 2:
        return
    mask = Image.new("L", ((x1 - x0) * 2, (y1 - y0) * 2), 0)
    m = ImageDraw.Draw(mask)
    xy = [((x - x0) * 2, (y - y0) * 2) for x, y in pts]
    m.line(xy, fill=255, width=width * 2, joint="curve")
    if head:
        (ex, ey), r = xy[-1], width * 2 + 6
        m.ellipse((ex - r, ey - r, ex + r, ey + r), fill=255)
    im.paste(color, (x0, y0), mask.reduce(2))


def cut(points, x):
    """Taškai iki x (imtinai, su interpoliuotu galu)."""
    out = [p for p in points if p[0] <= x]
    if out and len(out) < len(points):
        (ax, ay), (bx, by) = out[-1], points[len(out)]
        out.append((x, lerp(ay, by, (x - ax) / (bx - ax))))
    return out


class Plot:
    def __init__(self, im, d, box, xd, yd):
        self.im, self.d, self.box, self.xd, self.yd = im, d, box, xd, yd

    def X(self, v):
        return self.box[0] + (v - self.xd[0]) / (self.xd[1] - self.xd[0]) * (self.box[2] - self.box[0])

    def Y(self, v):
        return self.box[3] - (v - self.yd[0]) / (self.yd[1] - self.yd[0]) * (self.box[3] - self.box[1])

    def grid(self, step, dec=0, suffix=""):
        v = math.ceil(self.yd[0] / step) * step
        while v <= self.yd[1]:
            y = self.Y(v)
            self.d.line((self.box[0], y, self.box[2], y), fill=GRID, width=2)
            text(self.d, self.box[0] - 16, y + 10, num(v, dec) + suffix, 28, MUTE, anchor="rs")
            v += step

    def months(self, every=2):
        for m in range(1, 13, every):
            x = self.X(date(2026, m, 1).toordinal())
            if self.box[0] <= x <= self.box[2] - 30:
                text(self.d, x, self.box[3] + 44, MONTHS[m - 1], 28, MUTE, anchor="ms")

    def line(self, points, color, upto=None, width=8, head=True):
        pts = cut(points, self.xd[1] if upto is None else upto)
        xs = [p for p in pts if p[0] >= self.xd[0] - (self.xd[1] - self.xd[0]) * 0.03]
        stroke(self.im, [(self.X(a), self.Y(b)) for a, b in xs], color, width,
               (self.box[0], self.box[1] - 20, self.box[2] + 20, self.box[3] + 20), head)
        return pts[-1] if pts else points[0]


def pill(d, x, y, s, size=40, fg="#1a1310", bg=GOLD, anchor="mm", grow=1.0):
    if grow <= 0:
        return
    size = max(8, size * back(grow))
    f = font(size, "Bold")
    w = f.getlength(s) + size * 1.1
    x = min(max(x, w / 2 + 30), W - w / 2 - 30)
    d.rounded_rectangle((x - w / 2, y - size * .85, x + w / 2, y + size * .85), size * .5, fill=bg)
    text(d, x, y, s, size, fg, "Bold", "mm")


def title(d, s, p=1.0):
    d.rectangle((80, 168, 80 + 90 * ease(p * 2), 176), fill=GOLD)
    words, lines = s.split(), [""]
    for w in words:
        t = (lines[-1] + " " + w).strip()
        if font(62, "Bold").getlength(t) > 900 and lines[-1]:
            lines.append(w)
        else:
            lines[-1] = t
    for k, line in enumerate(lines):
        off = (1 - ease(p * 2.5 - k * .3)) * 60
        text(d, 80 - off, 260 + k * 74, line, 62, style="Bold")


# ---------- fonas, subtitrai, montažas ----------
def background():
    g = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / H
        g.putpixel((0, y), (int(42 - 18 * t), int(32 - 13 * t), int(27 - 10 * t)))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((500, -300, 1400, 600), fill=60)
    return Image.composite(Image.new("RGB", (W, H), (170, 115, 60)), g.resize((W, H)),
                           glow.filter(ImageFilter.GaussianBlur(170)))


def chunks(words, limit=30):
    """Subtitrų blokai: iki dviejų trumpų eilučių."""
    out, cur = [], []
    for i, w in enumerate(words):
        if cur and len(" ".join(words[j] for j in cur + [i])) > limit * 2:
            out.append(cur)
            cur = []
        cur.append(i)
    return out + [cur]


def captions(d, words, now):
    block = next(b for b in chunks(words) if now <= b[-1])
    lines = [[]]
    f = font(50, "Bold")
    for i in block:
        if lines[-1] and f.getlength(" ".join(words[j] for j in lines[-1] + [i])) > 940:
            lines.append([])
        lines[-1].append(i)
    for k, line in enumerate(lines):
        y = 1600 + k * 70
        x = 540 - f.getlength(" ".join(words[j] for j in line)) / 2
        for i in line:
            w = f.getlength(words[i])
            if i == now:
                d.rounded_rectangle((x - 10, y - 50, x + w + 10, y + 16), 12, fill=GOLD)
            d.text((x, y), words[i], font=f, fill="#1a1310" if i == now else INK, anchor="ls")
            x += w + f.getlength(" ")


class Ctx:
    def __init__(self, im, d, lengths, i, local):
        self.im, self.d, self.lengths, self.i, self.local = im, d, lengths, i, local
        self.t = sum(lengths[:i]) + local

    def length(self, i):
        return self.lengths[min(i, len(self.lengths) - 1)]

    def b(self, i):
        if self.i != i:
            return 1.0 if self.i > i else 0.0
        return clamp(self.local / (self.lengths[i] * .75))


def frame(base, scene, lengths, i, local, words, now, done, label):
    im = base.copy()
    d = ImageDraw.Draw(im)
    for k in range(14):  # lėtai kylančios dulkelės – fonas niekada nesustoja
        x = (k * 397 + done * 900 * (1 + k % 3)) % W
        y = H - (k * 251 + done * 5200 * (1 + k % 4) / 2) % H
        d.ellipse((x, y, x + 5, y + 5), fill="#6b5440")
    scene["draw"](Ctx(im, d, lengths, i, local))
    text(d, 80, 110, label, 28, MUTE, "SemiBold")
    d.rectangle((0, 0, int(W * done), 10), fill=GOLD)
    captions(d, words, now)
    if scene.get("note"):
        text(d, 80, 1830, scene["note"], 26, MUTE)
    return im


def run(*cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


def seconds(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]))


def speak(spoken, path):
    """Įgarsina sakinį; grąžina žodžių pradžios laikus sekundėmis."""
    import edge_tts
    marks = []
    with open(path, "wb") as f:
        for part in edge_tts.Communicate(spoken, VOICE, rate=RATE, boundary="WordBoundary").stream_sync():
            if part["type"] == "audio":
                f.write(part["data"])
            elif part["type"] == "WordBoundary":
                marks.append(part["offset"] / 1e7)
    return marks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--out", default="video.mp4")
    ap.add_argument("--silent", action="store_true")
    ap.add_argument("--sheet")
    args = ap.parse_args()
    spec = importlib.util.spec_from_file_location("episode", args.episode)
    module = importlib.util.module_from_spec(spec)
    sys.modules["render"] = sys.modules[__name__]  # epizodas importuoja šį variklį
    spec.loader.exec_module(module)
    episode = module.EPISODE
    DATA.update(json.loads((Path(__file__).parent / "data" / "history.json").read_text()))
    base, scenes, label = background(), episode["scenes"], f"RINKŲ APŽVALGA · {episode['date']}"

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        parts = []  # kiekvienam sakiniui: scena, sakinio nr., žodžiai, jų laikai, kadrų sk., garsas
        for sc in scenes:
            for i, sentence in enumerate(sc["say"]):
                shown, spoken = (sentence, sentence) if isinstance(sentence, str) else sentence
                words, audio = shown.split(), None
                if args.silent or args.sheet:
                    dur, marks = max(2.2, len(shown) / 15 + .3), []
                else:
                    audio = tmp / f"s{len(parts)}.mp3"
                    marks = speak(spoken, audio)
                    dur = seconds(audio) + .05
                parts.append((sc, i, words, marks, math.ceil(dur * FPS), audio))
        lengths = {id(sc): [p[4] / FPS for p in parts if p[0] is sc] for sc in scenes}
        total = sum(p[4] for p in parts)
        print(f"Trukmė: {total / FPS:.1f} s")
        if total / FPS > 180:
            sys.exit("Video ilgesnis nei 3 min., trumpinkite tekstą.")

        def render(part, n, done):
            sc, i, words, marks, count, _ = part
            local = n / FPS
            if marks:  # ištartų žodžių dalis -> subtitro žodis
                said = sum(m <= local for m in marks)
                now = min(len(words) - 1, max(0, math.ceil(said * len(words) / len(marks)) - 1))
            else:
                chars, now = n / count * len(" ".join(words)), 0
                while now < len(words) - 1 and len(" ".join(words[:now + 1])) < chars:
                    now += 1
            return frame(base, sc, lengths[id(sc)], i, local, words, now, done / total, label)

        if args.sheet:
            tiles = [render(p, int(p[4] * .85), sum(q[4] for q in parts[:k])).resize((270, 480))
                     for k, p in enumerate(parts)]
            cols = 7
            sheet = Image.new("RGB", (270 * cols, 480 * math.ceil(len(tiles) / cols)))
            for k, t in enumerate(tiles):
                sheet.paste(t, (270 * (k % cols), 480 * (k // cols)))
            sheet.save(args.sheet)
            return

        silent_mp4 = tmp / "v.mp4"
        enc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(silent_mp4)], stdin=subprocess.PIPE)
        first = render(parts[0], 0, 0)
        done, previous, before, since, scene = 0, None, None, 0, None
        for part in parts:
            if part[0] is not scene:
                scene, before, since = part[0], previous, 0
            for n in range(part[4]):
                im = render(part, n, done)
                if before is not None and since < 9:  # perėjimas: naujas vaizdas atslenka iš dešinės
                    x = int(W * (1 - ease((since + 1) / 9)))
                    mix = before.copy()
                    mix.paste(im, (x, 0))
                    im = mix
                if total - done <= 12:  # ratas: pabaiga susilieja su pradžia
                    im = Image.blend(im, first, (13 - (total - done)) / 12)
                enc.stdin.write(im.tobytes())
                previous, done, since = im, done + 1, since + 1
        enc.stdin.close()
        if enc.wait():
            sys.exit("ffmpeg nepavyko")

        if args.silent:
            run("cp", str(silent_mp4), args.out)
            return
        padded = []
        for k, part in enumerate(parts):
            wav = tmp / f"p{k}.wav"
            run("ffmpeg", "-y", "-loglevel", "error", "-i", str(part[5]), "-af", "apad", "-t",
                f"{part[4] / FPS:.4f}", "-ar", "48000", "-ac", "1", str(wav))
            padded.append(f"file '{wav}'")
        (tmp / "list.txt").write_text("\n".join(padded))
        run("ffmpeg", "-y", "-loglevel", "error", "-i", str(silent_mp4), "-f", "concat", "-safe", "0", "-i",
            str(tmp / "list.txt"), "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
            "-shortest", args.out)


if __name__ == "__main__":
    main()
