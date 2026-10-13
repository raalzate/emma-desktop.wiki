# Alcance y producto

## El problema

Un profesional de TI habla inglés todos los días en el trabajo: dailies, code reviews, entrevistas, incidentes. Practicar implica equivocarse en voz alta, y las apps de idiomas ofrecen lecciones y videos, no conversaciones de trabajo sostenidas. Además, la práctica suele pasar por servidores ajenos: el inglés malo de uno termina en la nube de otro.

## Objetivo

Una tutora conversacional que:

1. Ponga al aprendiz en **escenas de trabajo reales** con un personaje con intención propia.
2. Converse **solo en inglés** y nunca rompa la inmersión; la app acompaña en español.
3. **No interrumpa**: los errores se anotan en silencio y vuelven al final como lección.
4. Corra **en el equipo del usuario** por defecto. Sin cuenta, sin telemetría, sin suscripción.
5. Mida el progreso como un camino (CEFR A1 → C1), no como un puntaje.

## Alcance funcional

| Funcionalidad | Qué hace | Módulos |
|---|---|---|
| Onboarding conversacional | Emma conoce al aprendiz charlando: nombre, rol, años, stack, qué le cuesta. Sin formulario. | `domain/onboarding`, `application/onboarding` |
| Escenas de simulación | 39 escenarios de trabajo (de «Daily Standup» a «Documentation Writing Workshop») con protopersonas, misión y variantes de situación. | `domain/scenarios`, `domain/situations`, `domain/personas`, `domain/chat` |
| Antesala narrada | La escena se narra compás a compás antes de hablar: dónde estás, con quién, qué lograr. Se puede volver a ver durante el chat. | `application/scene` |
| Conversación por turnos | Respuesta en streaming, sugerencias graduadas mientras se escribe, autocompletado fantasma, tres intentos antes de retomar la pregunta. | `application/chat`, `domain/coaching` |
| Corrección silenciosa | Cada turno pasa por un corrector gramatical que clasifica el error sin mostrarlo. | `application/grammar`, `domain/chat/silent-error` |
| Juez del turno | Un LLM etiqueta el turno (pedido de ayuda, respuesta válida, etc.) y el código decide la directiva. | `application/chat/observe-turn` |
| Juez de escena | Antes de entregar cada línea del personaje se contrasta con los hechos de la escena (quién es, qué pasó, a qué hora) y con su rol; si los contradice, se regenera. Si el juez no responde a tiempo, la línea pasa (desde v0.9.0). | `domain/chat/scene-fidelity`, `application/chat/judge-scene-fidelity` |
| Teach me / Translate | Puentes explícitos al español: fonética, gramática con tres formas y verbos resaltados, respuestas modelo, traducción bajo demanda. | `application/english-teacher`, `application/translation` |
| Cierre y feedback | Reporte «Code Review Lingüístico», lección hablada de Emma en karaoke, tarjetas de repaso, métricas, recomendación. | `application/feedback`, `application/progression`, `application/srs` |
| Lista de lecciones | Lo que Emma recomendó al cerrar queda anotado; el estudiante lo cierra cuando quiere. | `domain/lessons` |
| Progresión CEFR | Aprobar un escenario con pocos errores por turno; tres aprobados seguidos promueven de nivel. Desde v0.9.0 la app habla de «Level 1–5»: subir de nivel actualiza el perfil y archiva las conversaciones del nivel superado (solo lectura). Al cerrar, Emma asigna las lecciones necesarias o pregunta si practicar otra vez o continuar. | `domain/progression`, `domain/cefr` |
| Gamificación | XP por cada práctica, nivel de jugador con título propio, racha diaria con meta de 50 XP y 15 logros de bronce, plata y oro (desde v0.8.1). | `domain/gamification`, `application/gamification` |
| Ruta y roadmap | Pathway por nivel, metas del aprendiz, próximo escenario por errores/plan/meta. | `domain/pathway`, `domain/goals` |
| Práctica dinámica | Ejercicios con diagnóstico correcto/casi/mal y reintento, retos con rúbrica y opinión de Emma, repaso con recuerdo activo, panel «Hoy». | `domain/exercises`, `application/challenges`, `domain/practice` |
| Repaso espaciado | Sistema Leitner de cinco cajas alimentado por los errores de sesión y los fallos de ejercicios. | `domain/srs` |
| Laboratorio de pronunciación | Pares mínimos (/ɪ/ vs /iː/), audio, micrófono, shadowing. | `domain/phonetics` |
| Voz en ambos sentidos | Emma habla con una **voz neuronal local** (Kokoro en un Web Worker con WASM, sin nube) y karaoke; cada personaje conserva una voz distinta y la voz del sistema (Web Speech) solo cubre mientras baja el modelo o si falla. El aprendiz dicta (Whisper local). Turnos con voz obligatoria en momentos clave, con salida de emergencia. En Settings → Protopersonas, cada ficha tiene «Play voice sample» y muestra qué voz usa (desde v0.9.1). | `domain/audio`, `domain/tts`, `infrastructure/tts`, renderer |
| Continuidad | Resúmenes de sesión y bienvenida personalizada al volver. | `domain/continuity`, `domain/welcome` |
| IA configurable | Modo local, híbrido o remoto; descarga del Gemma que cabe en la RAM; llaves cifradas. | `lib/ai`, `main/services` |
| Auto‑update | Aviso de versión nueva e instalación al salir donde la plataforma lo permite. | `main/services/auto-update` |

## Fuera de alcance (declarado)

- Entrenar o afinar el LLM.
- Aprendizaje federado o cualquier servidor propio.
- Multiusuario: es una app de escritorio mono‑usuario.
- Corrección en vivo durante la conversación (contradice el principio de no interrumpir).
- Que Emma cambie de idioma dentro de la práctica (Artículo 9 de la constitución).

## Principio de inmersión (Artículo 9)

Desde v0.7.0 la inmersión es **completa**:

- **Inglés**: la conversación de práctica (Emma nunca cambia de idioma) y toda la interfaz: botones, títulos, placeholders, estados de carga, plan del día, lecciones, informe de sesión, mensajes de sistema y menús nativos.
- **Español, solo en los tooltips**: todo botón lleva uno, a un paso del cursor. Los puentes explícitos al español dentro de la práctica siguen siendo «Teach me» y «Translate».

Los frenos son pruebas del gate (`ui-en-ingles.test.ts`, `tooltips-en-espanol.test.ts`).

**Emma** es la tutora (onboarding, Teach me, feedback final; siempre femenina, voz fija). Los escenarios los encarnan **protopersonas** con nombre, personalidad y voz coherente, cuya entrega sí es configurable. Ninguna superficie mezcla ambos papeles.

## Hoja de ruta ejecutada

| Etapa | Fechas | Contenido |
|---|---|---|
| Sprint 1 — Fundación e inmersión | 2026‑06‑23 → 07‑06 | Onboarding y perfil, motor de IA local/híbrido, chat inmersivo 100 % en inglés. |
| Sprint 2 — Tutoría y andamiaje | 2026‑07‑07 → 07‑20 | Tutor pedagógico, coaching, feedback de correcciones, traducción. |
| Sprint 3 — Práctica guiada | 2026‑07‑21 → 08‑03 | Escenarios de role‑play, ejercicios de gramática y fonética, retos, audio y TTS. |
| Sprint 4 — Progreso y retención | 2026‑08‑04 → 08‑17 | Progresión CEFR y pathway, SRS, métricas, continuidad. |
| v0.1.0 / v0.1.1 | 2026‑08‑31 | Primera beta pública (arnés, forja, releases). Parche de ventana en blanco. |
| v0.2.0 — Flujo conversacional | 2026‑09‑01 | Lección persistida, escena narrada, bucle agéntico sin contradicciones, invariantes deterministas. |
| v0.3.0 — Auto‑update | 2026‑09‑01 | electron‑updater. |
| v0.4.0 — Rediseño «Café sereno» | 2026‑09‑09 | Tokens, tipografías, shell con sidebar, chat y home. |
| v0.2.1 | 2026‑09‑12 | Onboarding sin bucles, escena que no pierde el hilo, karaoke por palabra. |
| Arquitectura viva | 2026‑09‑15 | Vistas BPMN sincronizadas con el código por señal del gate. |
| v0.5.0 — Lecciones accionables, escena visible y voz obligatoria | 2026‑09‑25 | Karaoke en la lección, escena en modal, gramática con tres formas, lista de lecciones, voz obligatoria, corrector ortográfico en inglés. |
| v0.6.0 — Prácticas dinámicas | 2026‑09‑25 (publicada 09‑29) | Diagnóstico, reintento, recuerdo activo, rúbrica autoevaluada, opinión de Emma, plan del día. |
| v0.7.0 — UI en inglés y ejercicios guiados | 2026‑09‑29 | Interfaz 100 % en inglés con tooltips en español, ejercicios por opciones con «Explain with Emma», repaso con diferencia palabra a palabra, plan de 24 semanas, chat estilo mensajería, Emma habla sola en el onboarding, feedback que distingue corregir de reformular. |
| v0.8.0 — Práctica guiada y conversación coherente | 2026‑09‑29 | Emma detecta cuando no te entiende o te vas de tema y vuelve a la escena; las prácticas que deja cada escena desbloquean la ruta; Práctica reorganizada en páginas; karaoke en todas partes; pares mínimos en oraciones. |
| v0.8.1 | 2026‑10‑09 | Gamificación (#216): XP por práctica, nivel de jugador, racha diaria con meta de 50 XP, 15 logros y panel «Your journey». |
| v0.9.0 — Cierre guiado, niveles propios y movimiento | 2026‑10‑12 | Voz neuronal local (Kokoro), juez de escena, frases clave en la franja SCENE, «Teach me» en columna lateral, cierre guiado, «Level 1–5» con archivo del nivel superado, más movimiento, menús nativos en inglés. Se retira la autoevaluación. |
| v0.9.1 — Voz local estable | 2026‑10‑13 | Kokoro en un Web Worker con WASM (sin competir con Gemma ni cerrar la app), síntesis por oración, muestra de voz por protopersona, Edge‑TTS retirado y runtime de voz empaquetado. |
| v0.9.2 — IA local sin CDN | 2026‑10‑13 | El motor de Gemma va dentro de la app: tras la primera descarga de modelos, todo funciona sin conexión. Resaltado de escena con nombres con punto. |

Cifras del repositorio al 2026‑10‑13: 194 issues, 57 pull requests, 2090 pruebas en 259 archivos.

## Releases

| Versión | Estado | Nota |
|---|---|---|
| v0.1.0 | retirada de hecho | dmg abría en blanco (gotcha 2026‑08‑31). |
| v0.1.1 | borrador | Corrige ruta del renderer e ícono; añade smoke de producción al release. |
| v0.2.0 | publicada | Flujo conversacional. |
| v0.2.1 | publicada | Correcciones de onboarding y chat. |
| v0.6.0 | publicada (2026‑09‑29) | Todo lo fusionado desde v0.2.1: prácticas dinámicas, lista de lecciones, lección en karaoke, gramática con tres formas, escena visible, voz obligatoria, corrector en inglés. |
| v0.7.0 | publicada (2026‑09‑29) | UI en inglés, ejercicios guiados, plan de estudio, chat estilo mensajería. |
| v0.8.0 | publicada (2026‑09‑29) | Práctica guiada y conversación coherente. |
| v0.8.1 | publicada (2026‑10‑09) | Gamificación. |
| v0.9.0 | publicada (2026‑10‑12) | Cierre guiado, niveles propios, juez de escena, voz local Kokoro. |
| v0.9.1 | publicada (2026‑10‑13) | Voz 100 % local y estable; sin servicios de voz en la nube. |
| v0.9.2 | **Latest** (2026‑10‑13) | IA 100 % local: el motor de Gemma empaquetado, sin CDN. |

Ver [[Release y distribución]] para la mecánica.

## Requisitos del usuario

- GPU con **WebGPU** para el modo local (sin WebGPU solo queda el modo remoto).
- ~2–4 GB libres para el modelo (Gemma 4 E2B ≈ 2 GB o E4B ≈ 3 GB), descargado desde la app una vez.
- Conexión a internet la primera vez que Emma habla, para descargar el modelo de voz (unos 326 MB); después la voz funciona sin conexión.
- macOS Apple Silicon (`.dmg`), Windows (`.exe` NSIS) o Linux (`.AppImage`).
