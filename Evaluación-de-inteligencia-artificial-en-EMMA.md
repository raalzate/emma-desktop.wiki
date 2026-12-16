
**Calidad conversacional, adaptación al nivel de inglés y comportamiento del agente.**

**Fecha de referencia:** 14 de diciembre de 2026  
**Versión evaluada:** [v0.14.0](https://github.com/raalzate/emma-desktop/releases/tag/v0.14.0), publicada el 15 de diciembre de 2026 · pull requests [#407](https://github.com/raalzate/emma-desktop/pull/407) y [#408](https://github.com/raalzate/emma-desktop/pull/408)

Cada cifra de esta página tiene su origen en la sección [11. Fuentes de los datos](#11-fuentes-de-los-datos). Los datos de las gráficas están en [`datos.csv`](https://raw.githubusercontent.com/wiki/raalzate/emma-desktop/evaluaciones/datos.csv) y [`medidas.csv`](https://raw.githubusercontent.com/wiki/raalzate/emma-desktop/evaluaciones/medidas.csv).

## 1. Objetivo de la evaluación

La evaluación de EMMA busca comprobar que el agente:

- Se comunica utilizando un lenguaje adecuado al nivel de inglés del aprendiz.
- Mantiene la coherencia y continuidad del escenario de conversación.
- Comprende y responde las preguntas del aprendiz.
- Evita repeticiones innecesarias y respuestas fuera de contexto.
- Entrega respuestas dentro de tiempos aceptables.
- Mantiene un comportamiento consistente durante toda la experiencia.

La evaluación contempla los niveles A1, A2, B1, B2 y C1 del Marco Común Europeo de Referencia para las Lenguas (MCER).

## 2. Estrategia de evaluación

EMMA utiliza tres mecanismos complementarios:

| Mecanismo | Qué evalúa | Alcance |
|---|---|---|
| Verificador determinista | Estructura, extensión y restricciones lingüísticas de la respuesta. | Cada respuesta |
| Batería Promptfoo | Calidad del prompt y comportamiento ante casos específicos. | Turnos aislados |
| Banco de simulación | Comportamiento del agente durante conversaciones completas. | Escenarios de principio a fin |

Los tres mecanismos utilizan el código real de la aplicación. La diferencia está en el modelo empleado y en el alcance de cada prueba.

**Una distinción importante:** obtener buenos resultados en una batería de respuestas individuales no garantiza que el agente mantenga una conversación coherente. Por eso se complementan las pruebas de Promptfoo con el banco de simulación.

## 3. Resultados por nivel de inglés

### 3.1 Evaluación con Claude Sonnet

Se utiliza una batería de casos fijos para comprobar el cumplimiento de las instrucciones, la adaptación lingüística y la calidad de las respuestas.

| Nivel | Resultado | Cumplimiento |
|---|---:|---:|
| A1 | 24 / 27 | **89 %** |
| A2 | 30 / 30 | **100 %** |
| B1 | 30 / 30 | **100 %** |
| B2 | 30 / 30 | **100 %** |
| C1 | 29 / 30 | **97 %** |

**Resultado general:** los cinco niveles alcanzan un cumplimiento igual o superior al 89 %.

![Batería de casos fijos, antes y ahora](evaluaciones/bateria.png)

*Fuente: batería Promptfoo de cada nivel, 3 corridas por caso, escena con Claude Sonnet y juez Claude Opus (F1). «Antes» es la primera medición de cada nivel; en A1 y A2 se hizo con 1 corrida por caso y con el prompt y la rúbrica anteriores, así que no es estrictamente comparable.*

Principales mejoras incorporadas:

- **A1:** limitar la extensión de las respuestas, utilizar una pregunta por turno y evitar expresiones figuradas.
- **A2:** simplificar vocabulario complejo y mejorar la reformulación cuando una respuesta no cumple el nivel.
- **B1:** evitar preguntas múltiples y mejorar la naturalidad de las frases de recuperación.
- **B2:** controlar la longitud de las oraciones y corregir interrupciones en las respuestas.
- **C1:** mantener la complejidad correspondiente al nivel sin simplificar innecesariamente el lenguaje.

### 3.2 Evaluación con Gemma local

El banco de simulación permite evaluar las respuestas generadas por el modelo local y comprobar dos aspectos diferentes: el cumplimiento de las reglas deterministas y la adecuación del registro lingüístico.

| Nivel | Respuestas | Verificador | Registro lingüístico |
|---|---:|---:|---:|
| A1 | 48 | **100 %** | 88 % |
| A2 | 48 | **100 %** | 96 % |
| B1 | 54 | **100 %** | 94 % |
| B2 | 54 | **100 %** | 100 % |
| C1 | 48 | **100 %** | 100 % |

El verificador comprueba principalmente la estructura y las restricciones de cada nivel. El registro lingüístico permite identificar si el vocabulario y la forma de expresión corresponden al nivel esperado.

![Gemma local: verificador y registro por nivel](evaluaciones/gemma.png)

*Fuente: banco de simulación con Gemma local, modo desarrollo, una corrida por nivel (F2). El registro lo califica un juez Claude Opus, respuesta por respuesta (F3).*

**Hallazgo:** cumplir las reglas de extensión y estructura no significa necesariamente utilizar el vocabulario adecuado. En A1, por ejemplo, Gemma cumple todas las reglas deterministas, pero todavía presenta expresiones por encima del nivel.

> Nota metodológica: los resultados de registro de B1 y B2 corresponden a la medición anterior. La evaluación C1 utiliza una rúbrica permisiva y cubre únicamente los escenarios Daily Standup y Code Review.

#### Cómo se llegó al registro de A1 y A2

El registro de los dos primeros niveles se midió después de cada ajuste. Nombrar las expresiones en el prompt no movió a Gemma en A1; lo que sí funcionó fue reemplazar en el código las frases coloquiales por su forma llana y pedir una segunda versión cuando la respuesta no cabe en el nivel.

![Registro de Gemma local en A1 y A2 según la variante](evaluaciones/registro-402.png)

*Fuente: banco de simulación con Gemma local, 48 respuestas por nivel y variante, juez Claude Opus por respuesta (F3). Una corrida por variante: diferencias de 2 o 3 respuestas están dentro del ruido.*

### 3.3 Evaluación de respuestas con Gemini

También se realizó una prueba complementaria con respuestas en la nube:

| Indicador | Resultado |
|---|---:|
| Nivel evaluado | A2 |
| Conversaciones | 7 |
| Respuestas verificadas | 42 / 42 |
| Registro lingüístico | 38 / 42 |
| Frases de recuperación | 0 |

Los principales casos de incumplimiento estuvieron relacionados con expresiones idiomáticas como *dive right in* y *keep this momentum going*.

![Nivel A2: Gemma local frente a Gemini](evaluaciones/modelos-a2.png)

*Fuente: banco de simulación en nivel A2 con respuestas en Gemini (7 conversaciones; una octava se abandonó) y con Gemma local (8 conversaciones), mismo juez (F2, F3).*

Esta evaluación permite observar que el modelo puede cumplir las restricciones estructurales y, al mismo tiempo, presentar oportunidades de mejora en el vocabulario.

## 4. Evaluación del agente mediante simulaciones

La batería Promptfoo evalúa turnos individuales. Para comprobar el comportamiento integral de EMMA se utiliza un banco de simulación que ejecuta la aplicación real de principio a fin.

La simulación contempla diferentes perfiles de aprendices:

- Aprendiz que responde correctamente.
- Aprendiz que comete errores.
- Aprendiz que proporciona respuestas breves.
- Aprendiz que realiza preguntas adicionales.

**Datos de la evaluación:** 5 niveles, 42 conversaciones, 210 turnos y 844 llamadas al modelo.

### Indicadores de comportamiento

| Dimensión | Resultado | Interpretación |
|---|---:|---|
| Finalización de conversaciones | 42 / 42 | Las conversaciones locales completaron el guion. |
| Eficiencia del camino crítico | Media de 1,1 llamadas; máximo 2 | Se mantiene dentro del límite establecido. |
| Preguntas del aprendiz contestadas | 68 / 69 | Alto nivel de respuesta contextual. |
| Cumplimiento del verificador | 252 / 252 | Todas las respuestas evaluadas cumplieron las reglas deterministas. |
| Registro lingüístico | 88–100 % | Varía según el nivel. |
| Llamadas innecesarias | 257 / 844 | Corresponden principalmente a sugerencias y resúmenes cancelados. |

![Llamadas al modelo en 210 turnos](evaluaciones/llamadas.png)

*Fuente: traza de llamadas del banco de simulación, con las llamadas deduplicadas por etiqueta y hora de inicio (F2). Las 257 canceladas son sugerencias de respuesta (219) y resúmenes de escena (38) que se interrumpen porque el aprendiz simulado contesta al instante; con una persona real ocurre menos. Ninguna llamada falló.*

### Control de repeticiones y recuperación

Se identificó que el agente podía rechazar respuestas válidas cuando interpretaba incorrectamente una palabra del contexto como una pregunta repetida.

La mejora consistió en ajustar las reglas de validación:

- Evaluar únicamente las oraciones que realmente solicitan información.
- Permitir continuar el tema que acaba de mencionar el aprendiz.
- No interpretar como información inventada una hora proporcionada por el propio aprendiz.
- Conservar la parte válida de una respuesta cuando la pregunta adicional no supera la validación.
- Utilizar la frase de recuperación únicamente como último recurso.

| Nivel | Turnos | Recuperaciones antes | Recuperaciones después |
|---|---:|---:|---:|
| A1 | 40 | 1 | **0** |
| A2 | 40 | 3 | **0** |
| B1 | 45 | 1 | **0** |
| B2 | 45 | 5 | **0** |
| C1 | 40 | 4 | **0** |
| **Total** | **210** | **14** | **0** |

![Turnos que caen en la frase de recuperación, antes y después](evaluaciones/recuperacion.png)

El mismo ajuste redujo los reintentos que pide el validador del agente, de 24 a 15 en los 210 turnos. Cada reintento es una segunda generación, es decir, tiempo de espera para el aprendiz.

![Reintentos pedidos por el validador del agente](evaluaciones/reintentos.png)

*Fuente: banco de simulación con Gemma local, mismas conversaciones antes y después (F2, F4). Tras el ajuste el validador todavía rechazó 22 respuestas, todas por el control de pregunta repetida; en 6 turnos se conservó la afirmación sin la pregunta.*

El resultado posterior corresponde a una corrida por nivel después del ajuste. Es un resultado positivo, pero requiere más ejecuciones para confirmar su estabilidad.

## 5. Rendimiento y latencia

### 5.1 IA local

Se midió el tiempo de respuesta en producción antes y después de mover el juez del turno.

| Indicador | Antes | Después |
|---|---:|---:|
| Respuesta completa (mediana) | 4,8 s | **3,9 s** |
| Respuesta completa (p95) | 8,6 s | **6,8 s** |
| Turnos completados en 4 segundos o menos | 31 % | **55 %** |

La mediana mejoró y el porcentaje de respuestas rápidas aumentó 24 puntos porcentuales.

La meta de cuatro segundos se cumple en la mediana, pero todavía no en el percentil 95.

![IA local: tiempo de la respuesta completa](evaluaciones/latencia.png)

*Fuente: banco de simulación sobre la versión de producción, diseño A‑B‑B‑A, 80 turnos por variante, 26 de noviembre de 2026 (F5).*

### 5.2 IA en la nube

Con las respuestas en la nube, algunos turnos tardaban entre 35 y 50 segundos cuando el proveedor se demoraba. La solución fue un respaldo: si la nube no responde en 1,5 segundos arranca el modelo local y gana el que conteste primero.

| Indicador | Sin respaldo | Con respaldo local |
|---|---:|---:|
| Respuesta completa (mediana) | **3,5 s** | 4,2 s |
| Respuesta completa (p95) | 12,5 s | **8,1 s** |
| Turno más lento | 50,4 s | **9,1 s** |

![IA en la nube: efecto del respaldo local](evaluaciones/nube.png)

Es una compensación, no una mejora pura: desaparecen los turnos muy lentos, pero la mediana sube unos 0,7 segundos y el percentil 95 sigue por encima de la meta.

*Fuente: banco de simulación sobre la versión de producción con Gemini, diseño A‑B‑B‑A, 100 turnos por variante, 26 de noviembre de 2026 (F6).*

## 6. Buenas prácticas aplicadas

Los resultados permiten identificar prácticas que mejoran la confiabilidad de los agentes conversacionales.

### 6.1 Combinar instrucciones con controles deterministas

No depender exclusivamente del prompt para controlar el lenguaje.

- Establecer reglas por nivel.
- Controlar el número de oraciones y palabras.
- Detectar expresiones que no corresponden al nivel.
- Aplicar reemplazos deterministas cuando sea posible.
- Solicitar una nueva respuesta cuando no se cumplan las reglas.

**Principio:** el modelo propone y el código valida.

### 6.2 Evaluar respuestas y conversaciones completas

Combinar pruebas unitarias, baterías de casos y simulaciones de principio a fin.

- Las pruebas individuales identifican errores específicos.
- Las simulaciones detectan problemas de continuidad y comportamiento.
- Los resultados deben analizarse por nivel y escenario.

### 6.3 Utilizar métricas verificables

Cada indicador debe tener una definición y una fuente de medición.

- Definir claramente qué representa cada KPI.
- Evitar métricas que dependan de buscar frases antiguas o patrones incompletos.
- Registrar las causas de rechazo.
- Separar resultados medidos de resultados pendientes.
- Repetir las pruebas para identificar comportamientos inestables.

### 6.4 Controlar los reintentos

Los reintentos deben tener límites claros.

- Evitar ciclos indefinidos de generación.
- Diferenciar los reintentos de estilo de los rechazos del agente.
- Conservar contenido válido cuando sea posible.
- Registrar las causas de cada rechazo.
- Evitar respuestas genéricas de recuperación cuando exista una alternativa válida.

### 6.5 Medir el rendimiento en condiciones reales

Las pruebas de desarrollo no deben utilizarse como referencia definitiva de velocidad.

- Medir la primera palabra visible.
- Medir la respuesta completa.
- Registrar mediana y percentil 95.
- Comparar resultados bajo condiciones equivalentes.
- Medir el consumo de tokens y el costo de los modelos en la nube.

## 7. Arquitectura de evaluación

El proceso combina controles ejecutados durante la conversación y mecanismos externos de evaluación.

```mermaid
flowchart TD
    A["Aprendiz inicia conversación"] --> B["Agente de escena"]
    B --> C["Generación de respuesta"]
    C --> D["Controles deterministas"]
    D --> E{"¿Cumple el nivel?"}
    E -->|Sí| F["Respuesta al aprendiz"]
    E -->|No| G["Reintento de estilo"]
    G --> F
    F --> H["Registro de métricas"]
    H --> I["Evaluación de conversación"]
    I --> J["Análisis de resultados"]
    J --> K["Mejoras en prompts y validadores"]
    K --> B
```

Las pruebas individuales y el banco de simulación utilizan el mismo flujo de producto, pero observan diferentes dimensiones del comportamiento.

## 8. Aspectos pendientes de evaluación

Aunque los resultados muestran avances, todavía existen dimensiones que requieren mediciones específicas.

| Dimensión | Trabajo pendiente |
|---|---|
| Objetivos de la escena | Comprobar si cada conversación alcanza sus objetivos de aprendizaje. |
| Cierre de la conversación | Medir si el agente finaliza correctamente cada escenario. |
| Juez del turno | Crear un conjunto de respuestas etiquetadas para medir su precisión. |
| Gramática | Evaluar la detección de errores y la calidad de las correcciones. |
| Fidelidad contextual | Comprobar que las respuestas respeten los hechos de la escena. |
| Feedback final | Medir la utilidad y exactitud de la retroalimentación al aprendiz. |
| Costos | Registrar tokens y costos por conversación en modelos externos. |
| Onboarding | Ampliar las pruebas del agente de incorporación. |

## 9. Conclusión

La evaluación demuestra que EMMA cuenta con mecanismos para adaptar las respuestas al nivel lingüístico, controlar su estructura y mantener un comportamiento conversacional medible.

Los resultados de Claude Sonnet y Gemma local muestran un cumplimiento elevado en los cinco niveles evaluados. Además, las simulaciones permitieron identificar y corregir problemas que no eran visibles en las pruebas de respuestas individuales.

Las principales prácticas que fortalecen la solución son la combinación de modelos generativos con controles deterministas, la evaluación de conversaciones completas, el registro de métricas verificables y la optimización continua de los flujos conversacionales.

**EMMA evoluciona hacia un agente de aprendizaje de inglés cuya calidad no depende únicamente de generar buenas respuestas, sino también de mantener experiencias completas, coherentes y adaptadas al nivel de cada aprendiz.**

## 10. Reproducibilidad

Comandos de referencia para ejecutar las evaluaciones:

```bash
# Self-test y batería de casos
pnpm eval:b1:selftest
pnpm eval:a1:build

# Batería Promptfoo
EMMA_EVAL_BASE_URL=claude-code npx -y promptfoo@0.123.1 eval \
  -c evals/b1/promptfooconfig.yaml \
  --grader file://../a1/claude-code-grader.mjs \
  --no-cache --repeat 3

# Banco de simulación con IA local
pnpm eval:simulacion --launch \
  --seed-store <carpeta-con-el-perfil> \
  --label "B1"
```

El banco de simulación utiliza una copia aislada del perfil del aprendiz y no ejecuta las pruebas sobre el almacenamiento real del usuario.

## 11. Fuentes de los datos

| Ref. | Qué es | Dónde está |
|---|---|---|
| F1 | Baterías Promptfoo por nivel: casos, aserciones, historial de mediciones | Carpetas [`evals/a1`](https://github.com/raalzate/emma-desktop/tree/main/evals/a1), [`a2`](https://github.com/raalzate/emma-desktop/tree/main/evals/a2), [`b1`](https://github.com/raalzate/emma-desktop/tree/main/evals/b1), [`b2`](https://github.com/raalzate/emma-desktop/tree/main/evals/b2) y [`c1`](https://github.com/raalzate/emma-desktop/tree/main/evals/c1); cada una con su `README.md` |
| F2 | Banco de simulación: guiones, perfiles de aprendiz y cálculo de los indicadores | [`scripts/eval-simulacion.mjs`](https://github.com/raalzate/emma-desktop/blob/main/scripts/eval-simulacion.mjs) y [`scripts/eval-simulacion-metricas.mjs`](https://github.com/raalzate/emma-desktop/blob/main/scripts/eval-simulacion-metricas.mjs) |
| F3 | Informe de evaluación con el detalle por nivel, el método del juez y las limitaciones | [`docs/informe-evaluacion-ia-b2.md`](https://github.com/raalzate/emma-desktop/blob/main/docs/informe-evaluacion-ia-b2.md) |
| F4 | Causa y arreglo de las frases de recuperación | Issue [#406](https://github.com/raalzate/emma-desktop/issues/406) y pull request [#408](https://github.com/raalzate/emma-desktop/pull/408) |
| F5 | Velocidad con IA local, antes y después de mover el juez del turno | Pull request [#387](https://github.com/raalzate/emma-desktop/pull/387) y [`STATUS.md`](https://github.com/raalzate/emma-desktop/blob/main/STATUS.md) |
| F6 | Respaldo local para las respuestas en la nube | Issue [#372](https://github.com/raalzate/emma-desktop/issues/372) y pull request [#373](https://github.com/raalzate/emma-desktop/pull/373) |
| F7 | Verificadores deterministas por nivel | [`src/domain/cefr`](https://github.com/raalzate/emma-desktop/tree/main/src/domain/cefr) |
| F8 | Estado verificado del proyecto y notas de la versión | [`STATUS.md`](https://github.com/raalzate/emma-desktop/blob/main/STATUS.md) y [`docs/releases/0.14.0.md`](https://github.com/raalzate/emma-desktop/blob/main/docs/releases/0.14.0.md) |

### De dónde sale cada cifra

| Cifra | Sección | Tamaño de la muestra | Fecha | Ref. |
|---|---|---|---|---|
| Batería por nivel (24/27 … 29/30) | 3.1 | 9 o 10 casos × 3 corridas por nivel | 14‑dic‑2026 | F1 |
| Verificador de Gemma local (252 / 252) | 3.2 | 42 conversaciones, 252 respuestas | 14‑dic‑2026 | F2, F7 |
| Registro de Gemma local (88–100 %) | 3.2 | 48 o 54 respuestas por nivel, un juez | 14‑dic‑2026 | F3 |
| Gemini en A2 (42/42 y 38/42) | 3.3 | 7 conversaciones, 42 respuestas | 14‑dic‑2026 | F3 |
| 210 turnos, 844 llamadas, 68/69 preguntas | 4 | 42 conversaciones en 5 niveles | 14‑dic‑2026 | F2, F3 |
| Recuperaciones 14 → 0 y reintentos 24 → 15 | 4 | 210 turnos antes y 210 después | 14‑dic‑2026 | F4 |
| Velocidad local (4,8 → 3,9 s; 8,6 → 6,8 s) | 5.1 | 80 turnos por variante, producción | 26‑nov‑2026 | F5 |
| Velocidad en la nube (50,4 → 9,1 s el peor turno) | 5.2 | 100 turnos por variante, producción | 26‑nov‑2026 | F6 |

### Límites de los datos

- **Una corrida por nivel en el banco.** Los resultados del banco no se han repetido; diferencias pequeñas entre filas pueden ser ruido.
- **Un solo juez para el registro.** Lo califica un modelo (Claude Opus), no personas; B1 y B2 conservan la medición anterior y C1 usa una rúbrica permisiva.
- **Modo desarrollo.** El banco por nivel corre en modo desarrollo: sirve para conducta, no para velocidad. Las cifras de velocidad vienen de mediciones aparte en producción.
- **Cobertura de escenas.** El banco tiene guiones para 5 escenas; C1 sólo se midió en 2.
- **Aprendiz simulado.** Contesta al instante y con guion; no reemplaza la prueba con personas.

Las gráficas se generan con [`graficas.py`](https://raw.githubusercontent.com/wiki/raalzate/emma-desktop/evaluaciones/graficas.py) a partir de los dos archivos de datos.
