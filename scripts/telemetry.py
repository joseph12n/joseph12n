#!/usr/bin/env python3
"""Telemetría auto-generada de joseph12n (GitHub · npm · SonarCloud).

Corre en CI — GitHub Actions, ubuntu-latest, Python 3.12/3.13 — y solo usa la
biblioteca estándar: sin pip y sin tokens obligatorios. Consulta en vivo:

  * GitHub       contribuciones públicas (HTML) y repos públicos (API, opcional)
  * npm          descargas del último mes y última versión publicada
  * SonarCloud   Quality Gate de joseph12n_dsh-mobile y joseph12n_confIA

y escribe tres archivos que el workflow commitea:

  assets/telemetry-dark.svg   tarjeta para fondo oscuro
  assets/telemetry-light.svg  la misma tarjeta con la paleta clara
  assets/metrics.json         los números crudos que muestran las tarjetas
                              (generated_at, npm, sonar, contributions, repos
                              y las URLs de origen en sources)

Uso:
    python scripts/telemetry.py
    python scripts/telemetry.py --out assets/telemetry --json assets/metrics.json

Si una fuente crítica falla tras 3 intentos el script sale con código 1 sin
escribir nada: el workflow nocturno se pone rojo y los assets anteriores
quedan como estaban. Es preferible eso a publicar números viejos o inventados.
`repos` es la única fuente no crítica: si la API de GitHub limita la IP del
runner queda en `null` y se avisa por stderr. `GITHUB_TOKEN`/`GH_TOKEN` son
opcionales y solo suben el límite de la API de GitHub.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

USER = "joseph12n"
NPM_PACKAGE = "@deepseekharness-mobile/companion"
# (proyecto en SonarCloud, nombre corto para la tarjeta)
SONAR_PROJECTS = (
    ("joseph12n_dsh-mobile", "dsh-mobile"),
    ("joseph12n_confIA", "confIA"),
)

GITHUB_CONTRIBUTIONS = f"https://github.com/users/{USER}/contributions"
GITHUB_USER = f"https://api.github.com/users/{USER}"
NPM_DOWNLOADS = f"https://api.npmjs.org/downloads/point/last-month/{NPM_PACKAGE}"
NPM_LATEST = f"https://registry.npmjs.org/{NPM_PACKAGE}/latest"
SONAR_MEASURE = ("https://sonarcloud.io/api/measures/component"
                 "?component={project}&metricKeys=alert_status")

USER_AGENT = f"{USER}-profile-telemetry/1.0 (+https://github.com/{USER})"
TIMEOUT = 28   # segundos por intento
ATTEMPTS = 3
BACKOFF = 1.2  # segundos; se duplica entre intentos


class TelemetryError(RuntimeError):
    """Una fuente crítica no respondió o respondió algo que no sabemos leer."""


# --------------------------------------------------------------------------- #
# red
# --------------------------------------------------------------------------- #


def fetch(url: str, headers: dict[str, str] | None = None) -> bytes:
    """GET con 3 intentos y espera creciente. Devuelve el cuerpo o falla."""
    request_headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    request_headers.update(headers or {})
    last_error: Exception | None = None
    for attempt in range(1, ATTEMPTS + 1):
        try:
            request = urllib.request.Request(url, headers=request_headers)
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                return response.read()
        except (urllib.error.URLError, OSError, http.client.HTTPException) as exc:
            last_error = exc
            if attempt < ATTEMPTS:
                time.sleep(BACKOFF * 2 ** (attempt - 1))
    raise TelemetryError(f"{url}: fallo tras {ATTEMPTS} intentos ({last_error})")


def fetch_json(url: str, headers: dict[str, str] | None = None) -> dict:
    raw = fetch(url, headers)
    try:
        data = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TelemetryError(f"{url}: la respuesta no es JSON valido ({exc})") from exc
    if not isinstance(data, dict):
        raise TelemetryError(
            f"{url}: esperaba un objeto JSON y llego {type(data).__name__}"
        )
    return data


# --------------------------------------------------------------------------- #
# fuentes
# --------------------------------------------------------------------------- #

# El calendario de contribuciones es HTML público. Cada celda es un <td> con
# data-date y data-level (0..4). GitHub las entrega agrupadas por día de la
# semana —todos los domingos, después todos los lunes…—, así que la fecha real
# de cada celda es la única fuente de orden válida.
TAG_TD = re.compile(r"<td\b[^>]*>", re.IGNORECASE)
ATTR_DATE = re.compile(r'data-date=["\'](\d{4}-\d{2}-\d{2})["\']')
ATTR_LEVEL = re.compile(r'data-level=["\']([0-4])["\']')


def parse_contributions(html: str) -> list[dict]:
    """Devuelve [{date, level}] ordenado por fecha; falla si el HTML no cuadra."""
    levels: dict[str, int] = {}
    for tag in TAG_TD.findall(html):
        date_match = ATTR_DATE.search(tag)
        if not date_match:
            continue
        day = date_match.group(1)
        level_match = ATTR_LEVEL.search(tag)
        if not level_match:
            raise TelemetryError(f"GitHub contributions: celda {day} sin data-level")
        if day in levels:
            raise TelemetryError(f"GitHub contributions: fecha duplicada {day}")
        levels[day] = int(level_match.group(1))

    if not levels:
        raise TelemetryError(
            "GitHub contributions: no encontre celdas data-date/data-level; "
            "cambio el HTML?"
        )

    ordered = sorted(levels.items())
    try:
        first = date.fromisoformat(ordered[0][0])
        last = date.fromisoformat(ordered[-1][0])
    except ValueError as exc:
        raise TelemetryError(f"GitHub contributions: fecha invalida ({exc})") from exc

    expected = (last - first).days + 1
    if expected != len(ordered):
        raise TelemetryError(
            f"GitHub contributions: rango discontinuo ({first} a {last}: son "
            f"{expected} dias y llegaron {len(ordered)})"
        )
    # El calendario anual ronda los 365 días; mucho menos que eso es una
    # respuesta truncada, no un perfil tranquilo.
    if len(ordered) < 300:
        raise TelemetryError(
            f"GitHub contributions: solo {len(ordered)} dias en la respuesta"
        )
    return [{"date": day, "level": level} for day, level in ordered]


def fetch_contributions() -> list[dict]:
    html = fetch(GITHUB_CONTRIBUTIONS, {"Accept": "text/html"}).decode(
        "utf-8", "replace"
    )
    return parse_contributions(html)


def fetch_npm() -> dict:
    downloads = fetch_json(NPM_DOWNLOADS)
    latest = fetch_json(NPM_LATEST)
    try:
        count = int(downloads["downloads"])
        start = date.fromisoformat(downloads["start"]).isoformat()
        end = date.fromisoformat(downloads["end"]).isoformat()
        version = str(latest["version"]).strip()
    except (KeyError, TypeError, ValueError) as exc:
        raise TelemetryError(f"npm: respuesta inesperada ({exc})") from exc

    echoed = downloads.get("package")
    if echoed is not None and echoed != NPM_PACKAGE:
        raise TelemetryError(
            f"npm: pedi {NPM_PACKAGE} y la respuesta dice {echoed!r}"
        )
    if count < 0 or not version or start > end:
        raise TelemetryError(
            f"npm: valores invalidos (downloads={count}, version={version!r}, "
            f"{start}..{end})"
        )
    return {
        "package": NPM_PACKAGE,
        "version": version,
        "downloads": count,
        "downloads_start": start,
        "downloads_end": end,
    }


def fetch_sonar() -> dict[str, str]:
    """Quality Gate (alert_status) de cada proyecto, en el orden de la tarjeta."""
    statuses: dict[str, str] = {}
    for project, _short in SONAR_PROJECTS:
        data = fetch_json(SONAR_MEASURE.format(project=project))
        try:
            component = data["component"]
            measures = {m["metric"]: m.get("value") for m in component["measures"]}
            status = measures["alert_status"]
        except (KeyError, TypeError) as exc:
            raise TelemetryError(
                f"SonarCloud {project}: respuesta inesperada ({exc})"
            ) from exc
        key = component.get("key")
        if key is not None and key != project:
            raise TelemetryError(f"SonarCloud: pedi {project} y llego {key}")
        if not isinstance(status, str) or not status:
            raise TelemetryError(f"SonarCloud {project}: alert_status vacio")
        statuses[project] = status
    return statuses


def fetch_repos() -> int | None:
    """Repos públicos (dato opcional): si la API falla, se guarda null."""
    headers = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        data = fetch_json(GITHUB_USER, headers)
        count = int(data["public_repos"])
    except (TelemetryError, KeyError, TypeError, ValueError) as exc:
        print(
            f"aviso: repos publicos no disponibles ({exc}); metrics.json -> repos: null",
            file=sys.stderr,
        )
        return None
    return count if count >= 0 else None


def sonar_aggregate(statuses: dict[str, str]) -> str:
    """Un solo estado para el tile: OK solo si todos los proyectos están OK."""
    if all(status == "OK" for status in statuses.values()):
        return "OK"
    for state in ("ERROR", "WARN"):
        if state in statuses.values():
            return state
    return next(iter(statuses.values()))


def sonar_meta(statuses: dict[str, str]) -> str:
    """`dsh-mobile + confIA` si todo OK; si no, el estado de cada proyecto.

    El caso normal ocupa 19 caracteres; el de fallo puede ser más largo y
    `fit_size` lo achica lo justo para que entre en el tile.
    """
    if all(status == "OK" for status in statuses.values()):
        return " + ".join(short for _, short in SONAR_PROJECTS)
    return " · ".join(f"{short} {statuses[project]}"
                      for project, short in SONAR_PROJECTS)


# --------------------------------------------------------------------------- #
# datos
# --------------------------------------------------------------------------- #


def build_metrics(days: list[dict], npm: dict, sonar: dict[str, str],
                  repos: int | None, moment: datetime) -> dict:
    total = len(days)
    active = sum(1 for day in days if day["level"] > 0)
    return {
        "generated_at": moment.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "npm": npm,
        "sonar": {
            "quality_gate": sonar_aggregate(sonar),
            "proyectos": sonar,
        },
        "contributions": {
            "total_days": total,
            "active_days": active,
            "first_date": days[0]["date"],
            "last_date": days[-1]["date"],
            "days": days,
        },
        "repos": repos,
        # Procedencia: de dónde salió cada bloque, para poder auditarlo.
        "sources": {
            "contributions": GITHUB_CONTRIBUTIONS,
            "npm_downloads": NPM_DOWNLOADS,
            "npm_registry": NPM_LATEST,
            "sonarcloud": [
                SONAR_MEASURE.format(project=project)
                for project, _short in SONAR_PROJECTS
            ],
            "github_user": GITHUB_USER,
        },
    }


def metrics_json(metrics: dict) -> str:
    """JSON estable y amigable para el diff: un día de contribuciones por línea.

    json.dumps(indent=2) partiría cada {date, level} en cuatro líneas (~1.800
    líneas por corrida); con un día por línea el diff nocturno solo toca el día
    que entra y el que sale. El resto se indenta con json.dumps normal.
    """
    marker = "@@CONTRIBUTION_DAYS@@"
    shell = {
        **metrics,
        "contributions": {**metrics["contributions"], "days": marker},
    }
    text = json.dumps(shell, ensure_ascii=False, indent=2)
    needle = f'    "days": "{marker}"'
    if text.count(needle) != 1:
        raise AssertionError("no encontré el marcador de days en el JSON")
    lines = ",\n".join(
        "      " + json.dumps(day, ensure_ascii=False, separators=(", ", ": "))
        for day in metrics["contributions"]["days"]
    )
    replacement = '    "days": [\n' + lines + "\n    ]"
    return text.replace(needle, replacement) + "\n"


def write_atomic(path: Path, content: str) -> None:
    """LF siempre y reemplazo atómico para no dejar archivos a medias."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    try:
        tmp.write_text(content, encoding="utf-8", newline="\n")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


# --------------------------------------------------------------------------- #
# paletas y geometría
# --------------------------------------------------------------------------- #

MONO = "ui-monospace,SFMono-Regular,Consolas,monospace"
SANS = "ui-sans-serif,-apple-system,Segoe UI,Helvetica,Arial,sans-serif"

THEMES = {
    "dark": {
        "bg": "#160C05",
        "panel": "#1C0F08",
        "panel_heat": "#160C05",
        "line": "#4A2A15",
        "text": "#FFE0BE",
        "muted": "#A8714F",
        "dim": "#7A5233",
        "amber": "#FFC24A",
        "flame": "#FF8A2B",
        "sage": "#A6CFB3",
        "heat": ("#1A0F08", "#4C2711", "#8D3D11", "#D25D12", "#FF9A3D"),
    },
    "light": {
        "bg": "#FFF6EC",
        "panel": "#FFFFFF",
        "panel_heat": "#FFFFFF",
        "line": "#F0D3BC",
        "text": "#2A1408",
        "muted": "#94603F",
        "dim": "#A17C61",
        "amber": "#A8540A",
        "flame": "#C2410C",
        "sage": "#2F6B4F",
        "heat": ("#F3E3D5", "#F7C9A3", "#F09A5C", "#E2620F", "#B23F08"),
    },
}

W = 860
LEFT = 24
RIGHT = W - 24  # 836

# Los cuatro tiles no son iguales: el primero carga el nombre completo del
# paquete npm (30 caracteres mono) y el segundo la etiqueta más larga. Los
# anchos se ajustaron a ese contenido; la suma + gaps da exactamente 812.
TILE_WS = (214, 198, 186, 184)
TILE_GAP = 10
TILE_Y = 86
TILE_H = 100
TILE_PAD = 14
TILE_RX = 12

PANEL_Y = TILE_Y + TILE_H + 16   # 202
PANEL_PAD = 16
PANEL_RX = 12
CELL = 11
CELL_GAP = 3
PITCH = CELL + CELL_GAP          # 14
ROWS = 7

PANEL_HEADER_Y = PANEL_Y + 25    # 227
MONTH_Y = PANEL_Y + 48           # 250
GRID_Y = PANEL_Y + 56            # 258
GRID_BOTTOM = GRID_Y + ROWS * PITCH - CELL_GAP  # 353
PANEL_FOOT_Y = GRID_BOTTOM + 22  # 375
PANEL_BOTTOM = PANEL_FOOT_Y + 16 # 391
RULE_Y = PANEL_BOTTOM + 16       # 407
FOOTER_Y = RULE_Y + 18           # 425
H = FOOTER_Y + 19                # 444

MONTHS_ES = ("ene", "feb", "mar", "abr", "may", "jun",
             "jul", "ago", "sep", "oct", "nov", "dic")
# Filas 0=domingo … 6=sábado; como GitHub, solo se rotulan lunes/miércoles/viernes.
WEEKDAYS_ES = {1: "lun", 3: "mié", 5: "vie"}


# --------------------------------------------------------------------------- #
# helpers de SVG
# --------------------------------------------------------------------------- #


def esc(value: object) -> str:
    return (str(value).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def num(value: float) -> str:
    """Número corto para atributos SVG: 860.0 → 860, 10.50 → 10.5."""
    return f"{value:.1f}".rstrip("0").rstrip(".")


def text(x: float, y: float, body: object, *, fill: str, size: float,
         font: str = MONO, weight: int | None = None,
         anchor: str | None = None, spacing: float | None = None) -> str:
    attrs = [
        f'x="{num(x)}"', f'y="{num(y)}"', f'fill="{fill}"',
        f'font-family="{font}"', f'font-size="{num(size)}"',
    ]
    if weight is not None:
        attrs.append(f'font-weight="{weight}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if spacing is not None:
        attrs.append(f'letter-spacing="{num(spacing)}"')
    return f'<text {" ".join(attrs)}>{esc(body)}</text>'


def fit_size(body: str, base: float, width: float, *, minimum: float,
             advance: float = 0.62) -> float:
    """Achica una línea mono solo si no entra en `width`.

    `advance` (em por carácter) es conservador a propósito: Consolas, SF Mono
    y DejaVu Sans Mono no miden igual, y conviene reservar un poco de aire.
    """
    size = base
    while size > minimum and len(body) * size * advance > width:
        size -= 0.5
    return size


def thousands(value: int) -> str:
    """Separador de miles colombiano: 1049 → 1.049."""
    return f"{value:,}".replace(",", ".")


def grid_geometry(days: list[dict]) -> tuple[date, int]:
    """(domingo de la primera columna, cantidad de columnas) a partir de los días."""
    first = date.fromisoformat(days[0]["date"])
    grid_start = first - timedelta(days=(first.weekday() + 1) % 7)
    last = date.fromisoformat(days[-1]["date"])
    cols = (last - grid_start).days // 7 + 1
    return grid_start, cols


# --------------------------------------------------------------------------- #
# render
# --------------------------------------------------------------------------- #


def render(theme: str, metrics: dict, json_label: str) -> str:
    """Dibuja la tarjeta completa para `theme` ('dark' | 'light')."""
    t = THEMES[theme]
    npm = metrics["npm"]
    sonar = metrics["sonar"]["proyectos"]
    state = metrics["sonar"]["quality_gate"]
    contrib = metrics["contributions"]
    days = contrib["days"]
    total = contrib["total_days"]
    active = contrib["active_days"]
    version_txt = f"v{npm['version']}"
    downloads_txt = thousands(npm["downloads"])
    generated_date = metrics["generated_at"][:10]
    generated_hm = metrics["generated_at"][11:16]
    grid_start, cols = grid_geometry(days)

    sonar_detail = ", ".join(
        f"{short} {sonar[project]}" for project, short in SONAR_PROJECTS
    )
    title = f"{USER} · telemetría del perfil"
    desc = (
        f"Tarjeta de telemetría auto-generada de {USER}: {downloads_txt} "
        f"descargas npm en 30 días; Quality Gate {state} en SonarCloud "
        f"({sonar_detail}); {active} días activos de {total} con "
        f"contribuciones; última versión {version_txt} en npm."
    )

    p: list[str] = []
    p.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}" role="img" aria-labelledby="title desc" '
        f'font-family="{SANS}">'
    )
    p.append(f'  <title id="title">{esc(title)}</title>')
    p.append(f'  <desc id="desc">{esc(desc)}</desc>')

    # ---- tarjeta -----------------------------------------------------------
    p.append(f'  <rect width="{W}" height="{H}" rx="18" fill="{t["bg"]}"/>')
    p.append(
        f'  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" '
        f'fill="none" stroke="{t["line"]}"/>'
    )

    # ---- cabecera ----------------------------------------------------------
    p.append("")
    p.append("  <!-- cabecera: kicker + timestamp + título -->")
    p.append("  " + text(LEFT, 34, "⟳ AUTO-GENERADO", fill=t["sage"], size=10.5,
                         weight=700, spacing=1.3))
    p.append("  " + text(RIGHT, 34, f"generado {generated_date} · {generated_hm} UTC",
                         fill=t["muted"], size=10.5, anchor="end"))
    p.append(f'  <rect x="{LEFT}" y="46" width="3" height="22" rx="1.5" fill="{t["flame"]}"/>')
    p.append("  " + text(LEFT + 14, 66, "telemetría del perfil", fill=t["text"],
                         size=24, font=SANS, weight=700))

    # ---- cuatro tiles ------------------------------------------------------
    p.append("")
    p.append("  <!-- tiles: npm · sonar · contribuciones · versión -->")
    tiles = [
        {
            "value": downloads_txt,
            "color": t["amber"],
            "label": "descargas npm · 30 días",
            "meta": npm["package"],
            "title": f"{downloads_txt} descargas de {npm['package']} en los últimos 30 días",
        },
        {
            "value": state,
            "color": t["sage"] if state == "OK" else t["flame"],
            "label": "Quality Gate · SonarCloud",
            "meta": sonar_meta(sonar),
            "title": f"Quality Gate {state} en SonarCloud: {sonar_detail}",
        },
        {
            "value": str(active),
            "color": t["amber"],
            "label": "días con contribuciones",
            "meta": "últimos 12 meses",
            "title": f"{active} días con contribuciones de {total} en los últimos 12 meses",
        },
        {
            "value": version_txt,
            "color": t["amber"],
            "label": "última versión en npm",
            "meta": f"{NPM_PACKAGE.rsplit('/', 1)[-1]} · registry",
            "title": f"Última versión de {npm['package']} en npm: {npm['version']}",
        },
    ]
    if sum(TILE_WS) + TILE_GAP * 3 != RIGHT - LEFT:
        raise AssertionError("los anchos de los tiles no suman el ancho útil")

    x = LEFT
    for tile, width in zip(tiles, TILE_WS):
        inner = width - 2 * TILE_PAD
        value_size = fit_size(tile["value"], 30, inner, minimum=16)
        meta_size = fit_size(tile["meta"], 10, inner, minimum=8.5)
        dot_x, dot_y = x + width - 17, TILE_Y + 17
        p.append("  <g>")
        p.append(f'    <title>{esc(tile["title"])}</title>')
        p.append(
            f'    <rect x="{x}" y="{TILE_Y}" width="{width}" height="{TILE_H}" '
            f'rx="{TILE_RX}" fill="{t["panel"]}" stroke="{t["line"]}"/>'
        )
        # puntito "auto" (halo translúcido + núcleo, sin filtros)
        p.append(f'    <circle cx="{dot_x}" cy="{dot_y}" r="5" fill="{t["sage"]}" opacity="0.16"/>')
        p.append(f'    <circle cx="{dot_x}" cy="{dot_y}" r="2.2" fill="{t["sage"]}"/>')
        p.append("    " + text(x + TILE_PAD, TILE_Y + 46, tile["value"],
                               fill=tile["color"], size=value_size, weight=700))
        p.append("    " + text(x + TILE_PAD, TILE_Y + 69, tile["label"],
                               fill=t["text"], size=12.5, font=SANS, weight=600))
        p.append("    " + text(x + TILE_PAD, TILE_Y + 86, tile["meta"],
                               fill=t["muted"], size=meta_size))
        p.append("  </g>")
        x += width + TILE_GAP

    # ---- heatmap -----------------------------------------------------------
    p.append("")
    p.append("  <!-- panel de contribuciones: 53 columnas x 7 filas, domingo → sábado -->")
    p.append(
        f'  <rect x="{LEFT}" y="{PANEL_Y}" width="{RIGHT - LEFT}" '
        f'height="{PANEL_BOTTOM - PANEL_Y}" rx="{PANEL_RX}" '
        f'fill="{t["panel_heat"]}" stroke="{t["line"]}"/>'
    )
    inner_left = LEFT + PANEL_PAD
    inner_right = RIGHT - PANEL_PAD
    p.append("  " + text(inner_left, PANEL_HEADER_Y, "contribuciones · últimos 12 meses",
                         fill=t["text"], size=13, font=SANS, weight=600))
    p.append("  " + text(inner_right, PANEL_HEADER_Y,
                         f"{active} días activos · {total} días",
                         fill=t["sage"], size=10.5, weight=600, anchor="end"))

    grid_w = cols * PITCH - CELL_GAP
    grid_x = inner_right - grid_w  # alineado a la derecha con el borde del panel
    if grid_x < inner_left:
        raise TelemetryError(f"el heatmap no entra en la tarjeta: {cols} columnas")
    grid_y = GRID_Y

    # meses: se rotula la columna que contiene el primer día de cada mes.
    # Si dos etiquetas quedarían a menos de dos columnas, se omite la segunda.
    seen_months: set[tuple[int, int]] = set()
    last_label_col = -99
    for day in days:
        dt = date.fromisoformat(day["date"])
        key = (dt.year, dt.month)
        if key in seen_months:
            continue
        seen_months.add(key)
        col = (dt - grid_start).days // 7
        if col - last_label_col < 2:
            continue
        p.append("  " + text(grid_x + col * PITCH, MONTH_Y, MONTHS_ES[dt.month - 1],
                             fill=t["muted"], size=9.5))
        last_label_col = col

    # días de la semana: solo si queda gutter a la izquierda de la grilla
    weekday_x = grid_x - 8
    if weekday_x - 18 >= inner_left:
        for row, label in WEEKDAYS_ES.items():
            p.append("  " + text(weekday_x, grid_y + row * PITCH + 9, label,
                                 fill=t["muted"], size=9, anchor="end"))

    # celdas, agrupadas por nivel para no repetir fill en 368 <rect>
    buckets: list[list[str]] = [[] for _ in range(5)]
    for day in days:
        dt = date.fromisoformat(day["date"])
        offset = (dt - grid_start).days
        col, row = divmod(offset, ROWS)
        buckets[day["level"]].append(
            f'<rect x="{grid_x + col * PITCH}" y="{grid_y + row * PITCH}" '
            f'width="{CELL}" height="{CELL}" rx="2"/>'
        )
    for level, rects in enumerate(buckets):
        if not rects:
            continue
        p.append(f'  <g fill="{t["heat"][level]}">')
        p.extend("    " + rect for rect in rects)
        p.append("  </g>")

    # leyenda (derecha) y fuente (izquierda), en la misma línea bajo la grilla
    legend_size, square, sq_gap, gap = 9.5, 9, 3, 8
    x_mas = inner_right
    sq_end = x_mas - 16 - gap           # "más" mide ~16 px en mono 9.5
    sq_start = sq_end - (5 * square + 4 * sq_gap)
    x_menos = sq_start - gap
    p.append("  " + text(x_menos, PANEL_FOOT_Y, "menos", fill=t["muted"],
                         size=legend_size, anchor="end"))
    for i in range(5):
        sx = sq_start + i * (square + sq_gap)
        p.append(
            f'  <rect x="{num(sx)}" y="{PANEL_FOOT_Y - 8}" width="{square}" '
            f'height="{square}" rx="2" fill="{t["heat"][i]}"/>'
        )
    p.append("  " + text(x_mas, PANEL_FOOT_Y, "más", fill=t["muted"],
                         size=legend_size, anchor="end"))
    p.append("  " + text(inner_left, PANEL_FOOT_Y,
                         f"fuente: github.com/users/{USER}/contributions",
                         fill=t["muted"], size=9.5))

    # ---- footer ------------------------------------------------------------
    p.append("")
    p.append(f'  <path d="M{LEFT} {RULE_Y}H{RIGHT}" stroke="{t["line"]}"/>')
    footer = (f"⟳ generado {generated_date} por workflow nocturno · GitHub · "
              f"npm · SonarCloud · contribuciones · sin edición manual")
    p.append("  " + text(LEFT, FOOTER_Y, footer, fill=t["muted"], size=10.5))
    p.append("  " + text(RIGHT, FOOTER_Y, json_label, fill=t["muted"], size=10,
                         anchor="end"))

    p.append("</svg>")
    return "\n".join(p) + "\n"


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #


def display_path(path: Path) -> str:
    """Ruta relativa al repo si cae dentro; si no, solo el nombre."""
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.name


def main(argv: list[str] | None = None) -> int:
    # La consola de Windows puede venir en cp1252: que un caracter raro del
    # resumen no tumbe una corrida que ya escribio los archivos.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass

    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--out", type=Path, default=ROOT / "assets/telemetry", metavar="PREFIJO",
        help="prefijo de los SVG: escribe <PREFIJO>-dark.svg y "
             "<PREFIJO>-light.svg (default: assets/telemetry)",
    )
    parser.add_argument(
        "--json", type=Path, default=ROOT / "assets/metrics.json", metavar="RUTA",
        help="ruta de metrics.json (default: assets/metrics.json)",
    )
    args = parser.parse_args(argv)

    try:
        print(f"telemetria {USER} - consultando GitHub, npm y SonarCloud...")
        days = fetch_contributions()
        npm = fetch_npm()
        sonar = fetch_sonar()
        repos = fetch_repos()
        # La marca de tiempo es el momento en que ya tenemos todos los datos,
        # no el arranque: si la red tarda, "generado" sigue siendo honesto.
        now = datetime.now(timezone.utc)
        metrics = build_metrics(days, npm, sonar, repos, now)

        payload = metrics_json(metrics)
        json_label = display_path(args.json)
        outputs = [
            (args.out.with_name(f"{args.out.name}-dark.svg"),
             render("dark", metrics, json_label)),
            (args.out.with_name(f"{args.out.name}-light.svg"),
             render("light", metrics, json_label)),
            (args.json, payload),
        ]
        # Todo se calculó y renderizó en memoria; recién ahora se toca disco.
        for path, content in outputs:
            write_atomic(path, content)
    except TelemetryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    contrib = metrics["contributions"]
    _, cols = grid_geometry(days)
    sonar_detail = ", ".join(f"{short} {sonar[project]}"
                             for project, short in SONAR_PROJECTS)
    print(f"\ntelemetria de {USER} - {metrics['generated_at']}")
    print(f"  npm      {npm['package']}@{npm['version']} - "
          f"{thousands(npm['downloads'])} descargas "
          f"({npm['downloads_start']} -> {npm['downloads_end']})")
    print(f"  sonar    {metrics['sonar']['quality_gate']} - {sonar_detail}")
    print(f"  github   {contrib['active_days']} dias activos / {contrib['total_days']} dias "
          f"({contrib['first_date']} -> {contrib['last_date']}, {cols} columnas)")
    if repos is not None:
        print(f"  repos    {repos} publicos")
    for path, content in outputs:
        print(f"  escrito  {display_path(path)} ({len(content.encode('utf-8')) / 1024:.1f} KiB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
