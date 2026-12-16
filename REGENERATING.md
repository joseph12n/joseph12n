# Regenerar los assets

Los SVG de `assets/` están commiteados: GitHub no ejecuta nada, los muestra.
El workflow `Charts` regenera en CI todo lo que sale de datos públicos
(radares, tarjeta `whoami` y telemetría). El banner y las capturas de proyectos
se hacen en local y se commitean a mano.

```bash
# lo que corre el workflow nocturno, en orden
python scripts/whoami/render.py
python scripts/radar.py --data assets/skills.json -o assets/radar --values
python scripts/radar.py --github joseph12n -o assets/radar-langs \
    --limit 6 --values --title "joseph12n · language mix" --size 300
python scripts/telemetry.py
```

`charts.yml` hace todo eso y `commit_assets.sh` commitea solo si algo cambió.
El push dispara el workflow cuando cambian `assets/skills.json`,
`scripts/radar.py`, `scripts/whoami/render.py`, `scripts/telemetry.py` o el
propio workflow; además corre cada noche a las 05:23 UTC.

## La tarjeta `whoami` y los medidores

```bash
python scripts/whoami/render.py
# -> assets/whoami-dark.svg, assets/whoami-light.svg
```

Ambos leen los ocho valores de `assets/skills.json`: el mismo archivo que
alimenta el radar de habilidades, así que tarjeta y radar no pueden mostrar
números distintos. La tarjeta trae dos temas; el README los elige con
`<picture>` + `prefers-color-scheme`. El título del panel dice
`SELF-ASSESSED`: no es una métrica verificable.

## Calificar los ejes del radar

```bash
python scripts/radar.py --rate
```

Pregunta los ocho valores de 0 a 100; Enter deja el actual. Para cambiar los
nombres de los ejes:

```bash
python scripts/radar.py --rate --axes "Backend & APIs,Frontend & Web,Mobile & PWA,QA & entrega,Datos,IA & agentes,Infra & redes,Rust & sistemas"
```

Ese comando escribe `skills.json` y redibuja los radares (con `--size 320` por
defecto). **La tarjeta `whoami` tiene los mismos ocho números** y hay que
redibujarla aparte:

```bash
python scripts/whoami/render.py
```

`charts.yml` hace las dos cosas, así que un `git push` con el JSON nuevo basta.
Los valores actuales son una **autoevaluación** inicial del refresh de
diciembre de 2026, no una medición: pasalos por `--rate` para que sean tuyos.

El radar de lenguajes es el único que sale de la API de GitHub (públicos, con
`GITHUB_TOKEN` en CI). Necesita `--size 300` para que las etiquetas entren
legibles al ancho de 380 px con que se muestra; los valores son una mezcla de
lenguajes por bytes, con curva sqrt para que no quede una sola punta.

## La telemetría (`./telemetry --live`)

```bash
python scripts/telemetry.py
# -> assets/telemetry-dark.svg, assets/telemetry-light.svg, assets/metrics.json
```

Script stdlib (sin dependencias) que consulta:

- **GitHub**: contribuciones públicas (`github.com/users/joseph12n/contributions`)
  — 368 días, heatmap de 53 semanas × 7 días;
- **npm**: descargas del último mes y última versión de
  `@deepseekharness-mobile/companion`;
- **SonarCloud**: `alert_status` de `joseph12n_dsh-mobile` y `joseph12n_confIA`.

El SVG lleva la fecha de generación UTC y el JSON las fuentes y valores en
crudo. Como `generated_at` cambia en cada corrida, `metrics.json` se commitea
cada noche: la frescura es parte del dato. El número de pruebas (636) **no**
está en este panel: sigue siendo el badge del README de dsh-mobile; si querés
que sea telemetría de verdad, hay que leerlo del reporte del CI de ese repo.

## El banner

La foto está en `.gitignore`, así que este paso es local y no corre en CI.

```bash
# 1. recortar la persona y encuadrar a la retícula 300x340  (requiere rembg)
pip install rembg
python scripts/banner/prepare_portrait.py assets/source/portrait.jpg

# 2. generar
python scripts/banner/generate.py
```

El copy del `profile.yml` vive en `YAML_ROWS`, en `scripts/banner/generate.py`.
El refresh de diciembre de 2026 actualizó esas cadenas en el generador **y**
directamente en los dos `assets/banner-*.svg` commiteados, porque la foto
original no está en el repo; con la foto local, `generate.py` ya escribe el
mismo texto. Si volvés a cambiar el copy sin foto, cambiá las dos puntas.

Antes de generar los 870 KiB de cada tema, conviene iterar barato:

```bash
python scripts/banner/generate.py --preview   # solo la retícula ditherizada
python scripts/banner/still.py                # el frame del retrato
python scripts/banner/still.py linux          # el frame de un logo
```

Ajustes por variable de entorno, sin tocar el código:

| Variable | Por defecto | Para qué |
|---|---|---|
| `TRAVELLERS` | 600 | partículas en movimiento (900+ pesa ~910 KiB) |
| `HOLD_PARTICLES` | 2600 | densidad de la silueta en cada hold |
| `LOGO_SCALE` | 0.90 | tamaño del logo dentro del visor |
| `CROP_W`, `CROP_TOP`, `CROP_X` | 1.0, 0.0, 0.0 | recorte, para fotos sin encuadrar |
| `PORTRAIT` | `assets/source/portrait.png` | usar otra imagen |

## Las capturas de proyectos (`assets/projects/`)

Son capturas reales y se actualizan a mano; el detalle de origen y fecha está
en [`assets/projects/README.md`](assets/projects/README.md). Si cambia una UI,
sacá la captura nueva, redondeá las esquinas (como las actuales) y actualizá
ese archivo. El workflow no las toca.

## Los iconos de la tabla

```bash
python scripts/icons/fetch_icons.py          # descarga a assets/icons/
python scripts/icons/fetch_icons.py --table  # imprime el marcado del README
```

Cada ícono prueba sus fuentes en orden y valida la respuesta antes de
aceptarla. Importa, porque `skillicons.dev` devuelve HTTP 200 con un SVG
vacío para los slugs que no tiene: sin validación, el fallo aparece como una
celda en blanco y no como un error. `--table` sirve para reemplazar las filas
de la tabla si agregás o sacás herramientas.

Para agregar una herramienta, edita `STACK` en `scripts/icons/fetch_icons.py`
y corre los dos comandos. Si ninguna fuente tiene el ícono, el scraper lo
reporta y sale con código 1.

Estado actual: 38 iconos en ocho categorías (`backend`, `frontend_web`,
`mobile_apps`, `desktop`, `data_storage`, `qa_quality`, `ai_agentic`,
`infra_cloud`). No hay ícono de marca para SonarCloud, Firecrawl ni Playwright
en las dos fuentes, así que esas tecnologías se nombran en texto y no en la
tabla.

## Qué NO se regenera

- `assets/banner-*.svg`: necesitan `assets/source/portrait.jpg`, que está en
  `.gitignore`. Se generan en local.
- `assets/projects/*.png`: capturas reales; se actualizan a mano.
- `assets/source/anime-src.png`: se usa tal cual, sin procesar.

## Un detalle sobre los SVG animados

El banner usa SMIL, y los rasterizadores estáticos (cairosvg, ImageMagick, la
vista previa de muchos editores) solo muestran el **primer frame**. Para ver un
frame concreto de la animación:

```bash
python scripts/banner/still.py          # tu cara
python scripts/banner/still.py linux    # el hold de Tux
python scripts/banner/still.py go       # el hold del gopher
```

Para el movimiento real hay que abrirlo en un navegador.
