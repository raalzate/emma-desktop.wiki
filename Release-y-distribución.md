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

## Notas de release (bloqueante)

El cuerpo del release es `docs/releases/<versión>.md`. La regla RELEASE del lint (señal del gate) exige que exista para la versión de `package.json`, que tenga `### Cambios`, `### Descargas` y `### Requisitos`, y que nombre la versión. Las notas se escriben **para quien instala**, no para quien programó.

## Publicar por tag

1. Bump de `version` + notas en el mismo PR (el gate no pasa sin las notas).
2. `main` limpia, gate verde local, CI verde en el commit exacto.
3. `git tag -a v<versión> && git push origin v<versión>`.
4. Esperar el build y revisar el borrador: tres instaladores y notas correctas.
5. **Publicar a mano**. El borrador existe para que un humano mire antes del paso irreversible.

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

https://raalzate.github.io/emma-desktop/ — sitio estático en `site/` con capturas reales de la app, explicación del ciclo de una sesión, el principio local‑first y botones de descarga que la API de GitHub reescribe con el instalador de cada plataforma (sin red caen a `/releases/latest`).
