# Pedagogía y currículo

El contenido de EMMA deriva de un libro fuente, **«English for Software Engineers»**, conservado en el repo como material del que se trazan las dinámicas (`docs/English-for-Software-Engineers-fuente.md`, ruta protegida). La matriz de trazabilidad sección → dinámica vive en `docs/BOOK_MAPPING.md`.

## El ciclo de siete pasos

El libro enseña con el ciclo Scenario → Input → Notice → Sound → Chunks → Practice → Challenge. En EMMA se encarna así:

| Paso del libro | Dinámica en EMMA |
|---|---|
| 1 Scenario | Antesala de escena narrada + briefing generado |
| 2 Input | Kickoff de simulación (la protopersona habla primero) + TTS con karaoke |
| 3 Notice | «Teach me» (gramática explicada en español) + lección post‑sesión |
| 4 Sound | TTS + tabla de pronunciación + drills fonéticos (pares mínimos) |
| 5 Chunks | Chips de sugerencia + autocompletado + chunks de la unidad |
| 6 Practice | Conversación con corrección silenciosa + ejercicios con diagnóstico |
| 7 Challenge | Retos con rúbrica y opinión de Emma; criterios contables en el cierre |

Los seis pilares metodológicos (TBLT = role‑play con misión, output forzado = simulación, enfoque contrastivo ES→EN en el corrector, etc.), las diez reglas y los cinco errores del método viven como constantes en `domain/curriculum/method-rules.ts`.

## Plan de 24 semanas

`domain/curriculum/study-plan.ts` codifica el calendario del apéndice del libro: semanas 1–3 de fonética, y de la 4 a la 24 las 26 unidades del curso (~2 por semana), cada semana con hito medible y distribución diaria de 45 minutos. El plan alimenta la recomendación del próximo escenario (`PLAN_BOOST`) y el panel «Hoy».

## Escenarios y protopersonas

39 escenarios de trabajo en tres catálogos: **básicos** (17: daily standup, saludo matinal, pedir ayuda…), **avanzados** (15: entrevista técnica, code review, postmortem, design review…) y **de currículo** (7, ligados a unidades). Cada escenario tiene misión (SCENE GOAL), checklist de la escena, presupuesto de turnos según su guion (un saludo cierra en pocos turnos; una entrevista conversa hasta 12) y **variantes de situación**. Lo encarnan **protopersonas** con nombre, personalidad y voz coherente; su tono, actitud y estilo son configurables por el aprendiz.

## Progresión CEFR

- Todos arrancan en **A1**; el nivel no se pregunta, se demuestra.
- Una sesión cuenta si tiene al menos 5 turnos. Aprueba si los **errores por turno** quedan bajo la barra del nivel, que se endurece al subir:

| Nivel | Máx. errores/turno para aprobar |
|---|---|
| A1 | 0.45 |
| A2 | 0.35 |
| B1 | 0.25 |
| B2 | 0.18 |
| C1 | 0.12 |

- **Tres aprobadas seguidas** promueven al siguiente nivel (A1 → A2 → B1 → B2 → C1).
- Las cinco métricas del libro con umbrales A1–B2 viven en `domain/progression/progress-metrics.ts` y se registran por sesión (`application/metrics`).

## Repaso espaciado (Leitner)

`domain/srs/leitner.ts`: cinco cajas con intervalos 1, 2, 4, 8 y 16 días. Acertar sube de caja; fallar vuelve a la caja 1. Las tarjetas nacen de los **errores silenciosos** de la sesión y de los **fallos de ejercicios** (id estable, sin duplicar). La tanda del día trae solo lo vencido, lo más frágil primero, con tope de 15. El «día» es un entero inyectado, por lo que el dominio es determinista y testeable.

## Recomendación de práctica

Dos políticas deterministas y explicables (cada sugerencia lleva su `reasonEs`):

- **Próximo escenario** (`domain/pathway/next-scenario-policy.ts`): ranking por error recurrente (`ERROR_BOOST = 2`), coincidencia con el plan de 24 semanas (`PLAN_BOOST = 2`), meta del aprendiz (`GOAL_BOOST = 1`) y orden del catálogo.
- **Redirección de práctica** (`domain/tutor/practice-recommender.ts`): ejercicio de la unidad, repaso vencido, par mínimo, escenario o checklist del nivel, según categorías de error débiles, unidad activa y tarjetas pendientes.

## Sistema de sonidos

Atlas de vocales (16 vs 5), diptongos y contrastes (`src/lib/phonetics-data.ts`, `domain/phonetics`). El laboratorio de pronunciación trabaja **pares mínimos** (/ɪ/ vs /iː/, /θ/ /ð/ /v/ /z/…) con audio, micrófono y una rutina de shadowing. La comparación actual es entre lo transcrito y lo esperado; la puntuación fonémica real está en la [[Propuesta de Machine Learning]].

## Prácticas dinámicas (v0.6.0)

Pedagogía activa sobre las pantallas de práctica: diagnóstico correcto / casi / mal con diff por hueco, reintento antes de la clave, pistas graduales, racha y progreso; retos con rúbrica autoevaluada, mínimo de palabras y opinión de Emma criterio a criterio; recuerdo activo en el repaso; y el panel **«Hoy»** que ordena las pestañas según lo pendiente (repaso → ejercicios de la unidad activa → siguiente reto → sonidos), porque «una pantalla con seis pestañas iguales no dice por dónde empezar; el método del libro sí».

## Lista de lecciones

Lo que Emma recomienda al cerrar una sesión se anota en una lista que el estudiante cierra cuando quiere. Regla dura: las lecciones nacen **únicamente** del feedback de cierre; no es una libreta libre.
