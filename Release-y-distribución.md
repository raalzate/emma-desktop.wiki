# Release y distribución

Proceso completo en `docs/RELEASE.md`; la mecánica verificada la corre el skill `/release`.

## Workflows

| Workflow | Archivo | Lo dispara | Qué hace |
|---|---|---|---|
| CI | `.github/workflows/ci.yml` | cada push/PR a `main` | corre `pnpm gate`; es el check que exige la protección de rama |
| Build and Publish Release | `.github/workflows/release-build.yml` | tag `v*` o disparo manual | matriz mac/win/linux con electron‑builder; con tag, crea el **borrador** de release |
| Pages | `.github/workflows/pages.yml` | cambios en `site/` | publica la vitrina en `gh-pages` |

Dos etapas a propósito: la matriz empaqueta y sube artefactos; un único job `release` los baja y crea el borrador (publicar desde la matriz sería una carrera de tres jobs contra el mismo tag). Antes de empaquetar, cada job corre el **smoke de producción**: lanza Electron por el camino empaquetado y exige que el renderer cargue con contenido.

## Artefactos

| SO | Formato |
|---|---|
| macOS (Apple Silicon) | `EMMA-<versión>-arm64.dmg` |
| Windows | `EMMA.Setup.<versión>.exe` (NSIS) |
| Linux | `EMMA-<versión>.AppImage` |

`fail_on_unmatched_files: true` pone rojo el job si falta un formato: un release sin un instalador no debe salir verde.

### Qué lleva el instalador y qué baja la primera vez

Desde **v0.9.1** (Latest, 2026‑10‑13) el instalador incluye el **runtime WASM de onnxruntime** (`ort-wasm-simd-threaded.jsep.wasm`, unos **21,6 MB**), que Kokoro y Whisper usaban desde jsdelivr. En cada build, `scripts/copy-ort-wasm.mjs` lo copia de `@huggingface/transformers` a `public/ort/` (ignorado en git) y la app lo sirve desde `app://-/ort/`. Si el script no encuentra el runtime, el build falla.

Lo que el usuario descarga después de instalar, una sola vez y desde la propia app:

| Qué | Tamaño | Cuándo |
|---|---|---|
| Modelo Gemma 4 `.litertlm` (E2B o E4B) | ~2–3 GB | al configurar el modo local |
| Modelo de voz Kokoro‑82M | ~326 MB | la primera vez que Emma habla; mientras tanto suena la voz del sistema |

Después, todo funciona sin conexión. Desde **v0.9.2** el motor de Gemma (`@litert-lm/core`) y su WASM (dos variantes, unos 37 MB) también van dentro del instalador (#248), así que la app ya no pide nada a un CDN en tiempo de ejecución.

## Notas de release (bloqueante)

El cuerpo del release es `docs/releases/<versión>.md`. La regla RELEASE del lint (señal del gate) exige que exista para la versión de `package.json`, que tenga `### Cambios`, `### Descargas` y `### Requisitos`, y que nombre la versión. Las notas se escriben **para quien instala**, no para quien programó.

## Publicar por tag

1. Bump de `version` + notas en el mismo PR (el gate no pasa sin las notas).
2. `main` limpia, gate verde local, CI verde en el commit exacto.
3. `git tag -a v<versión> && git push origin v<versión>`.
4. Esperar el build y revisar el borrador: tres instaladores y notas correctas.
5. **Publicar a mano** (GitHub → Releases → Publish, o `gh release edit v<versión> --draft=false --latest`). El borrador existe para que un humano mire antes del paso irreversible.

Así salieron v0.6.0 a v0.9.1, todas publicadas; v0.1.1 sigue en borrador y v0.1.0 quedó retirada de hecho. El historial está en [[Alcance y producto]].

## Firma

Hoy sin certificado: firma **ad‑hoc** en macOS (Apple Silicon exige al menos eso o el binario sale «dañado»). El workflow decide antes, con el secret `CSC_LINK`, cuál paso corre: GitHub expande un secret ausente a cadena vacía y electron‑builder la trata como certificado. Con secrets de Apple/Windows presentes, cambia solo al paso firmado y notarizado.

| SO | Aviso | Cómo pasarlo |
|---|---|---|
| macOS | «no se puede verificar el desarrollador» | clic derecho → Abrir (una vez) |
| Windows | SmartScreen | «Más información» → «Ejecutar de todas formas» |
| Linux | sin permiso de ejecución | `chmod +x` |

## Auto‑update (v0.3.0)

`electron-updater`: aviso de versión nueva, descarga e instalación al salir donde la plataforma lo permite; en macOS con firma ad‑hoc, aviso + descarga manual.

## Vitrina pública

https://raalzate.github.io/emma-desktop/ — sitio estático en `site/` con capturas reales de la app (al día con v0.9.1, PR #254; describe la versión descargable y se recaptura con el próximo release), explicación del ciclo de una sesión, el principio local‑first y botones de descarga que la API de GitHub reescribe con el instalador de cada plataforma (sin red caen a `/releases/latest`).
