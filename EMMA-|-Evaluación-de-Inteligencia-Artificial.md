# Evaluación de inteligencia artificial en EMMA

**Calidad conversacional, adaptación al nivel de inglés y comportamiento del agente.**

**Fecha de referencia:** 14 de diciembre de 2026  
**Versión evaluada:** v0.14.0 en preparación · PR #407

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

**Hallazgo:** cumplir las reglas de extensión y estructura no significa necesariamente utilizar el vocabulario adecuado. En A1, por ejemplo, Gemma cumple todas las reglas deterministas, pero todavía presenta expresiones por encima del nivel.

> Nota metodológica: los resultados de registro de B1 y B2 corresponden a la medición anterior. La evaluación C1 utiliza una rúbrica permisiva y cubre únicamente los escenarios Daily Standup y Code Review.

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

El resultado posterior corresponde a una corrida por nivel después del ajuste. Es un resultado positivo, pero requiere más ejecuciones para confirmar su estabilidad.

## 5. Rendimiento y latencia

Se midió el tiempo de respuesta en producción antes y después de mover el juez del turno.

| Indicador | Antes | Después |
|---|---:|---:|
| Respuesta completa (mediana) | 4,8 s | **3,9 s** |
| Respuesta completa (p95) | 8,6 s | **6,8 s** |
| Turnos completados en 4 segundos o menos | 31 % | **55 %** |

La mediana mejoró y el porcentaje de respuestas rápidas aumentó 24 puntos porcentuales.

La meta de cuatro segundos se cumple en la mediana, pero todavía no en el percentil 95.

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
