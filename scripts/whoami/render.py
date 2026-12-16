#!/usr/bin/env python3
"""Render the terminal whoami card, with the skill meters read from skills.json.

Writes two variants next to each other so the README can pick one with
<picture> + prefers-color-scheme:

    python scripts/whoami/render.py
    # -> assets/whoami-dark.svg, assets/whoami-light.svg

The meters and the skill radar read the same assets/skills.json. The card is
an explicit self-assessment: it is not evidence, and the copy says so. The
layout is fixed and lives in LAYOUT below; the only numbers that move come
from the JSON.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / "assets/skills.json"
OUT = ROOT / "assets/whoami"

W, H = 960, 464
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'DejaVu Sans Mono', monospace"

# Ember, matching THEMES in scripts/banner/generate.py and scripts/radar.py.
THEMES = {
    "dark": {
        "bg": "#160C05",
        "panel": "#20120A",
        "panel2": "#2A180D",
        "line": "#4A2A15",
        "muted": "#A8714F",
        "text": "#FFE0BE",
        "dim": "#7A5233",
        "flame": "#FF8A2B",
        "amber": "#FFC24A",
        "ember": "#E2620F",
        "items": "#E8CBA6",
        "red": "#f7768e",
        "yellow": "#e0af68",
        "green": "#9ece6a",
    },
    "light": {
        "bg": "#FFF6EC",
        "panel": "#FFFFFF",
        "panel2": "#FCEEE0",
        "line": "#EBC9AC",
        "muted": "#94603F",
        "text": "#2A1408",
        "dim": "#A17C61",
        "flame": "#C2410C",
        "amber": "#A8540A",
        "ember": "#B23F08",
        "items": "#3B2415",
        "red": "#C94058",
        "yellow": "#B8862B",
        "green": "#3E8A3E",
    },
}

# Short labels for the meter panel, keyed by position. The radar labels in
# skills.json are longer than the 10-column gutter allows; the order must match.
METER_LABELS = ("backend", "frontend", "mobile", "qa", "data", "ai", "infra", "rust")

METER_X, METER_Y0, METER_STEP = 648, 136, 25
BAR_X, VALUE_X, BAR_CELLS = 744, 918, 10

# Left panel: y, label, value, colour token, font size.
DETAIL = [
    (168, "where:", "Bogotá, Colombia", "amber", 15),
    (194, "mission:", "productos completos, de la DB a la interfaz", "ember", 15),
    (220, "now:", "DSH Mobile · Tailscale Serve · agentes MCP", "amber", 15),
    (246, "focus:", "IA agéntica · redes privadas · Rust/Tauri", "flame", 15),
]
EXPERTISE = [
    # (y, folder, items). Items start at x=168 and must end at x<=600,
    # leaving a 26px gutter before the meters panel at x=626.
    (304, "backend/", "Java · Spring · Kotlin · Go · Rust · POO · DTOs"),
    (326, "frontend/", "React · Next.js · TypeScript · Tailwind · Vite"),
    (348, "mobile/", "Android · Compose · Expo · React Native · PWA"),
    (370, "qa/", "JUnit · Vitest · Cypress · pytest · Sonar · CI"),
    (392, "ai/", "MCP · DSH · Gemini · Ollama · agentes"),
    (414, "infra/", "Docker · Tailscale · Vercel · GitHub Actions"),
]
STATUS = "status: construyendo DSH Mobile · environment: producción · uptime: aprendiendo a diario"

ITEMS_X = 168
CONTENT_LIMIT_X = 600  # hard edge: the meters panel starts at x=626


def items_width(body: str, size: int = 15) -> float:
    """Estimate rendered width of a monospace run. Conservative on purpose."""
    return ITEMS_X + len(body) * size * 0.605


def check_margins() -> None:
    """Fail loudly if any expertise line crosses into the meters panel."""
    bad = [
        (folder or "…", round(items_width(items)))
        for _, folder, items in EXPERTISE
        if items_width(items) > CONTENT_LIMIT_X
    ]
    if bad:
        detail = ", ".join(f"{name}→x{end}" for name, end in bad)
        raise SystemExit(f"margin overflow past x{CONTENT_LIMIT_X}: {detail}")


def text(x, y, body, fill, size=13, anchor=None, weight=None) -> str:
    attrs = f'x="{x}" y="{y}" fill="{fill}" font-family="{MONO}" font-size="{size}"'
    if anchor:
        attrs += f' text-anchor="{anchor}"'
    if weight:
        attrs += f' font-weight="{weight}"'
    return f"  <text {attrs}>{body}</text>"


def meter(value: float) -> str:
    """A ten-cell block meter. Partial cells round to the nearest cell."""
    filled = round(value / 100 * BAR_CELLS)
    return "█" * filled + "░" * (BAR_CELLS - filled)


def render(values: list[float], theme: str) -> str:
    c = THEMES[theme]
    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}" role="img" aria-labelledby="title desc">',
        '  <title id="title">Joseph Varón — Full Stack Developer</title>',
        '  <desc id="desc">Terminal card with Joseph\'s location, mission, current '
        'focus, expertise folders and self-assessed skill meters.</desc>',
        "",
        "  <!-- window chrome -->",
        f'  <rect width="{W}" height="{H}" rx="16" fill="{c["bg"]}"/>',
        f'  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="{c["line"]}"/>',
        f'  <circle cx="34" cy="30" r="6" fill="{c["red"]}"/>',
        f'  <circle cx="56" cy="30" r="6" fill="{c["yellow"]}"/>',
        f'  <circle cx="78" cy="30" r="6" fill="{c["green"]}"/>',
        text(106, 36, "joseph12n@fedora — ~/profile", c["muted"], 14),
        text(932, 36, "bash", c["dim"], 14, anchor="end"),
        f'  <path d="M20 58H940" stroke="{c["line"]}"/>',
        "",
        "  <!-- ================= left panel ================= -->",
        text(34, 92, "❯ whoami", c["flame"], 17, weight="700"),
        text(34, 124, "joseph_varon", c["text"], 16),
        text(176, 124, "—", c["muted"], 16),
        text(200, 124, "Full Stack Developer", c["ember"], 16),
        f'  <path d="M34 140H606" stroke="{c["panel2"]}"/>',
    ]
    for y, label, value, colour, size in DETAIL:
        p.append(text(34, y, label, c["muted"], size))
        p.append(text(132, y, value, c[colour], size))
    p += [
        "",
        text(34, 280, "❯ ls expertise/", c["flame"], 17, weight="700"),
    ]
    for y, folder, items in EXPERTISE:
        if folder:
            p.append(text(34, y, folder, c["ember"], 15))
        p.append(text(ITEMS_X, y, items, c["items"], 15))

    p += [
        "",
        "  <!-- ================= right panel ================= -->",
        f'  <rect x="626" y="74" width="314" height="330" rx="9" fill="{c["panel2"]}" stroke="{c["line"]}"/>',
        text(648, 100, "SKILL METERS", c["amber"], 13, weight="700"),
        text(918, 100, "SELF-ASSESSED · 0–100", c["dim"], 10, anchor="end"),
        f'  <path d="M648 112H918" stroke="{c["line"]}"/>',
    ]
    for index, (label, value) in enumerate(zip(METER_LABELS, values)):
        y = METER_Y0 + index * METER_STEP
        p.append("")
        p.append(text(METER_X, y, f"{label:<9}", c["muted"], 13))
        p.append(text(BAR_X, y, meter(value), c["flame"], 13))
        p.append(text(VALUE_X, y, f"{value:g}", c["text"], 13, anchor="end"))

    p += [
        "",
        f'  <path d="M648 330H918" stroke="{c["line"]}"/>',
        text(648, 356, "os", c["muted"], 13),
        text(700, 356, "Fedora", c["amber"], 13),
        text(648, 380, "utc", c["muted"], 13),
        text(700, 380, "UTC-5", c["amber"], 13),
        text(780, 380, "· bogota", c["dim"], 13),
        "",
        "  <!-- ================= status line ================= -->",
        f'  <path d="M20 436H940" stroke="{c["line"]}"/>',
        text(34, 452, STATUS, c["dim"], 12),
        "</svg>",
    ]
    return "\n".join(p) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--skills", type=Path, default=SKILLS)
    parser.add_argument("--out", type=Path, default=OUT,
                        help="output prefix: writes <out>-dark.svg and <out>-light.svg")
    args = parser.parse_args()

    if not args.skills.exists():
        raise SystemExit(f"no such file: {args.skills}")
    axes = json.loads(args.skills.read_text(encoding="utf-8"))["axes"]
    values = [float(a["value"]) for a in axes]

    if len(values) != len(METER_LABELS):
        raise SystemExit(
            f"{args.skills.name} has {len(values)} axes but the card draws "
            f"{len(METER_LABELS)} meters. Add a row to METER_LABELS or drop an axis."
        )

    check_margins()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        dest = args.out.with_name(f"{args.out.name}-{theme}.svg")
        dest.write_text(render(values, theme), encoding="utf-8")
        pairs = ", ".join(f"{lbl}={v:g}" for lbl, v in zip(METER_LABELS, values))
        print(f"wrote {dest.relative_to(ROOT)}  ({len(values)} meters: {pairs})")


if __name__ == "__main__":
    main()
