# Arquitectura

Arquitectura **por capas + hexagonal (puertos y adaptadores)**. Tres objetivos: dominio testeable sin IO, IA intercambiable (local/nube) y comportamiento estable fijado por pruebas. Referencia en el repo: `docs/ARCHITECTURE.md`. El modelo vivo (C4 y BPMN) se mantiene en Processflow Architect como proyecto «EMMA Desktop»; esta página reproduce las vistas en Mermaid.

## Regla de dependencias

Las dependencias apuntan **hacia adentro**. Una capa nunca importa de una más externa. La regla la verifica el lint del gate (regla PUREZA), no solo la revisión.

| Capa | Ruta | Puede importar de | Prohibido |
|---|---|---|---|
| domain | `src/domain/` | solo `domain` | React, Electron, `fetch`, `fs`, IO, SDKs |
| application | `src/application/` | `domain` | React, Electron, IO directo (usa puertos) |
| infrastructure | `src/infrastructure/`, `src/lib/ai/` | `domain`, `application` | acoplar UI |
| interface | `src/interface/`, `src/components/`, `src/app/` | todas | reglas de negocio |

Excepción documentada: un catálogo de dominio puede importar **datos estáticos** de `src/lib/*-data` (literales sin IO) y esos archivos solo importan `import type` de vuelta.

## Puertos y adaptadores

El dominio define interfaces; afuera viven los adaptadores; los casos de uso reciben el puerto por argumento.

| Puerto (domain) | Adaptador |
|---|---|
| `LlmGenerate` (`domain/ai/llm-port.ts`) | `lib/ai/llm-adapter.ts` sobre el router local/remoto |
| Repositorios (perfil, progresión, errores, SRS, lecciones, métricas…) | `infrastructure/persistence/*` sobre el store JSON del proceso main vía IPC |
| `OnboardingIo` (preguntar/notificar) | la pantalla de onboarding (React) |
| TTS / audio | `infrastructure/tts`, `infrastructure/audio` (Web Speech, Whisper) |

Ejemplo canónico: `application/english-teacher/teach-use-case.ts` recibe `llm: LlmGenerate` en sus argumentos; las pruebas le pasan una función falsa que devuelve texto fijo.

**Raíz de composición:** `src/interface/emma-runtime.ts` crea el `LlmGenerate` real, los repositorios, y expone una fachada de alto nivel a la UI. La UI no conoce motores ni almacenamiento.

## C4 — Nivel 1: contexto

```mermaid
flowchart LR
  A["Aprendiz<br/>profesional de TI"]
  E["EMMA Desktop<br/>tutora de inglés local-first"]
  N["Proveedores de IA en la nube<br/>Gemini · OpenAI · Anthropic<br/>(opcional, por ajuste)"]
  H["Hugging Face / CDN<br/>modelos Gemma .litertlm y Whisper"]
  G["GitHub Releases<br/>instaladores y auto-update"]
  A -- "conversa, dicta, escucha" --> E
  E -- "genera texto (solo modo híbrido/remoto)" --> N
  E -- "descarga una vez" --> H
  E -- "consulta versión nueva" --> G
```

## C4 — Nivel 2: contenedores

```mermaid
flowchart TB
  subgraph Electron["EMMA Desktop (Electron 39)"]
    direction TB
    subgraph Main["Proceso main (Node)"]
      W["Ventana, config, logger, esquemas app:// y litert-model://"]
      S["Store JSON por colección<br/>userData/emma/store, escritura atómica"]
      K["Llaves cifradas (safeStorage) + fetch a proveedores remotos"]
      M["Gestor de modelos LiteRT (listar, descargar, borrar)"]
      T["Corrector ortográfico en-US · TTS del sistema · auto-update"]
    end
    P["Preload<br/>puente IPC tipado (contextBridge)"]
    subgraph Renderer["Renderer (Next.js 15 export estático)"]
      UI["interface / components<br/>React 18 · Tailwind · shadcn"]
      APP["application<br/>casos de uso"]
      DOM["domain<br/>reglas puras y puertos"]
      INF["infrastructure + lib/ai<br/>repos por IPC · router · LiteRT WebGPU · Whisper · Web Speech"]
    end
  end
  UI --> APP --> DOM
  UI --> INF
  INF --> DOM
  INF <-- "ipcRenderer" --> P <-- "ipcMain" --> Main
```

Canales IPC expuestos por el preload: `store-get` / `store-set`, `litert-models-list` / `litert-model-download` / `litert-model-delete` / `litert-model-reveal`, `ai-key-set` / `ai-key-delete` / `ai-key-status`, `ai-remote-generate`, `tts-synthesize`, `system-info`, `copy-to-clipboard`.

## Procesos Electron

- **main** (`main.ts`, `main/`): ventana, configuración, IPC, esquemas, logger y servicios. Guarda las llaves de nube cifradas con `safeStorage` (el renderer nunca las ve: solo pide «genera» y recibe texto). Persistencia: un documento JSON por colección bajo `userData/emma/store/`, con escritura atómica. Reemplaza a SQLite: sin dependencias nativas, portable, respaldable.
- **preload** (`preload.ts`): puente IPC tipado.
- **renderer** (Next.js con `output: 'export'`, servido por `electron-serve` bajo `app://` en producción): UI, IA local sobre WebGPU, STT con Whisper, TTS con Web Speech.

## Estructura del repositorio

```
main.ts, preload.ts       shell Electron (entrada + puente)
main/                     proceso main: config, window, ipc, schemes, logger, services/
src/app/                  Next App Router (páginas)
src/components/           UI React (ui/ shadcn + features)
src/domain/               reglas puras (sin React/Electron/IO)
src/application/          casos de uso (orquestan dominio + puertos inyectados)
src/infrastructure/       adaptadores (repos del store JSON vía IPC, audio, TTS)
src/lib/ai/               router / providers / engine de IA
src/lib/*-data.ts         catálogos estáticos (escenarios, situaciones, currículo, fonética)
docs/                     arquitectura, constitución, testing, release, gotchas, diagramas
scripts/                  señales del gate y herramientas del arnés
.claude/                  hooks, agentes, skills y config del arnés
site/                     vitrina pública (gh-pages)
```

### Módulos de dominio

`ai · audio · cefr · chat · chat-settings · coaching · continuity · curriculum · english-teacher · exercises · feedback · goals · lessons · onboarding · pathway · personas · phonetics · practice · profile · progression · reference · scenarios · shared · situations · srs · translation · tts · tutor · updates · welcome`

### Casos de uso (application)

`audio · challenges · chat · coaching · continuity · english-teacher · feedback · goals · grammar · lessons · metrics · onboarding · pathway · phonetics · practice · progression · scene · srs · translation · tutor · welcome`

## Dónde va cada cosa

- ¿Regla que no necesita IO ni framework? → `domain`.
- ¿Orquesta varias reglas + un puerto? → `application`.
- ¿Habla con el store, red, disco o un SDK? → `infrastructure` (adaptador de un puerto).
- ¿Es React/Electron/IPC? → `interface` / `components` / `main`.

Si hay duda, se empuja hacia adentro (más puro) y el IO sale a un puerto.

## Presupuestos y determinismo

- Cada llamada al modelo declara su tope de tokens en `domain/shared/token-budgets.ts` (ventana de 8192; chat 512, onboarding 220, observación 80, lección 380, gramática 360…). Un modelo pequeño con presupuestos explícitos es más predecible que uno grande sin ellos.
- El «día» del SRS y la hora de las métricas se **inyectan** como enteros; el dominio nunca llama a `Date.now()`.
- Toda salida del LLM se valida en el borde (Zod o guard clauses) antes de entrar al dominio.

## Convenciones

TypeScript estricto sin `any` · alias `@/` → `src/` · archivos `kebab-case.ts` · pruebas en `__tests__/` hermano con descripciones en español · guard clauses tempranas · comentarios solo para el *por qué* · Conventional Commits. Detalle en `docs/CONVENTIONS.md`.
