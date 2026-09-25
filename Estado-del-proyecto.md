# Estado del proyecto

Fuente: `STATUS.md` del repo (lo imprime el hook SessionStart). Solo va lo verificado con un comando.

- **Fecha del último gate completo:** 2026‑09‑25
- **Rama:** `main` · **Veredicto:** VERDE (`pnpm gate`)
- **Forja:** https://github.com/raalzate/emma-desktop — `main` protegida (PR + check `gate`, aplica a admins)
- **Último release publicado:** v0.2.1 (2026‑09‑13, Latest)
- **Release v0.6.0 (2026‑09‑25):** tag `v0.6.0` sobre `main` (`eac7667`), build de release verde en las tres plataformas y **borrador** con `EMMA-0.6.0-arm64.dmg`, `EMMA.Setup.0.6.0.exe` y `EMMA-0.6.0.AppImage`. Incluye todo lo fusionado desde v0.2.1 (milestones v0.5.0 y v0.6.0 más el fix #188). Publicar el borrador es gesto del humano; al publicarse, la vitrina lo toma sola.
- **Vitrina:** https://raalzate.github.io/emma-desktop/

## Señales del gate

| Señal | Resultado |
|---|---|
| Self‑test del arnés | verde |
| Link‑check de docs | verde |
| Lint de convenciones | verde (PUREZA, ANY, SECRETO, CONSOLE, ONLY, INCIDENTE) |
| Artefactos en su lugar | verde (sin `specs/` local) |
| Diagramas sincronizados | verde (4 vistas BPMN, 77 elementos) |
| Typecheck | verde (app + electron) |
| Tests | verde — 1378 pruebas en 183 archivos |
| Build de producción | verde |
| Smoke de producción | verde en local y release; OMITIDA en CI (sin binario de Electron) |

## Milestones

| Milestone | Issues cerradas |
|---|---|
| Sprint 1 — Fundación e inmersión | 20 |
| Sprint 2 — Tutoría y andamiaje | 18 |
| Sprint 3 — Práctica guiada | 24 |
| Sprint 4 — Progreso y retención | 22 |
| v0.2.0 — Flujo conversacional | 34 |
| v0.2.1 — Correcciones de onboarding y chat | 4 |
| v0.3.0 — Auto‑update | 12 |
| v0.4.0 — Rediseño visual «Café sereno» | 9 |
| Arquitectura viva — diagramas sincronizados | 2 |
| v0.5.0 — Lecciones accionables, escena visible y voz obligatoria | 17 |
| v0.6.0 — Prácticas dinámicas | 5 |

## Deuda conocida

- **Vistas PFA desincronizadas** con lo fusionado el 2026‑09‑25 (voz obligatoria, lista de lecciones, recuerdo escrito): las instantáneas pasan el gate; el lienzo se actualiza cuando la app esté abierta.
- **Cobertura sin umbral:** `vitest.config.ts` no exige mínimo; el Artículo 1 (TDD) sigue REVIEW.
- **Smoke no corre en el gate de CI** (omitido ≠ pasó); cubre el gate local y el workflow de release.
- **Artículos REVIEW** (1, 4, 6, 7, 9, 10, 13): sin comando que falle; los juzga la revisión.
- **Comprobación de duración mínima del audio** no corre en el camino real (declarado en el BPMN de voz).
- **v0.6.0 en borrador:** los instaladores existen; falta el gesto humano de publicar.

## Diseño visual vigente

Rediseño **«Café sereno»** (v0.4.0, propuesta aprobada 2026‑09‑01): papel cálido `#F6F5F1`, azul EMMA `#3E639E`, punto ámbar `#C98F45` como firma de la voz de Emma, tipografías Bricolage Grotesque / Instrument Sans / IBM Plex Mono, shell con sidebar persistente y gramática bilingüe visual: la conversación en inglés al centro, el andamiaje en español en los márgenes con etiqueta mono `ANDAMIAJE · ES`. Detalle en `docs/design/rediseno-cafe-sereno.md`.
