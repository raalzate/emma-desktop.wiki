# Arnés y proceso de desarrollo

EMMA se desarrolla con un **agente de código (Claude Code) dentro de un arnés**: un conjunto de frenos ejecutables que hacen cumplir las reglas del proyecto tanto al humano como al agente. La guía general está en `docs/buenas-practicas.md` («Ingeniería de Arnés»); lo específico del repo vive en `.claude/harness.config.json`, `scripts/` y `.claude/hooks/`.

## La constitución

`docs/CONSTITUTION.md` (v1.5.0) fija 13 artículos no negociables. Cada uno declara su **fuerza**: **BLOCKING** (hay un comando que falla si se viola) o **REVIEW** (lo juzga una persona o un subagente). Regla de honestidad: un artículo BLOCKING **nombra el comando**; si no puede, es REVIEW. Desde v1.3.0 el link‑check del gate verifica esa honestidad.

| # | Artículo | Fuerza | Mecanismo |
|---|---|---|---|
| 1 | TDD primero (Red → Green → Refactor) | REVIEW | `pnpm test` + revisión del orden en el diff |
| 2 | Pureza del dominio (sin React/Electron/IO) | BLOCKING | regla PUREZA de `repo-lint` |
| 3 | Regla de dependencias hacia adentro | BLOCKING | PUREZA en domain/application/infrastructure + `architecture-guardian` |
| 4 | Validación en los bordes (Zod / guard clauses) | REVIEW | `code-reviewer` |
| 5 | Tipado estricto, sin `any` | BLOCKING | `pnpm typecheck` + regla ANY |
| 6 | Comportamiento estable (las pruebas son el contrato) | REVIEW | `pnpm test` |
| 7 | Spec antes de código (flujo SDD en issues) | REVIEW | hook `sdd-router` + `artifacts-check` |
| 8 | Nada se entrega sin gate verde | BLOCKING | `pnpm gate`, hook Stop, CI |
| 9 | Inmersión 100 % con andamiaje en español | REVIEW (parcial) | regla ESCENA del lint + test `andamiaje-espanol` |
| 10 | Integridad de aserciones | REVIEW | revisión del diff |
| 11 | Rutas protegidas | BLOCKING | hook `protected-paths` + pre‑commit |
| 12 | Cada incidente deja infraestructura | BLOCKING | regla INCIDENTE (todo gotcha declara Síntoma/Causa/Regla/Mecanismo) |
| 13 | Conducta ante el error (2 intentos, luego escalar) | REVIEW | — |

## El gate: única definición de entregable

`pnpm gate` corre en orden las señales declaradas en el config. Una señal omitida no es verde; `pnpm gate:fast` (sin build ni smoke) es señal de desarrollo, no entregable.

| Señal | Comando | Por qué existe |
|---|---|---|
| Self‑test del arnés | `node scripts/harness-selftest.mjs` | un hook roto falla en silencio; cada regla se prueba con una muestra que el freno debe bloquear |
| Link‑check de docs | `node scripts/docs-linkcheck.mjs` | mover un doc rompe punteros de la memoria del agente |
| Lint de convenciones | `node scripts/repo-lint.mjs` | PUREZA, ANY, SECRETO, CONSOLE, ONLY, INCIDENTE, ESCENA, RELEASE |
| Artefactos en su lugar | `node scripts/artifacts-check.mjs` | los artefactos SDD viven en issues; un `specs/` local parte el registro |
| Diagramas sincronizados | `node scripts/diagrams-check.mjs` | el lienzo vive fuera del repo; renombrar una función no lo toca |
| Typecheck | `pnpm typecheck` | vitest no type‑checkea; main/preload usan otro tsconfig |
| Tests | `pnpm test` | 2083 pruebas en 257 archivos fijan el comportamiento |
| Build de producción | `pnpm build` | tree‑shaking y resolución de módulos solo fallan aquí |
| Smoke de producción | `node scripts/package-smoke.mjs` | v0.1.0 compiló verde y abría en blanco: solo ejecutar el camino empaquetado lo ve |

El gate se probó **rojo a propósito** (2026‑08‑26) con un `: any` temporal en el dominio: «un gate que nunca falló es una esperanza, no un gate». El mismo gate corre en CI en cada push/PR y es el check que exige la protección de `main`. Pre‑commit real vía `core.hooksPath=.githooks`; saltarse los hooks de verificación está prohibido por el guard de bash: si el gate estorba, se arregla el gate.

## Hooks del ciclo del agente

| Hook | Evento | Qué frena |
|---|---|---|
| `session-start` | SessionStart | imprime rama, commit, STATUS y alertas del arnés: no releer el repo entero |
| `graph-first` | UserPromptSubmit | «consultá el índice (graphify) antes de abrir archivos» |
| `sdd-router` | UserPromptSubmit | pone el criterio de ruteo SDD delante del agente antes de editar |
| `ask-first` / `action-guard` | UserPromptSubmit / PreToolUse | «una pregunta se contesta; una acción se pide»: no editar sobre una pregunta |
| `protected-paths` | PreToolUse Write/Edit | `.env*`, lockfile, `.git/`, derivados, `graphify-out/`, material fuente |
| `reuse-guard` | PreToolUse Write/Edit | boilerplate que ya tiene abstracción en el repo |
| `bash-guard` | PreToolUse Bash | saltar hooks, push forzado, reset destructivo, `git add` indiscriminado, `sed -i` amplio |
| `post-edit-check` | PostToolUse Write/Edit | corre el lint **sobre el archivo tocado** y devuelve el error real |
| `gate-stop` | Stop | no se cierra la tarea con código editado y el gate sin correr (marcador `.git/gate-dirty`) |

## Subagentes (`.claude/agents/`)

`tdd-engineer` (dominio/aplicación en Red→Green→Refactor) · `architecture-guardian` (fronteras de capas) · `test-author` (backfill de cobertura) · `code-reviewer` (SOLID, guard clauses, Zod) · `spec-author` (Given/When/Then antes de codificar) · `reviewer` (diff contra artículos BLOCKING) · `gate-runner` (corre el gate y reporta) · `explorer` (búsqueda de solo lectura).

## Skills del repo

`/release` (release estable de punta a punta) · `/gate` · `/harness-audit` (¿qué comando falla si alguien viola cada regla?) · `/lesson` (ciclo RHO) · `/nuevo-freno` (prosa → freno ejecutable) · `disenar-diagrama` y `documento-a-processflow` (PFA) · `graphify`.

## Flujo SDD en issues de GitHub

Trabajo de tamaño feature sigue **specify → checklist → plan → testify → tasks → implement → analyze**. Los artefactos viven en **issues** (labels `sdd:feature` / `sdd:task`), no en el repo: `pnpm sdd:new` sube el borrador, `sdd:tasks`, `sdd:status` y `sdd:mirror` lo mantienen. El directorio `specs/` se eliminó el 2026‑09‑01 tras espejar 14 specs y 70 tareas. Saltarse el flujo se **declara** en una línea (así consta en el PR #184), no se omite en silencio. Todo issue/PR nace bajo un milestone y con Priority/Size/Estimate en el tablero.

## Ciclo RHO: cada incidente deja infraestructura

Un problema que costó tiempo termina en el mecanismo más fuerte disponible (**test > hook/lint > comando > markdown**) y esa mejora pasa el gate antes de quedar. El registro es `docs/gotchas.md`; cada entrada declara Síntoma / Causa / Regla / Mecanismo (regla INCIDENTE). Gotchas registrados:

- Instrucción del arnés apuntaba a un script inexistente y nada lo veía → link‑check de scripts citados.
- v0.1.0 compiló verde y abría en blanco → smoke de producción en gate y release.
- El smoke del release murió en Linux (cache de pnpm sin binario de Electron) → auto‑reparación.
- El juez LLM del turno nunca corría (muerto de hambre detrás de la gramática) → callers en los diagramas.
- `next dev` moría al recompilar Tailwind (config ESM con `require()`).
- La vitrina se publicó sin un archivo y el workflow terminó en verde.
- El gate completo no se podía correr en un git worktree.
- Los diagramas afirmaban secuencias que el código no ejecuta → señal `diagrams-check`.
- El corrector ortográfico sugería en español aunque el diccionario fuera en‑US.

**Madurez del arnés**: L3 camino a L4 (escala L0–L4 de la guía): gate único con pre‑commit, hooks vivos con self‑test, rutas protegidas, subagentes, CI con el mismo gate y `main` protegida. L4 pide que el ciclo RHO sea rutina, no estreno.

## Herramientas de orientación

- **graphify** (`graphify-out/`): grafo de conocimiento del código con god nodes y comunidades. `graphify query`, `path`, `explain`; se actualiza en el hook post‑commit.
- **Serena**: índice de símbolos antes de abrir archivos.
- **Processflow Architect** (MCP `pfa`): arquitectura viva; ver [[Diagramas BPMN]].

## TDD

Runner Vitest. Domain: entrada → salida sin mocks. Application: **puertos falsos** inyectados por argumento, nunca mocks de imports. Caminos felices y de error. Determinismo: tiempo y azar se inyectan. Convenciones: `__tests__/nombre.test.ts`, `it("<comportamiento en español>")`. Detalle en `docs/TESTING.md`.
