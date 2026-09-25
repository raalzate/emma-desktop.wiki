# IA local e híbrida

EMMA es **local‑first**: en modo local no sale un byte del equipo. La nube es un ajuste explícito del usuario, nunca un fallback silencioso.

## Piezas

| Capacidad | Tecnología | Dónde corre |
|---|---|---|
| Generación de texto (local) | **Gemma 4** en formato `.litertlm` vía `@litert-lm/core` sobre **WebGPU** | Renderer. Modelos en `userData/models/litert`, servidos por el protocolo `litert-model://`. |
| Generación de texto (nube, opcional) | Gemini · OpenAI · Anthropic por `fetch`, sin SDKs | Proceso main. Llaves cifradas con `safeStorage` (llavero del SO). |
| Reconocimiento de voz (STT) | **Whisper** vía `@huggingface/transformers` | Renderer. Transcribe sin subir nada. |
| Síntesis de voz + karaoke | **Web Speech API** (`speechSynthesis`, eventos `boundary` para timings por palabra) | Renderer. |
| Gramática silenciosa | Llamada estructurada a Gemma (reemplaza al T5 del prototipo) | Renderer, vía el router. |
| Corrector ortográfico | Diccionario en‑US del sistema forzado en todas las plataformas | Proceso main. |

La app detecta la RAM y recomienda el Gemma que cabe: **E2B (~2 GB)** o **E4B (~3 GB)**. Se descarga una vez.

## El puerto único: `LlmGenerate`

El dominio y la aplicación ven **una sola interfaz** (`src/domain/ai/llm-port.ts`): `prompt`, `system`, `maxTokens` → texto (con streaming opcional). No hay arreglo de mensajes ni parámetros de proveedor: el historial se pliega dentro del prompt como transcripción etiquetada. Esto hace que cualquier caso de uso se pruebe con una función falsa y que cambiar de motor no toque ni una regla de negocio.

## Router: decidir el motor por tarea

`src/lib/ai/router.ts` decide **qué motor** atiende cada tarea y ejecuta con fallback.

```mermaid
flowchart TD
  T["Tarea de IA<br/>(tier light/heavy, structured?, maxLocalChars)"] --> M{"Modo del usuario"}
  M -- "remote" --> R["Remoto"]
  M -- "local" --> L1{"¿local disponible<br/>y tarea light?"}
  L1 -- "sí" --> L["Local (Gemma WebGPU)"]
  L1 -- "no" --> ERR["Error claro: sin motor"]
  M -- "hybrid" --> H{"¿heavy o structured<br/>o entrada > maxLocalChars?"}
  H -- "sí" --> R
  H -- "no" --> L2{"¿local disponible?"}
  L2 -- "sí" --> L
  L2 -- "no (fallback asimétrico)" --> R
```

Política:

1. Tarea `heavy` o que exige salida estructurada → **remoto**. El modelo local pequeño nunca recibe trabajo que no puede hacer.
2. Tarea `light` → **local** (corto, frecuente, offline, gratis), salvo que la entrada exceda `maxLocalChars`.
3. Fallback **asimétrico**: light puede degradar a remoto si local no está; heavy no puede degradar a local.

Añadir una función de IA nueva = declarar una `AiTask`. Ni el router ni los componentes cambian: ese es el patrón de escalado.

Módulos: `router.ts` (decisión), `providers.ts` (local/remoto), `litert-engine.ts` (WebGPU), `remote-settings.ts` (modo local/hybrid/remote y proveedor), `ai-readiness.ts` (¿hay motor listo?), `llm-adapter.ts` (implementa `LlmGenerate`).

## Presupuestos de tokens

`src/domain/shared/token-budgets.ts` fija el tope por tipo de llamada. Selección:

| Llamada | Tope |
|---|---|
| Ventana de contexto | 8192 |
| Turno de chat | 512 |
| Turno de onboarding | 220 |
| Extracción estricta (onboarding) | 20 |
| Observación del turno (juez) | 80 |
| Briefing de escena | 180 |
| Lección de cierre | 380 |
| Teach me (enseñanza) | 512 |
| Gramática silenciosa | 360 |
| Sugerencias de respuesta | 220 |
| Fonética | 460 |
| Traducción | 512 |

Y presupuestos de reloj: 60 s por turno de chat (con rescate de tokens parciales), 4 s para el juez del turno (pasado eso responde la heurística determinista).

## Privacidad y seguridad

- Sin cuenta, sin servidor, sin telemetría.
- Conversación, perfil y progreso en JSON dentro de la carpeta de usuario.
- Las llaves de nube **nunca llegan al renderer**: el main las guarda cifradas y hace las peticiones HTTP; el renderer solo consulta booleanos («¿hay llave para X?»).
- `.env*` es ruta protegida: el agente de desarrollo no la edita.

## Lecciones aprendidas sobre modelos pequeños

- La memoria incremental del motor local (KV‑cache) perdía turnos: la fuente de verdad es el historial de la app y cada turno viaja **completo** en el prompt, con memoria de escena antes de la transcripción y el ancla de personaje en el punto de generación.
- El modelo no siempre emite la línea estructurada que se le pide (`DATA: {json}`): el código tiene red de extracción propia y **decide por reglas**, no confía en que el LLM recuerde.
- El streaming se muestra solo si la **apertura es segura** (sin fuga de identidad, sin script no latino, sin resaludo); si es sospechosa se oculta y se valida completa.
- Los prompts de intención determinista (gramática) fijan la conducta por instrucción, porque el puerto no expone temperatura.

Ver [[Flujos agénticos]] para cómo estas garantías se convierten en proceso.
