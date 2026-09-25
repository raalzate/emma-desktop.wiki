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
| Teach me / Translate | Puentes explícitos al español: fonética, gramática con tres formas y verbos resaltados, respuestas modelo, traducción bajo demanda. | `application/english-teacher`, `application/translation` |
| Cierre y feedback | Reporte «Code Review Lingüístico», lección hablada de Emma en karaoke, tarjetas de repaso, métricas, recomendación. | `application/feedback`, `application/progression`, `application/srs` |
| Lista de lecciones | Lo que Emma recomendó al cerrar queda anotado; el estudiante lo cierra cuando quiere. | `domain/lessons` |
| Progresión CEFR | Aprobar un escenario con pocos errores por turno; tres aprobados seguidos promueven de nivel. | `domain/progression`, `domain/cefr` |
| Ruta y roadmap | Pathway por nivel, metas del aprendiz, próximo escenario por errores/plan/meta. | `domain/pathway`, `domain/goals` |
| Práctica dinámica | Ejercicios con diagnóstico correcto/casi/mal y reintento, retos con rúbrica y opinión de Emma, repaso con recuerdo activo, panel «Hoy». | `domain/exercises`, `application/challenges`, `domain/practice` |
| Repaso espaciado | Sistema Leitner de cinco cajas alimentado por los errores de sesión y los fallos de ejercicios. | `domain/srs` |
| Laboratorio de pronunciación | Pares mínimos (/ɪ/ vs /iː/), audio, micrófono, shadowing. | `domain/phonetics` |
| Voz en ambos sentidos | Emma habla con karaoke por palabra; el aprendiz dicta (Whisper local). Turnos con voz obligatoria en momentos clave, con salida de emergencia. | `domain/audio`, `domain/tts`, renderer |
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

La línea no está entre «conversación» y «resto de la UI», sino entre **ficción** y **producto**:

- **Ficción → inglés**: narrativa del briefing, misión, rasgos de la protopersona, títulos del catálogo.
- **Andamiaje de producto → español**: tooltips, botones, estados de carga, reportes, mensajes de sistema.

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
| v0.2.1 | 2026‑09‑12 | Onboarding sin bucles, escena que no pierde el hilo, karaoke por palabra. Release **Latest** publicada. |
| Arquitectura viva | 2026‑09‑15 | Vistas BPMN sincronizadas con el código por señal del gate. |
| v0.5.0 — Lecciones accionables, escena visible y voz obligatoria | 2026‑09‑25 | Karaoke en la lección, escena en modal, gramática con tres formas, lista de lecciones, voz obligatoria, corrector ortográfico en inglés. |
| v0.6.0 — Prácticas dinámicas | 2026‑09‑25 | Diagnóstico, reintento, recuerdo activo, rúbrica autoevaluada, opinión de Emma, plan del día. |

Cifras del repositorio al 2026‑09‑25: 154 issues, 34 pull requests, 1378 pruebas en 183 archivos.

## Releases

| Versión | Estado | Nota |
|---|---|---|
| v0.1.0 | retirada de hecho | dmg abría en blanco (gotcha 2026‑08‑31). |
| v0.1.1 | borrador | Corrige ruta del renderer e ícono; añade smoke de producción al release. |
| v0.2.0 | publicada | Flujo conversacional. |
| v0.2.1 | **Latest** | Correcciones de onboarding y chat. |
| v0.6.0 | borrador con 3 instaladores (2026‑09‑25) | Todo lo fusionado desde v0.2.1: prácticas dinámicas, lista de lecciones, lección en karaoke, gramática con tres formas, escena visible, voz obligatoria, corrector en inglés. Publicar es gesto del humano. |

Ver [[Release y distribución]] para la mecánica.

## Requisitos del usuario

- GPU con **WebGPU** para el modo local (sin WebGPU solo queda el modo remoto).
- ~2–4 GB libres para el modelo (Gemma 4 E2B ≈ 2 GB o E4B ≈ 3 GB), descargado desde la app una vez.
- macOS Apple Silicon (`.dmg`), Windows (`.exe` NSIS) o Linux (`.AppImage`).
