"""Draws the social previews of Capsa: the picture a link to the repository shows in Telegram, X, or Slack.

    python3 tools/social.py            # every preview
    python3 tools/social.py capsa-code # only this one

Each preview lands in docs/social as <name>.svg and <name>.png, 1280 × 640 and under 1 MB, as GitHub asks.
One of them also becomes docs/social/banner.webp, the picture at the top of README.md and README.RU.md.
Headless Chrome renders the PNG: set CHROME when it lives elsewhere. Upload the PNG by hand in
Settings → General → Social preview: GitHub has no API for it.
"""
import html
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "social"
W, H = 1280, 640

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "'SF Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
EMOJI = "'Apple Color Emoji', 'Segoe UI Emoji', 'Noto Color Emoji', sans-serif"

# The dark accents of tools/diagrams.py: an intent is blue and a work is green here too.
BG, FG, MUTED, BORDER, CARD = "#0d1117", "#e6edf3", "#9198a1", "#30363d", "#161b22"
ACCENT = dict(ui="#4493f8", runtime="#8b8cf8", capability="#ab7df8", slice="#db61a2", projection="#39c5cf",
              work="#3fb950", effect="#f0883e", ports="#d4a72c")
KOTLIN = ("#e44857", "#c711e1", "#7f52ff")
ANDROID = "#3ddc84"


def esc(s):
    return html.escape(s, quote=True)


def text(x, y, s, size, color=FG, weight=400, anchor="start", family=SANS, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{esc(family)}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def background(glows):
    """The page of GitHub's dark theme, a faint dot grid, and soft coloured glows."""
    defs = ['<pattern id="dots" width="32" height="32" patternUnits="userSpaceOnUse">'
            '<circle cx="2" cy="2" r="1.4" fill="#ffffff" fill-opacity="0.07"/></pattern>']
    body = [f'<rect width="{W}" height="{H}" fill="{BG}"/>', f'<rect width="{W}" height="{H}" fill="url(#dots)"/>']
    for i, (cx, cy, r, color, opacity) in enumerate(glows):
        defs.append(f'<radialGradient id="glow{i}"><stop offset="0" stop-color="{color}" stop-opacity="{opacity}"/>'
                    f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
        body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#glow{i})"/>')
    return defs, body


def kotlin_gradient(id_, x1="0", y1="0", x2="1", y2="1"):
    a, b, c = KOTLIN
    return (f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{a}"/><stop offset="0.5" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>')


def kotlin_logo(x, y, size):
    """The Kotlin mark: a square with a triangle cut out of its right side."""
    s = size
    return (f'<path d="M{x} {y} H{x + s} L{x + s / 2} {y + s / 2} L{x + s} {y + s} H{x} Z" fill="url(#kotlinMark)"/>')


def android_logo(x, y, size):
    """The head of the Android robot: a half disc with two eyes and two antennas."""
    s = size
    r = s / 2
    cy = y + s * 0.78
    return (f'<g stroke="{ANDROID}" stroke-width="{s * 0.06:g}" stroke-linecap="round">'
            f'<line x1="{x + s * 0.27:g}" y1="{y + s * 0.18:g}" x2="{x + s * 0.17:g}" y2="{y + s * 0.02:g}"/>'
            f'<line x1="{x + s * 0.73:g}" y1="{y + s * 0.18:g}" x2="{x + s * 0.83:g}" y2="{y + s * 0.02:g}"/></g>'
            f'<path d="M{x:g} {cy:g} A{r:g} {r * 0.9:g} 0 0 1 {x + s:g} {cy:g} Z" fill="{ANDROID}"/>'
            f'<circle cx="{x + s * 0.3:g}" cy="{y + s * 0.53:g}" r="{s * 0.06:g}" fill="{BG}"/>'
            f'<circle cx="{x + s * 0.7:g}" cy="{y + s * 0.53:g}" r="{s * 0.06:g}" fill="{BG}"/>')


def ios_logo(x, y, size):
    """A white app icon with “iOS” on it."""
    s = size
    return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="{s * 0.23:g}" fill="#ffffff"/>'
            + text(x + s / 2, y + s * 0.64, "iOS", round(s * 0.36), color="#0d1117", weight=700, anchor="middle"))


def chip(x, y, label, color, size=26, pad=22, h=None, filled=False):
    """A rounded label in the colour of its entity. Returns the markup and the width."""
    w = round(len(label) * size * 0.58 + pad * 2)
    h = h or round(size * 2.05)
    fill = f'fill="{color}" fill-opacity="{0.95 if filled else 0.14}"'
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2:g}" {fill} stroke="{color}" stroke-width="2"/>'
           + text(x + w / 2, y + h / 2 + size * 0.36, label, size, color=BG if filled else color, weight=700, anchor="middle"))
    return out, w


def arrow(x1, x2, y, color=MUTED):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2 - 10}" y2="{y}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M{x2 - 12} {y - 8} L{x2} {y} L{x2 - 12} {y + 8} Z" fill="{color}"/>')


def chain(cx, y, items, size=26, gap=56):
    """Chips joined by arrows, centred on cx."""
    widths = [chip(0, 0, label, color, size)[1] for label, color in items]
    total = sum(widths) + gap * (len(items) - 1)
    x, parts = cx - total / 2, []
    h = round(size * 2.05)
    for i, (label, color) in enumerate(items):
        markup, w = chip(round(x), y, label, color, size)
        parts.append(markup)
        if i < len(items) - 1:
            parts.append(arrow(round(x + w + 10), round(x + w + gap - 10), y + h / 2))
        x += w + gap
    return parts


def svg(title, defs, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<title>{esc(title)}</title><defs>{"".join(defs)}</defs>{"".join(body)}</svg>\n')


def chrome():
    for path in (os.environ.get("CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                 shutil.which("google-chrome"), shutil.which("chromium")):
        if path and os.path.exists(path):
            return path
    raise SystemExit("no Chrome to render the PNG: set CHROME to its binary")


def render(name, markup):
    """Writes <name>.svg and renders it to <name>.png with headless Chrome, at the size GitHub asks for."""
    OUT.mkdir(parents=True, exist_ok=True)
    source = OUT / f"{name}.svg"
    source.write_text(markup, encoding="utf-8")
    with tempfile.TemporaryDirectory() as tmp:
        page = pathlib.Path(tmp) / "page.html"
        page.write_text(f'<!doctype html><html><body style="margin:0;background:{BG}">{markup}</body></html>', encoding="utf-8")
        shot = pathlib.Path(tmp) / "shot.png"
        subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        f"--window-size={W},{H}", f"--screenshot={shot}", page.as_uri()],
                       check=True, capture_output=True)
        shutil.copyfile(shot, OUT / f"{name}.png")
    size = (OUT / f"{name}.png").stat().st_size
    print(f"{name}.png  {size // 1024} KB")
    if size > 1024 * 1024:
        raise SystemExit(f"{name}.png is over 1 MB, the limit of GitHub")


def banner(name):
    """Turns the preview <name> into docs/social/banner.webp, the picture at the top of both READMEs."""
    from PIL import Image
    target = OUT / "banner.webp"
    Image.open(OUT / f"{name}.png").convert("RGB").save(target, "WEBP", quality=90, method=6)
    print(f"banner.webp  {target.stat().st_size // 1024} KB, from {name}")


def main(previews, readme):
    """Renders the previews named on the command line, or all of them, and the README banner from the preview readme."""
    wanted = sys.argv[1:] or list(previews)
    for name in wanted:
        if name not in previews:
            raise SystemExit(f"unknown preview {name}, known: {', '.join(previews)}")
        render(name, previews[name]())
    if readme in wanted:
        banner(readme)


def group(x, y, items, size, gap):
    """Chips side by side without arrows. Returns the markup and the width."""
    parts = []
    for label, color in items:
        markup, w = chip(round(x), y, label, color, size)
        parts.append(markup)
        x += w + gap
    return parts


def flow_row(cx, y, size=26):
    """Intent → Capability → Slice, Work, Effect: the path of a fact, centred on cx."""
    head = [("Intent", ACCENT["ui"]), ("Capability", ACCENT["capability"])]
    tail = [("Slice", ACCENT["slice"]), ("Work", ACCENT["work"]), ("Effect", ACCENT["effect"])]
    gap, small = 56, 14
    hw = [chip(0, 0, label, color, size)[1] for label, color in head]
    tw_ = [chip(0, 0, label, color, size)[1] for label, color in tail]
    total = sum(hw) + sum(tw_) + gap * 2 + small * 2
    x = cx - total / 2
    h = round(size * 2.05)
    parts = []
    for label, color in head:
        markup, w = chip(round(x), y, label, color, size)
        parts.append(markup)
        parts.append(arrow(round(x + w + 10), round(x + w + gap - 10), y + h / 2))
        x += w + gap
    parts += group(x, y, tail, size, small)
    return parts


def platforms(cx, y, size=46, label_size=30):
    """The Kotlin, Android, and iOS marks with the targets beside them, centred on cx."""
    label = "Android · iOS · macOS · JVM"
    label_w = len(label) * label_size * 0.52
    total = size * 3 + 22 * 2 + 30 + label_w
    x = cx - total / 2
    parts = [kotlin_logo(x, y, size), android_logo(x + size + 22, y, size), ios_logo(x + (size + 22) * 2, y, size)]
    parts.append(text(round(x + size * 3 + 44 + 30), round(y + size * 0.72), label, label_size, color=FG, weight=600))
    return parts


def title_defs():
    return [kotlin_gradient("kotlinMark"),
            '<linearGradient id="title" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" stop-color="#b292ff"/><stop offset="0.55" stop-color="#e070f0"/><stop offset="1" stop-color="#ff8a65"/></linearGradient>']


def capsa_hero():
    defs, body = background([(170, 70, 460, "#7f52ff", 0.42), (1130, 600, 460, "#3fb950", 0.20), (1150, 60, 320, "#c711e1", 0.22)])
    defs += title_defs()
    pill = "Kotlin · Compose Multiplatform"
    pw = chip(0, 0, pill, ACCENT["runtime"], 22)[1]
    body.append(chip(round(640 - pw / 2), 92, pill, ACCENT["runtime"], 22)[0])
    body.append(f'<text x="640" y="290" text-anchor="middle" font-size="150" font-weight="800" font-family="{esc(SANS)}" letter-spacing="-4">'
                f'<tspan font-family="{esc(EMOJI)}" font-size="120">📦</tspan><tspan dx="24" fill="url(#title)">Capsa</tspan></text>')
    body.append(text(640, 368, "Screens built from small capabilities", 46, weight=700, anchor="middle"))
    body += flow_row(640, 408)
    body += platforms(640, 506)
    return svg("Capsa: screens built from small capabilities", defs, body)


CODE = [
    "onIntent<QueryChanged> { state, intent ->",
    "    Decision(",
    "        state = state.copy(query = intent.text),",
    "        work = work(",
    "            key = SEARCH,",
    "            debounce = 300.milliseconds,",
    "            onError = { SearchFailed },",
    "        ) { ResultsLoaded(ports.search(intent.text)) },",
    "    )",
    "}",
]

SYNTAX = [
    (r"\b\d+\.\w+", "#79c0ff"),                       # 300.milliseconds
    (r"<\w+>", "#ffa657"),                            # <QueryChanged>
    (r"\b[A-Z][A-Za-z]+\b", "#ffa657"),               # types and objects
    (r"\b(state|intent)\b(?= ->|,)", "#ff7b72"),      # lambda parameters
    (r"\b\w+(?= = )", "#d2a8ff"),                     # named arguments
    (r"\b(onIntent|work|copy|search)\b(?=[({ ])", "#79c0ff"),
]


def highlight(line):
    """Splits a line of Kotlin into coloured runs with a handful of patterns: enough for a picture."""
    colors = [FG] * len(line)
    taken = [False] * len(line)
    for pattern, color in SYNTAX:
        for m in re.finditer(pattern, line):
            if any(taken[m.start():m.end()]):
                continue
            for i in range(m.start(), m.end()):
                colors[i], taken[i] = color, True
    runs, start = [], 0
    for i in range(1, len(line) + 1):
        if i == len(line) or colors[i] != colors[start]:
            runs.append((line[start:i], colors[start]))
            start = i
    return runs


def code_card(x, y, size=19, line_h=32):
    """A window with the code. Its width follows the longest line: SF Mono advances 0.6 em per character."""
    w = round(30 * 2 + 12 + max(len(line) for line in CODE) * size * 0.6)
    h = 64 + len(CODE) * line_h + 26
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{CARD}" fill-opacity="0.92" stroke="{BORDER}" stroke-width="2"/>']
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        parts.append(f'<circle cx="{x + 30 + i * 24}" cy="{y + 30}" r="7" fill="{c}"/>')
    parts.append(text(x + w - 26, y + 37, "Search.kt", 20, color=MUTED, anchor="end", family=MONO))
    parts.append(f'<line x1="{x}" y1="{y + 58}" x2="{x + w}" y2="{y + 58}" stroke="{BORDER}" stroke-width="2"/>')
    for i, line in enumerate(CODE):
        spans = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in highlight(line))
        parts.append(f'<text x="{x + 30}" y="{y + 64 + 26 + i * line_h}" font-family="{esc(MONO)}" font-size="{size}" '
                     f'xml:space="preserve">{spans}</text>')
    return parts, w, h


def capsa_code():
    defs, body = background([(120, 120, 460, "#7f52ff", 0.42), (1160, 580, 440, "#3fb950", 0.20), (760, 40, 300, "#c711e1", 0.16)])
    defs += title_defs()
    left = 96
    body.append(f'<text x="{left}" y="226" font-size="104" font-weight="800" font-family="{esc(SANS)}" letter-spacing="-3">'
                f'<tspan font-family="{esc(EMOJI)}" font-size="84">📦</tspan><tspan dx="14" fill="url(#title)">Capsa</tspan></text>')
    for i, line in enumerate(("Async work as data.", "The runtime cancels", "the stale request.")):
        body.append(text(left, 300 + i * 48, line, 38, weight=700))
    size = 46
    body += [kotlin_logo(left, 436, size), android_logo(left + size + 22, 436, size), ios_logo(left + (size + 22) * 2, 436, size)]
    body.append(text(left, 524, "Compose Multiplatform", 26, color=FG, weight=700))
    body.append(text(left, 558, "Android · iOS · macOS · JVM", 26, color=MUTED, weight=600))
    card, w, h = code_card(0, 0)
    body.append(f'<g transform="translate({W - 80 - w} {round((H - h) / 2)})">{"".join(card)}</g>')
    return svg("Capsa: async work as data, the runtime cancels the stale request", defs, body)


if __name__ == "__main__":
    # capsa-hero goes to Settings → Social preview: it reads as a thumbnail. capsa-code tops the READMEs.
    main({"capsa-hero": capsa_hero, "capsa-code": capsa_code}, readme="capsa-code")
