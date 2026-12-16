# Capturas reales de los productos

Las imágenes de esta carpeta son capturas reales de los productos, no mockups.
Se usan en `README.md` dentro de la sección `$ ls projects/ --featured` y se
actualizan a mano (no las regenera el workflow nocturno).

| Archivo | Producto | Origen | Fecha |
| --- | --- | --- | --- |
| `dsh-mobile.png` | DSH Mobile | `docs/assets/screenshots/03-conversation.png` de [`joseph12n/dsh-mobile`](https://github.com/joseph12n/dsh-mobile), `main` en `817ef78`; esquinas redondeadas | 16 dic 2026 |
| `confia.png` | ConfIA | captura de la demo pública <https://confia-govtech.vercel.app/> tras entrar con el acceso demo «Servidor Público · Red CADE»; esquinas redondeadas | 16 dic 2026 |
| `rocket-debugger.png` | Rocket Debugger | captura local de Rocketbot Studio Inspector (`studio/demo/robot.db`, pestaña Lint); la ruta local del prompt se redactó a `demo/robot.db`; esquinas redondeadas | 16 dic 2026 |

Notas:

- `confia.png` muestra la cabina de práctica con datos demo. El nombre que
  aparece («Camila Rojas · Red CADE») es la cuenta demo pública, no una persona
  real.
- `rocket-debugger.png` se capturó desde el visualizador web que forma parte
  de Rocket Debugger. La captura original incluía la ruta absoluta local en el
  prompt generado; se sustituyó por `demo/robot.db` antes de publicarla.
- Los PNG originales sin procesar no se versionan. Para regenerarlos: DSH
  Mobile desde el repo del proyecto; ConfIA y Rocket Debugger ejecutando sus
  demos y repitiendo la captura.
