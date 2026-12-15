#!/usr/bin/env python3
"""Builds the profile banner: assets/banner-dark.svg and assets/banner-light.svg.

The banner is the name and one line whose ending sits under a spoiler cover
(a nod to spoiler_widget). The cover lifts, stays away for a few seconds and
comes back, on a loop. It is plain SVG and CSS: GitHub shows README images
through <img>, where scripts and web fonts do not run.

    python3 tools/banner.py                          # write both themes into assets/
    python3 tools/banner.py --freeze 5 --out /tmp/x  # same, paused at 5 s, for a still frame
    python3 tools/banner.py --measure                # write a page that measures the text

The text uses the reader's system font, so its width has to be known in
advance: the cover is placed by these numbers, and textLength pins the text
to them on platforms with a different font. After changing the wording or a
font size, run --measure, open the page it names in a browser and copy the
numbers it shows into the constants below.
"""

import argparse
import json
import math
import random
import tempfile
from html import escape
from pathlib import Path

WIDTH, HEIGHT = 960, 146
FONT = '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif'

NAME = "Argen Zhukeev"
NAME_SIZE, NAME_BASELINE, NAME_TRACKING = 68, 60, -1.2
LINE_SIZE, LINE_BASELINE = 40, 122
LEAD = "Flutter packages that feel native —"
HIDDEN = ["and", "some", "that", "are."]

# Measured in Chrome on macOS; see --measure.
NAME_WIDTH = 454.91
LEAD_WIDTH = 582.11
HIDDEN_X = 590.69
HIDDEN_WIDTH = 331.53
HIDDEN_SPANS = [(0, 68.05), (76.42, 175.53), (183.91, 256.45), (264.81, 331.53)]  # per word, from HIDDEN_X

THEMES = {
    "dark": {"text": "#f0f6fc", "muted": "#9198a1"},
    "light": {"text": "#1f2328", "muted": "#59636e"},
}

# One loop, in seconds.
LOOP = 11.0
LIFT_AT = 2.2  # the cover starts to lift
COVER_AT = 8.8  # the cover starts to come back
SWEEP = 0.8  # time the wave takes to cross the phrase, left to right
FADE = 0.35  # time one slice of the cover takes to fade

# The cover: a band of dots over the hidden phrase, cut into vertical slices
# so that it can lift and return as a wave.
SLICES = 24
DOTS_PER_SLICE = 14
COVER_PAD = 4
COVER_TOP, COVER_BOTTOM = LINE_BASELINE - 33, LINE_BASELINE + 10

# Each dot fades in, drifts in one of a few directions and fades out.
DIRECTIONS = 12
DRIFT_MIN, DRIFT_STEPS = 4, 6  # a dot travels DRIFT_MIN .. DRIFT_MIN + DRIFT_STEPS - 1 units
LIFETIMES = [1.3, 1.6, 1.9, 2.3, 2.8]
PHASES = 16
SEED = 7


def num(value: float) -> str:
    """A short decimal: 2 places, no trailing zeros."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("", "-0") else text


def percent(seconds: float) -> str:
    return f"{num(seconds / LOOP * 100)}%"


def styles(freeze: float | None) -> str:
    shift = freeze or 0.0

    def delay(seconds: float) -> str:
        return f"{num(seconds - shift)}s"

    rules = [
        f"text {{ font-family: {FONT}; }}",
        # Without animation (reduced motion, or a viewer that ignores CSS
        # animation) the line is simply readable: no cover, all words shown.
        f".s {{ opacity: 0; animation: cover {num(LOOP)}s linear infinite both; }}",
        f".w {{ fill-opacity: 1; animation: show {num(LOOP)}s linear infinite both; }}",
        ".p { animation-timing-function: linear; animation-iteration-count: infinite; }",
        "@keyframes cover {"
        f" 0%, {percent(LIFT_AT)} {{ opacity: 1 }}"
        f" {percent(LIFT_AT + FADE)}, {percent(COVER_AT)} {{ opacity: 0 }}"
        f" {percent(COVER_AT + FADE)}, 100% {{ opacity: 1 }} }}",
        "@keyframes show {"
        f" 0%, {percent(LIFT_AT + 0.05)} {{ fill-opacity: 0 }}"
        f" {percent(LIFT_AT + 0.45)}, {percent(COVER_AT)} {{ fill-opacity: 1 }}"
        f" {percent(COVER_AT + 0.3)}, 100% {{ fill-opacity: 0 }} }}",
    ]

    for index in range(SLICES):
        rules.append(f".s{index} {{ animation-delay: {delay(SWEEP * index / (SLICES - 1))}; }}")
    for index, (start, end) in enumerate(HIDDEN_SPANS):
        middle = (start + end) / 2 / HIDDEN_WIDTH
        rules.append(f".w{index} {{ animation-delay: {delay(SWEEP * middle)}; }}")

    for index in range(DIRECTIONS):
        angle = math.radians(index * 360 / DIRECTIONS + 15)
        distance = DRIFT_MIN + index * 5 % DRIFT_STEPS
        dx, dy = distance * math.cos(angle), distance * math.sin(angle)
        rules.append(
            f"@keyframes m{index} {{"
            " 0% { opacity: 0; transform: translate(0px, 0px) }"
            " 20%, 70% { opacity: 1 }"
            f" 100% {{ opacity: 0; transform: translate({num(dx)}px, {num(dy)}px) }} }}"
        )
        rules.append(f".m{index} {{ animation-name: m{index}; }}")
    for index, seconds in enumerate(LIFETIMES):
        rules.append(f".u{index} {{ animation-duration: {num(seconds)}s; }}")
    for index in range(PHASES):
        rules.append(f".e{index} {{ animation-delay: {delay(-index * LIFETIMES[-1] / PHASES)}; }}")

    if freeze is None:
        rules.append("@media (prefers-reduced-motion: reduce) { .s, .w, .p { animation: none; } }")
    else:
        rules.append(".s, .w, .p { animation-play-state: paused; }")
    return "\n".join(f"    {rule}" for rule in rules)


def cover() -> str:
    rng = random.Random(SEED)
    left = HIDDEN_X - COVER_PAD
    slice_width = (HIDDEN_WIDTH + 2 * COVER_PAD) / SLICES
    band = (COVER_BOTTOM - COVER_TOP) / DOTS_PER_SLICE
    lines = []
    for index in range(SLICES):
        lines.append(f'    <g class="s s{index}">')
        for row in range(DOTS_PER_SLICE):
            # One dot per horizontal band keeps the cover even; the random
            # position inside the band keeps it from looking like a grid.
            cx = left + (index + rng.random()) * slice_width
            cy = COVER_TOP + (row + rng.random()) * band
            radius = 0.85 + 0.9 * rng.random() ** 1.6
            opacity = rng.uniform(0.45, 1.0)
            classes = f"p m{rng.randrange(DIRECTIONS)} u{rng.randrange(len(LIFETIMES))} e{rng.randrange(PHASES)}"
            lines.append(
                f'      <circle class="{classes}" cx="{num(cx)}" cy="{num(cy)}" '
                f'r="{num(radius)}" fill-opacity="{num(opacity)}"/>'
            )
        lines.append("    </g>")
    return "\n".join(lines)


def banner(theme: dict[str, str], freeze: float | None) -> str:
    words = "".join(
        f'<tspan class="w w{index}">{escape(word)}{"" if index == len(HIDDEN) - 1 else " "}</tspan>'
        for index, word in enumerate(HIDDEN)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-labelledby="title">
  <title id="title">{escape(NAME)}. {escape(LEAD)} {escape(" ".join(HIDDEN))}</title>
  <style>
{styles(freeze)}
  </style>
  <text x="0" y="{NAME_BASELINE}" font-size="{NAME_SIZE}" font-weight="700" letter-spacing="{NAME_TRACKING}" textLength="{num(NAME_WIDTH)}" fill="{theme["text"]}">{escape(NAME)}</text>
  <text x="0" y="{LINE_BASELINE}" font-size="{LINE_SIZE}" font-weight="400" textLength="{num(LEAD_WIDTH)}" fill="{theme["muted"]}">{escape(LEAD)}</text>
  <text x="{num(HIDDEN_X)}" y="{LINE_BASELINE}" font-size="{LINE_SIZE}" font-weight="600" textLength="{num(HIDDEN_WIDTH)}" fill="{theme["text"]}" xml:space="preserve">{words}</text>
  <g fill="{theme["text"]}">
{cover()}
  </g>
</svg>
"""


MEASURE_PAGE = """<!doctype html>
<meta charset="utf-8">
<title>Banner text widths</title>
<body style="font: 14px/1.6 ui-monospace, monospace; margin: 24px">
<p>Copy these into tools/banner.py, then run it again:</p>
<pre id="out"></pre>
<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="260" style="font-family: @FONT@">
  <text id="name" x="0" y="70" font-size="@NAME_SIZE@" font-weight="700" letter-spacing="@NAME_TRACKING@">@NAME@</text>
  <text id="lead" x="0" y="130" font-size="@LINE_SIZE@" font-weight="400">@LEAD@</text>
  <text id="line" x="0" y="185" font-size="@LINE_SIZE@" xml:space="preserve"><tspan font-weight="400">@LEAD@ </tspan><tspan font-weight="600">@HIDDEN@</tspan></text>
  <text id="hidden" x="0" y="240" font-size="@LINE_SIZE@" font-weight="600" xml:space="preserve">@HIDDEN@</text>
</svg>
<script>
const round = n => Math.round(n * 100) / 100;
const length = id => round(document.getElementById(id).getComputedTextLength());
const line = document.getElementById('line'), hidden = document.getElementById('hidden');
let from = 0;
const spans = @WORDS@.map(word => {
  const start = hidden.textContent.indexOf(word, from);
  from = start + word.length;
  return `(${round(hidden.getStartPositionOfChar(start).x)}, ${round(hidden.getEndPositionOfChar(from - 1).x)})`;
});
const hiddenStart = line.textContent.length - hidden.textContent.length;
document.getElementById('out').textContent = [
  `NAME_WIDTH = ${length('name')}`,
  `LEAD_WIDTH = ${length('lead')}`,
  `HIDDEN_X = ${round(line.getStartPositionOfChar(hiddenStart).x)}`,
  `HIDDEN_WIDTH = ${length('hidden')}`,
  `HIDDEN_SPANS = [${spans.join(', ')}]`,
].join('\\n');
</script>
"""


def measure_page() -> str:
    values = {
        "FONT": escape(FONT),
        "NAME_SIZE": str(NAME_SIZE),
        "NAME_TRACKING": str(NAME_TRACKING),
        "LINE_SIZE": str(LINE_SIZE),
        "NAME": escape(NAME),
        "LEAD": escape(LEAD),
        "HIDDEN": escape(" ".join(HIDDEN)),
        "WORDS": json.dumps(HIDDEN),
    }
    page = MEASURE_PAGE
    for key, value in values.items():
        page = page.replace(f"@{key}@", value)
    return page


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "assets")
    parser.add_argument("--freeze", type=float, metavar="SECONDS", help="pause every animation at this moment of the loop")
    parser.add_argument("--measure", action="store_true", help="write a page that measures the text, and stop")
    args = parser.parse_args()

    if args.measure:
        path = Path(tempfile.gettempdir()) / "banner-measure.html"
        path.write_text(measure_page(), encoding="utf-8")
        print(f"Open in a browser: {path}")
        return

    args.out.mkdir(parents=True, exist_ok=True)
    for name, theme in THEMES.items():
        path = args.out / f"banner-{name}.svg"
        path.write_text(banner(theme, args.freeze), encoding="utf-8")
        print(f"{path}  {path.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
