<div align="center">

<a href="https://github.com/joseph12n">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
    <img src="assets/banner-light.svg" width="960" alt="Animated ASCII profile of Joseph Varón">
  </picture>
</a>

<br>

<h3>Productos completos y herramientas para agentes:<br>de la base de datos al bolsillo, con pruebas que lo respalden.</h3>

<p><code>Full Stack Developer</code> · <code>Bogotá, Colombia</code> · <code>ADSO @ SENA</code></p>

<p>
  <a href="#user-content-trabajo">trabajo destacado ↓</a> ·
  <a href="#user-content-stack">stack ↓</a> ·
  <a href="#user-content-evidencia">evidencia ↓</a> ·
  <a href="mailto:josephvaron45@gmail.com">email ↗</a>
</p>

</div>

---

## `$ whoami`

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/whoami-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/whoami-light.svg">
    <img src="assets/whoami-light.svg" width="900" alt="Terminal card with Joseph's profile, current focus, expertise and self-assessed skill meters">
  </picture>
</p>

---

## `$ cat now.yml`

```yaml
foco: agentes IA · redes privadas · productos completos
construyendo:
  - dsh-mobile       PWA + plugin de host para DeepSeek Harness · Tailscale Serve
  - confIA           micro-entrenador GovTech 2026 · Next.js · PostgreSQL · Gemini
  - rocket_debugger  Rust + Tauri · debugger y MCP para flujos Rocketbot
aprendiendo: Tailscale Serve · Rust/Tauri · diseño de producto
```

<sub>Actualizado en diciembre de 2026.</sub>

---

<a id="trabajo"></a>

## `$ ls projects/ --featured`

<sub>Casos con capturas reales y evidencia. El detalle técnico completo vive en cada repo.</sub>

<table width="100%">
  <tbody>
    <tr>
      <td width="64%" valign="top">
        <h3>01 · DSH Mobile</h3>
        <p><strong>Tus sesiones de DeepSeek Harness, en el bolsillo.</strong></p>
        <p>El agente corre en el PC; el teléfono es el mando. Una PWA instalable y un plugin que vive dentro de DSH: lee la transcripción, responde y aprueba preguntas, ejecuta slash commands y administra el host. Contrato versionado <code>dsh-mobile/1</code> en Zod y pairing por QR con token por dispositivo.</p>
        <p><code>teléfono ── HTTPS ─▶ tailscale serve ──▶ 127.0.0.1:6768</code></p>
        <p>El listener es solo loopback: Tailscale Serve le pone TLS y el nombre del tailnet, sin abrir puertos ni nube intermedia. El teléfono no ejecuta un segundo agente ni manda la transcripción a un tercero.</p>
        <p>
          <code>636 pruebas · CI</code> <code>Quality Gate OK</code> <code>v0.3.2</code>
          <br>
          <code>1.049 descargas npm · últimos 30 días</code>
        </p>
        <p><a href="https://github.com/joseph12n/dsh-mobile">repo ↗</a> · <a href="https://www.npmjs.com/package/@deepseekharness-mobile/companion">npm ↗</a> · <a href="https://github.com/joseph12n/dsh-mobile/actions">CI ↗</a> · <a href="https://sonarcloud.io/summary/new_code?id=joseph12n_dsh-mobile">Sonar ↗</a> · <a href="https://github.com/joseph12n/dsh-mobile/blob/main/docs/phone-setup.md">setup con Tailscale ↗</a></p>
      </td>
      <td width="36%" valign="top" align="center">
        <a href="https://github.com/joseph12n/dsh-mobile"><img src="assets/projects/dsh-mobile.png" width="220" alt="DSH Mobile: tarjeta de permiso de Bash dentro de la conversación"></a>
        <br>
        <sub>DSH Mobile · permiso inline · captura real</sub>
      </td>
    </tr>
  </tbody>
</table>

<table width="100%">
  <tbody>
    <tr>
      <td width="50%" valign="top" align="center">
        <a href="https://confia-govtech.vercel.app/"><img src="assets/projects/confia.png" width="390" alt="ConfIA: cabina de práctica con una persona ciudadana simulada"></a>
        <br>
        <sub>ConfIA · cabina de práctica · demo pública · captura real</sub>
      </td>
      <td width="50%" valign="top">
        <h3>02 · ConfIA</h3>
        <p><strong>Micro-entrenador conversacional para el servicio a la ciudadanía.</strong></p>
        <p>Convierte el Manual de Servicio v3 de Bogotá en prácticas de 1 a 10 turnos con voz y evaluación en 4 competencias. Demo pública; auth por documento hasheado y tablero institucional sin PII.</p>
        <p><strong>Mi rol:</strong> equipo de 4 · arquitectura · contratos Zod · auth/seguridad · PostgreSQL · CI/CD y merges — 72 commits.</p>
        <p>
          <code>Quality Gate OK</code> <code>0 bugs · 0 vulnerabilidades</code>
          <br>
          <code>~4,7 turnos · 51% menos</code>
        </p>
        <p><a href="https://confia-govtech.vercel.app/">demo ↗</a> · <a href="https://github.com/joseph12n/confIA">repo ↗</a> · <a href="https://sonarcloud.io/summary/new_code?id=joseph12n_confIA">Sonar ↗</a></p>
      </td>
    </tr>
  </tbody>
</table>

<table width="100%">
  <tbody>
    <tr>
      <td width="56%" valign="top">
        <h3>03 · rocket_debugger</h3>
        <p><strong>Depura flujos de Rocketbot con agentes — en un solo <code>.exe</code>.</strong></p>
        <p>GUI + servidor MCP + CLI en un binario Rust/Tauri. Lee <code>robot.db</code> en solo lectura, atribuye errores al snapshot que estaba vivo, redacta secretos y arma context packs ~6,3× más cortos.</p>
        <p><strong>Alcance:</strong> 18 reglas de lint · 33 + 6 herramientas MCP · 28 robots reales en 3 bases · <code>102.052 → 16.326</code> tokens.</p>
        <p>
          <code>CI ✓</code>
          <code>v0.2.0</code>
          <code>6,3× menos contexto</code>
          <code>un solo binario</code>
        </p>
        <p><a href="https://github.com/joseph12n/rocket_debugger">repo ↗</a> · <a href="https://github.com/joseph12n/rocket_debugger/releases">release ↗</a> · <a href="https://github.com/joseph12n/rocket_debugger/actions">CI ↗</a></p>
      </td>
      <td width="44%" valign="top" align="center">
        <a href="https://github.com/joseph12n/rocket_debugger"><img src="assets/projects/rocket-debugger.png" width="330" alt="Rocketbot Studio Inspector: vista Lint con reglas detectadas y prompt editable para agentes"></a>
        <br>
        <sub>Rocketbot Studio Inspector · vista Lint · captura real</sub>
      </td>
    </tr>
  </tbody>
</table>

### 04 · mitt + mott

Punto de venta para bares en dos piezas: **[mitt](https://github.com/joseph12n/mitt)** es el hub en Go (catálogo, cuentas por mesa con cobro automático, dashboard del día y API LAN para clientes offline) y **[mott](https://github.com/joseph12n/mott)** es la app nativa en Kotlin para meseros (mesas, pedidos, cuenta automática, offline-first que sincroniza con el hub).

<code>66 pruebas en mott</code> · <code>hub LAN + cliente offline-first</code> · <code>Go + Kotlin</code>

<details>
<summary><code>ls --all ./repos</code></summary>

<br>

- **[KN-Store](https://github.com/joseph12n/knstore)** — e-commerce para una zapatería: catálogo, roles, inventario en tiempo real y envíos. Backend en Spring Boot + MongoDB; frontend en [KN-StoreJS](https://github.com/joseph12n/KN-StoreJS) (Next.js + React 19); reportes de QA en [pruebas](https://github.com/joseph12n/pruebas).
- **[Dumy](https://github.com/joseph12n/Dumy)** — finanzas personales offline (Expo + React Native + SQLite) con un asistente de 12 skills y OCR en el dispositivo. [Descargar el APK](https://github.com/joseph12n/Dumy/releases/latest).
- **[Lab Supplies Calculator](https://github.com/joseph12n/calculadora-insumos)** — app Android para contar insumos de laboratorio, pensada para adultos mayores: botones grandes, sin internet y lectura de números desde una foto con ML Kit. Kotlin + Compose + Room.
- **[Solanium](https://github.com/joseph12n/solanium)** — SaaS de facturación multi-tenant: cada cliente activa su cuenta con un token y la interfaz se adapta a su negocio. Next.js 14 + Tailwind.
- **[Residential Management](https://github.com/joseph12n/conjuntos_residenciales-main)** — mi primer sistema armado a mano: reservas para conjuntos residenciales. PHP + MySQL.

<sub>Primeros ejercicios: [`qasepy`](https://github.com/joseph12n/qasepy) · [`project-yml`](https://github.com/joseph12n/project-yml) · [`BackendSena`](https://github.com/joseph12n/BackendSena) · [`Java_docs`](https://github.com/joseph12n/Java_docs) · [`ambiente104`](https://github.com/joseph12n/ambiente104)</sub>

</details>

---

<a id="stack"></a>

## `$ cat tech-stack.yml`

<table width="100%">
  <thead>
    <tr>
      <th colspan="2" align="left"><code>joseph12n:~$ cat tech-stack.yml</code></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td width="50%" valign="top"><code>├─ ⚙ backend:</code><br><br>
        <img src="assets/icons/java.svg" alt="Java">
        <img src="assets/icons/kotlin.svg" alt="Kotlin">
        <img src="assets/icons/spring-boot.svg" alt="Spring Boot">
        <img src="assets/icons/maven.svg" alt="Maven">
        <img src="assets/icons/gradle.svg" alt="Gradle">
        <img src="assets/icons/go.svg" alt="Go"><br>
        <sub><code>Java · Kotlin · Spring Boot · Maven · Gradle · Go</code></sub>
      </td>
      <td width="50%" valign="top"><code>├─ ⚛ frontend_web:</code><br><br>
        <img src="assets/icons/react.svg" alt="React">
        <img src="assets/icons/next-js.svg" alt="Next.js">
        <img src="assets/icons/typescript.svg" alt="TypeScript">
        <img src="assets/icons/tailwind.svg" alt="Tailwind">
        <img src="assets/icons/vite.svg" alt="Vite">
        <img src="assets/icons/node-js.svg" alt="Node.js"><br>
        <sub><code>React · Next.js · TypeScript · Tailwind · Vite · Node.js</code></sub>
      </td>
    </tr>
    <tr>
      <td width="50%" valign="top"><code>├─ ▸ mobile_apps:</code><br><br>
        <img src="assets/icons/android.svg" alt="Android">
        <img src="assets/icons/jetpack-compose.svg" alt="Jetpack Compose">
        <img src="assets/icons/expo.svg" alt="Expo"><br>
        <sub><code>Android · Jetpack Compose · Expo</code></sub>
      </td>
      <td width="50%" valign="top"><code>├─ ◆ desktop:</code><br><br>
        <img src="assets/icons/rust.svg" alt="Rust">
        <img src="assets/icons/tauri.svg" alt="Tauri"><br>
        <sub><code>Rust · Tauri</code></sub>
      </td>
    </tr>
    <tr>
      <td width="50%" valign="top"><code>├─ ▣ data_storage:</code><br><br>
        <img src="assets/icons/mongodb.svg" alt="MongoDB">
        <img src="assets/icons/postgresql.svg" alt="PostgreSQL">
        <img src="assets/icons/mysql.svg" alt="MySQL">
        <img src="assets/icons/redis.svg" alt="Redis">
        <img src="assets/icons/sqlite.svg" alt="SQLite"><br>
        <sub><code>MongoDB · PostgreSQL · MySQL · Redis · SQLite</code></sub>
      </td>
      <td width="50%" valign="top"><code>├─ ◉ qa_quality:</code><br><br>
        <img src="assets/icons/junit-5.svg" alt="JUnit 5">
        <img src="assets/icons/vitest.svg" alt="Vitest">
        <img src="assets/icons/cypress.svg" alt="Cypress">
        <img src="assets/icons/pytest.svg" alt="pytest">
        <img src="assets/icons/qase.svg" alt="Qase"><br>
        <sub><code>JUnit 5 · Vitest · Cypress · pytest · Qase</code></sub>
      </td>
    </tr>
    <tr>
      <td width="50%" valign="top"><code>├─ ✦ ai_agentic:</code><br><br>
        <img src="assets/icons/mcp.svg" alt="MCP">
        <img src="assets/icons/deepseek.svg" alt="DeepSeek">
        <img src="assets/icons/gemini.svg" alt="Gemini">
        <img src="assets/icons/ollama.svg" alt="Ollama">
        <img src="assets/icons/opencode.svg" alt="OpenCode"><br>
        <sub><code>MCP · DeepSeek · Gemini · Ollama · OpenCode</code></sub>
      </td>
      <td width="50%" valign="top"><code>╰─ ☁ infra_cloud:</code><br><br>
        <img src="assets/icons/docker.svg" alt="Docker">
        <img src="assets/icons/github-actions.svg" alt="GitHub Actions">
        <img src="assets/icons/tailscale.svg" alt="Tailscale">
        <img src="assets/icons/vercel.svg" alt="Vercel">
        <img src="assets/icons/aws.svg" alt="AWS">
        <img src="assets/icons/azure.svg" alt="Azure"><br>
        <sub><code>Docker · GitHub Actions · Tailscale · Vercel · AWS · Azure</code></sub>
      </td>
    </tr>
  </tbody>
  <tfoot>
    <tr>
      <td colspan="2"><sub><code>status: construyendo DSH Mobile · environment: fedora · editor: vscode</code></sub></td>
    </tr>
  </tfoot>
</table>

---

## `$ radar --self-assessed`

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/radar-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/radar-light.svg">
    <img src="assets/radar-light.svg" width="560" alt="Radar de habilidades autoevaluadas en ocho ejes: backend, frontend, mobile, QA, datos, IA, infra y Rust">
  </picture>
</p>

<p align="center"><sub><code>autoevaluación 0–100</code> · no es una métrica verificable · se edita con <code>scripts/radar.py --rate</code></sub></p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/radar-langs-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/radar-langs-light.svg">
    <img src="assets/radar-langs-light.svg" width="380" alt="Radar de lenguajes más usados, generado desde la API de GitHub">
  </picture>
</p>

<p align="center"><sub><code>language mix · auto · GitHub API</code></sub></p>

---

<a id="evidencia"></a>

## `$ ./telemetry --live`

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/telemetry-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/telemetry-light.svg">
    <img src="assets/telemetry-light.svg" width="860" alt="Panel de telemetría auto-generada: descargas npm, Quality Gates, días de contribución y heatmap de los últimos doce meses">
  </picture>
</p>

<p align="center"><sub><code>⟳ auto-generado</code> por un workflow nocturno · fuentes: <a href="https://www.npmjs.com/package/@deepseekharness-mobile/companion">npm</a> · <a href="https://sonarcloud.io/summary/new_code?id=joseph12n_dsh-mobile">SonarCloud</a> · <a href="https://github.com/users/joseph12n/contributions">contribuciones</a></sub></p>

---

## `$ connect --socials`

<div align="center">

<a href="https://www.linkedin.com/in/joseph-varon"><kbd>LinkedIn ↗</kbd></a>&nbsp;&nbsp;<a href="mailto:josephvaron45@gmail.com"><kbd>Email ↗</kbd></a>&nbsp;&nbsp;<a href="https://github.com/joseph12n?tab=repositories"><kbd>GitHub ↗</kbd></a>

<br><br>

Si quieres hablar de un proyecto o tienes una duda, escríbeme sin problema.

</div>

---

<div align="center">
  <sub>
    Hecho desde <code>assets/</code> y <code>scripts/</code> · el radar, la tarjeta y la telemetría se regeneran en GitHub Actions ·
    capturas reales de los productos (diciembre de 2026) · iconos de marca:
    <a href="https://simpleicons.org">Simple Icons</a> (CC0) y SkillIcons ·
    gopher © Renee French (CC BY 3.0)
  </sub>
</div>
