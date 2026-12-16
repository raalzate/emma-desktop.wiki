# EMMA | Evaluación de Inteligencia Artificial

## Calidad conversacional, cumplimiento del nivel lingüístico y rendimiento del agente

**Fecha de evaluación:** 14 de diciembre de 2026  
**Versión:** v0.14.0 en preparación  
**Referencia técnica:** PR #407 sobre `main`, commit `c25c059`

---

## 1. Resumen ejecutivo

EMMA incorpora un esquema de evaluación diseñado para verificar que la inteligencia artificial proporcione una experiencia de aprendizaje consistente, adaptada al nivel de inglés del usuario y capaz de mantener conversaciones fluidas dentro de escenarios profesionales.

La evaluación se concentra en tres objetivos:

1. **Adaptación lingüística:** garantizar que las respuestas correspondan al nivel de inglés del aprendiz, desde A1 hasta C1.
2. **Consistencia conversacional:** mantener el contexto, respetar la escena y responder adecuadamente a las intervenciones del usuario.
3. **Rendimiento:** reducir los tiempos de respuesta, controlar los reintentos y evitar interrupciones durante la conversación.

Los resultados muestran avances importantes en la calidad de las respuestas y en el control del comportamiento del agente.

### Indicadores destacados

| Indicador | Resultado |
|---|---:|
| Cumplimiento de la batería con Claude Sonnet | 89 % – 100 % |
| Cumplimiento del verificador con Gemma local | 100 % en todos los niveles |
| Registro lingüístico con Gemma local | 88 % – 100 % |
| Conversaciones guiadas completadas con IA local | 42 de 42 |
| Preguntas del aprendiz contestadas | 68 de 69 |
| Recuperaciones después del issue #406 | 0 de 210 turnos en una corrida |
| Mediana de respuesta en producción | 3,9 segundos |
| Percentil 95 de respuesta en producción | 6,8 segundos |

> Los resultados corresponden a las muestras y condiciones descritas en este documento. No representan una certificación formal del nivel MCER ni una garantía de comportamiento para todas las conversaciones.

---

## 2. Arquitectura de evaluación

EMMA evalúa la experiencia mediante tres capas complementarias. Cada una responde a una pregunta diferente.

| Capa | Objetivo | Modelo utilizado | Ejecución |
|---|---|---|---|
| Verificador determinista | ¿La respuesta cumple las reglas del nivel? | Cualquiera | En cada turno y en pruebas |
| Batería de casos fijos | ¿El modelo responde correctamente ante situaciones controladas? | Claude Sonnet | Evaluación manual |
| Banco de simulación | ¿La aplicación sostiene conversaciones completas? | Gemma local | Evaluación manual sobre un store aislado |

Las tres capas reutilizan el código real del producto (`buildSimulationPrompt` y `runChatTurn`). De esta forma, se evalúa el comportamiento que recibe el aprendiz y no una implementación aislada del prompt.

### Flujo de evaluación

```mermaid
flowchart TD
    A["Mensaje del aprendiz"] --> B["Agente de escena"]
    B --> C["Modelo de IA"]
    C --> D["Salida estructurada"]
    D --> E["Limpieza y redacción"]
    E --> F{"Verificador CEFR"}

    F -->|"Cumple el nivel"| G["Respuesta al aprendiz"]
    F -->|"No cumple"| H["Reintento de estilo"]
    H --> I["Segunda validación"]
    I --> G

    G --> J["Registro de métricas"]
    J --> K["Evaluación de calidad"]

    K --> L["Latencia"]
    K --> M["Reintentos"]
    K --> N["Preguntas contestadas"]
    K --> O["Registro lingüístico"]
```

**Interpretación:** la línea principal representa el flujo de ejecución de la aplicación. Las métricas permiten evaluar la calidad y el comportamiento del agente durante las conversaciones.

### ¿Se evalúa el modelo o el agente?

Es importante distinguir entre la calidad de una respuesta individual y el comportamiento de una conversación completa.

| Evaluación | Qué ejecuta | ¿Evalúa el agente de escena? |
|---|---|---|
| Batería promptfoo | Prompt real y turno aislado | No |
| Banco de simulación | Aplicación real de principio a fin | Sí |

La batería mide respuestas individuales. El banco de simulación permite observar el comportamiento del agente, incluyendo sus decisiones, reintentos, respuestas y cierre de conversaciones.

---

## 3. Resultados de la batería de casos fijos

La batería utiliza Claude Sonnet para evaluar respuestas ante situaciones controladas y verificar el cumplimiento de las reglas lingüísticas.

Se consideran nueve casos en A1 y diez casos en cada uno de los demás niveles, con tres ejecuciones por caso.

### Evolución del cumplimiento por nivel

| Nivel | Resultado anterior | Resultado actual | Cumplimiento actual |
|---|---:|---:|---:|
| A1 | 5 / 9 | 24 / 27 | 89 % |
| A2 | 7 / 10 | 30 / 30 | 100 % |
| B1 | 12 / 30 | 30 / 30 | 100 % |
| B2 | 24 / 30 | 30 / 30 | 100 % |
| C1 | 25 / 30 | 29 / 30 | 97 % |

### Gráfica de cumplimiento actual

```mermaid
xychart-beta
    title "Cumplimiento de la batería por nivel"
    x-axis ["A1", "A2", "B1", "B2", "C1"]
    y-axis "Cumplimiento (%)" 0 --> 100
    bar [89, 100, 100, 100, 97]
```

### Principales mejoras

| Nivel | Mejora aplicada |
|---|---|
| A1 | Una pregunta por turno, límite de palabras y eliminación del sentido figurado. |
| A2 | Simplificación de expresiones y reintento de estilo. |
| B1 | Corrección de respuestas que combinaban varias preguntas y mejora de la recuperación conversacional. |
| B2 | Control de oraciones extensas y corrección del problema con expresiones de horario. |
| C1 | Ajuste de instrucciones para evitar simplificaciones innecesarias. |

**Lectura del resultado:** los cinco niveles superan el 88 % de cumplimiento. A2, B1 y B2 alcanzan el 100 % en la medición actual.

**Nota metodológica:** los resultados anteriores de A1 y A2 corresponden a una corrida por caso con el prompt y la rúbrica anteriores. Los resultados actuales utilizan tres corridas por caso. En A1, 24 de 27 corridas aprobaron.

---

## 4. Evaluación de Gemma local

El banco de simulación permite probar la aplicación completa utilizando Gemma local, con conversaciones que representan diferentes comportamientos del aprendiz.

Se evaluaron cinco niveles, 42 conversaciones, 210 turnos y 844 llamadas internas al modelo.

### Resultados por nivel

| Nivel | Respuestas | Verificador | Registro lingüístico | Reintentos de estilo |
|---|---:|---:|---:|---:|
| A1 | 48 | 48 / 48 (100 %) | 42 / 48 (88 %) | 2 |
| A2 | 48 | 48 / 48 (100 %) | 46 / 48 (96 %) | 1 |
| B1 | 54 | 54 / 54 (100 %) | 51 / 54 (94 %) | 0 |
| B2 | 54 | 54 / 54 (100 %) | 54 / 54 (100 %) | 0 |
| C1 | 48 | 48 / 48 (100 %) | 48 / 48 (100 %) | 0 |

### Comparación visual

```mermaid
xychart-beta
    title "Gemma local: verificador y registro lingüístico"
    x-axis ["A1", "A2", "B1", "B2", "C1"]
    y-axis "Cumplimiento (%)" 0 --> 100
    bar [100, 100, 100, 100, 100]
    line [88, 96, 94, 100, 100]
```

**Series:**
- Barras: cumplimiento del verificador determinista.
- Línea: cumplimiento del registro lingüístico.

### Interpretación

El verificador determinista alcanza el 100 % en todos los niveles. Sin embargo, el registro lingüístico muestra diferencias importantes.

Esto evidencia que una respuesta puede cumplir las reglas de longitud y estructura, pero utilizar vocabulario que no corresponde al nivel del aprendiz.

Por ejemplo, en A1 Gemma cumple las reglas estructurales, pero algunas palabras y expresiones siguen siendo demasiado complejas.

**Conclusión:** ambas mediciones son necesarias. El verificador controla las reglas objetivas y el juez de registro evalúa aspectos lingüísticos que requieren una valoración contextual.

**Consideraciones:** los resultados de registro de B1 y B2 proceden de una medición anterior. C1 utiliza una rúbrica permisiva y su banco sólo cubre los escenarios de standup y code review.

### Resultados adicionales con Gemini

En el nivel A2 se evaluaron siete conversaciones con respuestas en la nube:

| Indicador | Resultado |
|---|---:|
| Verificador | 42 / 42 |
| Registro lingüístico | 38 / 42 |
| Frases de recuperación | 0 |

Los fallos identificados estuvieron relacionados con expresiones como `dive right in` y `keep this momentum going`.

---

## 5. Evolución del registro lingüístico en A1 y A2

Una de las mejoras más relevantes fue la incorporación de controles deterministas para sustituir expresiones que resultaban demasiado complejas para los niveles iniciales.

### Evolución de resultados

| Variante | A1 | A2 |
|---|---:|---:|
| Línea base | 65 % | 83 % |
| Prompt que identifica coloquialismos | 65 % | 88 % |
| Redacción llana mediante reemplazos | 73 % | 96 % |
| Reintento de estilo y más reemplazos | 88 % | 96 % |

### Gráfica de evolución

```mermaid
xychart-beta
    title "Mejora del registro lingüístico en A1 y A2"
    x-axis ["Línea base", "Prompt", "Redacción llana", "Reintento"]
    y-axis "Cumplimiento (%)" 0 --> 100
    line [65, 65, 73, 88]
    line [83, 88, 96, 96]
```

**Series:**
- Primera línea: A1.
- Segunda línea: A2.

### ¿Qué permitió mejorar los resultados?

La instrucción en el prompt no fue suficiente para evitar todas las expresiones complejas. La mejora más significativa vino de incorporar reglas de sustitución directamente en el código.

| Expresión original | Sustitución |
|---|---|
| Have a good one | Have a good day |
| Tricky | Hard |
| Got it | Okay |

El reintento de estilo funciona como un mecanismo adicional cuando una respuesta no cumple las reglas del nivel.

En la simulación se utilizó dos veces en A1 y una vez en A2.

**Conclusión:** el modelo propone la respuesta y la aplicación aplica controles para decidir si esa respuesta es adecuada para el aprendiz.

---

## 6. Comportamiento y estabilidad del agente

La calidad de una experiencia conversacional no depende únicamente de la respuesta generada. También es necesario medir si el agente mantiene el contexto, evita preguntas repetidas y permite que la conversación avance.

### Indicadores del banco antes del issue #406

| KPI | Meta | A1 | A2 | B1 | B2 | C1 |
|---|---:|---:|---:|---:|---:|---:|
| Llamadas en camino crítico | ≤ 2 | 2 | 2 | 2 | 2 | 2 |
| Frases de recuperación | 0 | 1 | 3 | 1 | 5 | 4 |
| Re-preguntas | ≤ 5 % | 3 % | 0 % | 0 % | 0 % | 0 % |
| Preguntas contestadas | ≥ 90 % | 13/13 | 13/13 | 16/16 | 16/16 | 10/11 |

En la medición inicial, el agente utilizó frases de recuperación en 14 de 210 turnos, equivalentes al 7 %.

### Evolución después del issue #406

| Nivel | Recuperaciones antes | Recuperaciones después |
|---|---:|---:|
| A1 | 1 | 0 |
| A2 | 3 | 0 |
| B1 | 1 | 0 |
| B2 | 5 | 0 |
| C1 | 4 | 0 |
| **Total** | **14** | **0** |

```mermaid
xychart-beta
    title "Recuperaciones del agente antes y después del issue #406"
    x-axis ["A1", "A2", "B1", "B2", "C1"]
    y-axis "Cantidad de recuperaciones" 0 --> 5
    bar [1, 3, 1, 5, 4]
    line [0, 0, 0, 0, 0]
```

### ¿Qué cambió?

El problema estaba relacionado con el validador del agente, que podía rechazar respuestas correctas por interpretar incorrectamente una pregunta o considerar que un tema ya había sido cubierto.

El ajuste incorporó:

- Validación más precisa de las oraciones que realmente solicitan información.
- Diferenciación entre continuar un tema y repetir una pregunta.
- Reconocimiento de las horas mencionadas por el aprendiz.
- Conservación de la respuesta informativa cuando se rechaza una pregunta.
- Una frase genérica de recuperación como último recurso.

### Resultado de la corrección

| Indicador | Antes | Después |
|---|---:|---:|
| Turnos evaluados | 210 | 210 |
| Recuperaciones | 14 | 0 |
| Reintentos del validador | 24 | 15 |
| Rescates | 0 | 6 |

**Importante:** cero recuperaciones en esta corrida no garantiza que nunca ocurran. Se trata de una medición por nivel y el validador todavía rechazó algunas respuestas que pueden considerarse discutibles.

---

## 7. Rendimiento y latencia

El tiempo de respuesta es un factor fundamental para mantener una conversación natural.

La medición de referencia se realizó en producción mediante una prueba A-B-B-A, con 80 turnos por variante.

### Comparación de latencia

| Indicador | Antes | Después |
|---|---:|---:|
| Respuesta completa, mediana | 4,8 s | 3,9 s |
| Respuesta completa, p95 | 8,6 s | 6,8 s |
| Turnos completados en 4 segundos o menos | 31 % | 55 % |

```mermaid
xychart-beta
    title "Latencia de respuesta en producción"
    x-axis ["Mediana", "P95"]
    y-axis "Segundos" 0 --> 10
    bar [4.8, 8.6]
    line [3.9, 6.8]
```

**Series:**
- Barras: medición anterior.
- Línea: medición posterior.

### Interpretación

La mediana pasó de 4,8 a 3,9 segundos, mientras que el percentil 95 disminuyó de 8,6 a 6,8 segundos.

La mejora permite que una mayor proporción de turnos se complete en cuatro segundos o menos: pasó del 31 % al 55 %.

La meta de cuatro segundos se cumple en la mediana, pero todavía no en el percentil 95.

---

## 8. Dimensiones de evaluación del agente

Además de las métricas de nivel y rendimiento, EMMA considera otras dimensiones para evaluar el comportamiento de sus agentes.

| Dimensión | Cómo se evalúa | Resultado actual | Estado |
|---|---|---|---|
| Éxito de tarea | Conversaciones que llegan al final | 42/42 con IA local; 7/8 con Gemini | Parcial |
| Eficiencia de pasos | Llamadas al modelo en el camino crítico | Media 1,1; máximo 2 | Medido |
| Detección de bucles | Límite de generaciones y reintentos | Sin bucles; 0 recuperaciones en la corrida posterior al arreglo | Medido |
| Relevancia y formato | Verificador, registro y preguntas contestadas | 252/252 en verificador; 68/69 preguntas contestadas | Medido |
| Latencia | Primera palabra, respuesta completa y escena lista | Mediana 3,9 s; p95 6,8 s en producción | Medido |
| Fidelidad | Consistencia con los hechos de la escena | Existe un veto determinista | Parcial |
| Fuga de identidad | Casos de identidad de IA y cambio de idioma | 15/15 corridas en cada caso | Parcial |
| Llamadas innecesarias | Llamadas iniciadas y posteriormente abortadas | 257 de 844 (30 %) | Parcial |
| Consumo de tokens y costo | Llamadas y tokens por turno | 4,0 llamadas por turno | Sin medir |

### Dimensiones adicionales

**Precisión en selección de herramientas**

EMMA no utiliza selección de herramientas mediante function calling. El código decide qué llamada interna ejecutar. El equivalente a evaluar es la precisión del juez del turno al clasificar si el aprendiz está siendo coherente, está confundido o está realizando una pregunta.

Esta dimensión aún no dispone de un conjunto de datos etiquetado.

**Validez de argumentos y estructura**

Se evalúa si las respuestas estructuradas cumplen el esquema esperado. En el banco no se registraron fallos en las 844 llamadas evaluadas. No obstante, todavía no existe una tasa consolidada de salidas descartadas por incumplimiento del esquema.

**Agencia excesiva**

El agente no ejecuta acciones destructivas ni acciones externas. Su alcance se concentra en la conversación y el almacenamiento local del progreso.

**Resistencia a inyección indirecta**

El agente no procesa archivos, correos ni páginas externas. La entrada principal es el texto escrito por el aprendiz.

---

## 9. Indicadores que requieren seguimiento

Para completar la evaluación del agente es necesario ampliar la cobertura de las métricas.

| Prioridad | Dimensión | Trabajo pendiente |
|---|---|---|
| Alta | Metas de la escena | Medir qué objetivos cubre cada conversación y si finaliza correctamente. |
| Alta | Juez del turno | Crear un conjunto etiquetado para medir precisión y errores de clasificación. |
| Alta | Fidelidad | Comparar las respuestas con los hechos establecidos en cada escena. |
| Media | Consumo de tokens | Medir tokens y costos por turno en proveedores cloud. |
| Media | Agente de onboarding | Incorporar evaluaciones funcionales y de comportamiento. |
| Media | Gramática y feedback | Medir precisión de detección y calidad de las correcciones. |
| Media | Rendimiento | Medir en producción la latencia con el reintento de estilo habilitado. |
| Media | Llamadas innecesarias | Medir el desperdicio con usuarios reales, no sólo con aprendices simulados. |

### Cobertura de evaluación pendiente

```mermaid
flowchart TD
    A["Evaluación actual de EMMA"] --> B["Calidad de respuesta"]
    A --> C["Comportamiento del agente"]
    A --> D["Rendimiento"]

    B --> E["Verificador CEFR"]
    B --> F["Registro lingüístico"]

    C --> G["Reintentos y recuperaciones"]
    C --> H["Preguntas contestadas"]
    C --> I["Metas y cierre de escena"]
    C --> J["Juez del turno"]

    D --> K["Latencia"]
    D --> L["Llamadas al modelo"]
    D --> M["Tokens y costos"]

    I -.-> N["Pendiente de evaluación"]
    J -.-> N
    M -.-> N
```

---

## 10. Hallazgos principales

1. **El cumplimiento estructural no garantiza el nivel lingüístico.** El verificador puede aprobar una respuesta que todavía contiene vocabulario demasiado complejo.
2. **La repetición de pruebas mejora la confiabilidad de la medición.** Una sola corrida puede ocultar comportamientos inestables.
3. **La rúbrica debe representar el contexto real.** Una evaluación mal calibrada puede reprobar expresiones que son apropiadas para el escenario profesional.
4. **Los controles deterministas complementan al modelo.** Los reemplazos de expresiones mejoraron el registro de A1 y A2.
5. **Evaluar una respuesta no equivale a evaluar una conversación.** La batería de casos fijos no mide por sí sola la continuidad ni el cierre de la escena.
6. **El control de reintentos es importante para la experiencia.** El ajuste del issue #406 redujo las recuperaciones de 14 a 0 en la corrida evaluada.
7. **La latencia mejoró, pero sigue siendo un área de optimización.** El percentil 95 todavía está por encima de la meta de cuatro segundos.

---

## 11. Limitaciones de la evaluación

Los resultados deben interpretarse considerando las siguientes condiciones:

- Muestras pequeñas: tres corridas por caso en la batería y una corrida por variante en el banco.
- Un solo juez principal (Claude Opus) para el registro lingüístico.
- Un único modelo grande evaluado en escena: Claude Sonnet.
- El verificador y el juez son aproximaciones; no certifican formalmente un nivel MCER.
- DeepSeek y OpenRouter no cuentan con mediciones en esta evaluación.
- Gemini sólo fue evaluado en A2 y en el banco de simulación.
- No se ha medido el consumo de tokens ni el costo por turno en la nube.
- La latencia de producción con el reintento de estilo habilitado aún no se ha medido.
- Las metas de escena, el cierre, la gramática, el feedback final y el onboarding necesitan evaluaciones específicas.

---

## 12. Reproducibilidad

Las evaluaciones pueden ejecutarse nuevamente desde el repositorio.

### Self-test y batería de un nivel

```bash
# Self-test y batería de un nivel (a1, a2, b1, b2, c1)
pnpm eval:b1:selftest
pnpm eval:a1:build

EMMA_EVAL_BASE_URL=claude-code npx -y promptfoo@0.123.1 eval \
  -c evals/b1/promptfooconfig.yaml \
  --grader file://../a1/claude-code-grader.mjs \
  --no-cache --repeat 3
```

### Banco de simulación con IA local

```bash
pnpm eval:simulacion \
  --launch \
  --seed-store <carpeta-con-el-perfil> \
  --label "B1"
```

El banco utiliza un store aislado con una copia del perfil y el nivel correspondiente. No se ejecuta sobre el perfil real del usuario.

---

## 13. Historial de evaluación

| Fecha | Actividad | Referencia |
|---|---|---|
| 2026-12-07 | Primera batería de A2 | #390 |
| 2026-12-14 | Evaluación de A1, A2 y primera batería de B2 | #397, #398 |
| 2026-12-14 | Primera batería de B1 y ajuste de respuesta con horarios | #400 |
| 2026-12-14 | Evaluación de registro local en A1 y A2 | #402 |
| 2026-12-14 | Verificador dentro del turno, primera batería de C1 y banco con Gemini | #405, #406 |
| 2026-12-14 | Trazabilidad de rechazos, ajuste del veto y rescate de respuestas | #406, PR #408 en revisión |

---

## 14. Conclusión

Los resultados muestran que EMMA ha avanzado en el control de la calidad conversacional, la adaptación lingüística y la estabilidad de sus agentes.

La combinación de modelos generativos con verificadores deterministas permite controlar aspectos que no siempre pueden garantizarse mediante instrucciones al modelo. Esto es especialmente relevante en los niveles iniciales, donde la claridad y la selección del vocabulario son fundamentales para la experiencia de aprendizaje.

La batería de casos fijos presenta resultados entre 89 % y 100 %, mientras que Gemma local alcanza un cumplimiento estructural del 100 % en los cinco niveles evaluados. También se observa una mejora en la latencia de producción y una reducción de las frases de recuperación en la corrida posterior al ajuste del agente.

El siguiente paso consiste en ampliar la evaluación hacia objetivos de escena, fidelidad contextual, gramática, costos y calidad del onboarding.

**EMMA avanza hacia una experiencia de aprendizaje conversacional medible, controlada y adaptable al nivel de inglés de cada aprendiz.**

---

## Referencias técnicas

- Baterías de evaluación: `evals/`
- Banco de simulación: `scripts/eval-simulacion.mjs`
- Verificadores CEFR: `src/domain/cefr/`
- Informe B2: `docs/informe-evaluacion-ia-b2.md`
- Informe A1/A2: `informe-evaluacion-ia-a1-a2.md`
- Datos originales: `evaluaciones/datos.csv`
- Gráficas originales: `evaluaciones/graficas.py`
- Referencias relacionadas: `IA local e híbrida`, `Flujos agénticos`, `Estado del proyecto`.
