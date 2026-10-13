# Estado del proyecto

Fuente: `STATUS.md` del repo (lo imprime el hook SessionStart). Solo va lo verificado con un comando. Revisado al 2026‑10‑13.

- **Fecha del último gate completo:** 2026‑10‑12
- **Rama:** `main` · **Veredicto:** VERDE (`pnpm gate`)
- **Forja:** https://github.com/raalzate/emma-desktop — `main` protegida (PR + check `gate`, aplica a admins)
- **Último release publicado:** **v0.9.1** (2026‑10‑13, **Latest**, 3 instaladores): voz 100 % local. Kokoro corre en un Web Worker con WASM fp32 (#245): en WebGPU competía con Gemma (2–16 s al primer sonido y un cierre inesperado de la app). Síntesis por oración y main registra `render-process-gone` / `child-process-gone`. Verificado en la app real con el perfil del usuario y Gemma cargada: Kokoro en 10/10 reproducciones sin cierres, primer sonido 0,5–8,4 s (mediana ~3 s), 0,25 s con caché. Muestra de voz por protopersona en Settings (#246). Edge‑TTS retirado (#247; Microsoft responde 403 desde ~2026‑10‑10): la cadena es Kokoro ⇒ Web Speech y el runtime WASM de onnxruntime va empaquetado en `app://-/ort/` (0 requests a jsdelivr, verificado por CDP).
- **Releases anteriores publicadas:** v0.9.0 (2026‑10‑12), v0.8.1 (2026‑10‑09), v0.8.0, v0.7.0 y v0.6.0 (2026‑09‑29), v0.2.1 y v0.2.0. v0.1.0 quedó retirada de hecho (dmg roto) y v0.1.1 sigue en **borrador**. Publicar un borrador sigue siendo gesto del humano.
- **Vitrina:** https://raalzate.github.io/emma-desktop/ — capturas al día con v0.9.1 (PR #254, datos de ejemplo ficticios); describe la versión descargable y se recaptura con el próximo release.

## Señales del gate

| Señal | Resultado |
|---|---|
| Self‑test del arnés | verde |
| Link‑check de docs | verde |
| Lint de convenciones | verde (PUREZA, ANY, SECRETO, CONSOLE, ONLY, INCIDENTE) |
| Artefactos en su lugar | verde (sin `specs/` local) |
| Diagramas sincronizados | verde (4 vistas BPMN, 94 elementos) |
| Typecheck | verde (app + electron) |
| Tests | verde — 2083 pruebas en 257 archivos |
| Build de producción | verde |
| Smoke de producción | verde en local y release; OMITIDA en CI (sin binario de Electron) |

## Milestones

| Milestone | Estado | Issues cerradas | Abiertas |
|---|---|---|---|
| Sprint 1 — Fundación e inmersión | cerrado | 20 | 0 |
| Sprint 2 — Tutoría y andamiaje | cerrado | 18 | 0 |
| Sprint 3 — Práctica guiada | cerrado | 24 | 0 |
| Sprint 4 — Progreso y retención | cerrado | 22 | 0 |
| v0.2.0 — Flujo conversacional | cerrado | 34 | 0 |
| v0.2.1 — Correcciones de onboarding y chat | cerrado | 4 | 0 |
| v0.3.0 — Auto‑update | cerrado | 12 | 0 |
| v0.4.0 — Rediseño visual «Café sereno» | cerrado | 9 | 0 |
| Documentación — wiki y README | cerrado | 1 | 0 |
| Arquitectura viva — diagramas sincronizados | cerrado | 2 | 0 |
| v0.5.0 — Lecciones accionables, escena visible y voz obligatoria | cerrado | 17 | 0 |
| v0.6.0 — Prácticas dinámicas | cerrado | 6 | 0 |
| v0.7.0 — UI en inglés y ejercicios guiados | cerrado | 2 | 0 |
| v0.7.1 — Correcciones de v0.7.0 | cerrado | 2 | 0 |
| v0.8.0 — Práctica guiada y conversación coherente | abierto | 8 | 2 |
| v0.9.0 — Cierre guiado, niveles propios y movimiento | abierto | 36 | 3 |
| v0.9.1 — Voz local estable | cerrado (2026‑10‑12) | 5 | 0 |
| v0.9.2 — IA local sin CDN | abierto | 0 | 1 |

Los milestones v0.8.0 y v0.9.0 siguen abiertos con issues pendientes aunque sus versiones ya se publicaron; v0.9.2 agrupa la deuda #248.

## Deuda conocida

- **Gemma todavía carga desde un CDN (#248, milestone v0.9.2):** el motor `@litert-lm/core` se pide a jsdelivr. Es la última dependencia de red del modo local, después de que v0.9.1 empaquetara el runtime de la voz.
- **Kokoro en WASM de un hilo:** RTF 1,6–1,9 (más tiempo de cómputo que de audio); con hilos (COOP/COEP, `crossOriginIsolated`) bajaría a ~0,5. La síntesis por oración disimula la espera, pero no la elimina.
- **Lienzos de PFA pendientes (#203 y #213):** «Turno de chat», «Voz y pronunciación», «Ruta y progresión» y «Simulación y feedback» describen el flujo anterior en Processflow Architect (la app no estaba conectada). Las instantáneas de `docs/diagramas/` sí están al día y pasan la señal del gate.
- **Sin probar a mano:** los instaladores de Windows y Linux de v0.9.1, y Whisper con el WASM empaquetado (requiere micrófono; la configuración está fijada por test).
- **Cobertura sin umbral:** `vitest.config.ts` no exige mínimo; el Artículo 1 (TDD) sigue REVIEW.
- **Smoke no corre en el gate de CI** (omitido ≠ pasó); cubre el gate local y el workflow de release.
- **Artículos REVIEW** (1, 4, 6, 7, 9, 10, 13): sin comando que falle; los juzga la revisión.
- **Comprobación de duración mínima del audio** no corre en el camino real (declarado en el BPMN de voz).

## Diseño visual vigente

Rediseño **«Café sereno»** (v0.4.0, propuesta aprobada 2026‑09‑01): papel cálido `#F6F5F1`, azul EMMA `#3E639E`, punto ámbar `#C98F45` como firma de la voz de Emma, tipografías Bricolage Grotesque / Instrument Sans / IBM Plex Mono y shell con sidebar persistente. Desde v0.7.0 toda la interfaz va en inglés y el andamiaje en español vive solo en los tooltips (Artículo 9). Detalle en `docs/design/rediseno-cafe-sereno.md`.
