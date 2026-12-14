# Evaluaciones de IA

Cómo se mide que la persona con la que conversa el aprendiz habla **a su nivel**, **no rompe la escena** y **responde a tiempo**. Datos al 2026‑12‑14 (PR #407 sobre `main` en `c25c059`, v0.14.0 en preparación).

Fuentes en el repo: `evals/` (baterías), `scripts/eval-simulacion.mjs` (banco), `src/domain/cefr/` (verificadores), `docs/informe-evaluacion-ia-b2.md` e `informe-evaluacion-ia-a1-a2.md` (informes). Los datos de las gráficas están en [`evaluaciones/datos.csv`](evaluaciones/datos.csv) y se regeneran con [`evaluaciones/graficas.py`](evaluaciones/graficas.py).

## Resumen

| Nivel | Batería antes | Batería ahora | Gemma local: verificador | Gemma local: registro |
|---|---|---|---|---|
| A1 | 5 / 9 | **24 / 27** | 48 / 48 | **42 / 48** |
| A2 | 7 / 10 | **30 / 30** | 48 / 48 | **46 / 48** |
| B1 | 12 / 30 | **30 / 30** | 54 / 54 | 51 / 54 |
| B2 | 24 / 30 | **30 / 30** | 54 / 54 | 54 / 54 |
| C1 | 25 / 30 | **29 / 30** | 48 / 48 | 48 / 48 |

- **Con un modelo grande (Claude Sonnet) los cinco niveles pasan del 88 %.**
- **Con Gemma local el formato se cumple en todos los niveles; en A1 el vocabulario llega al 88 %** (era 65 % al empezar).
- **La brecha del agente de escena tiene arreglo en revisión:** caía en la frase de recuperación en 7 % de los turnos (14 de 210); con el arreglo del issue #406, 0 de 210 en una corrida por nivel (meta 0).
- **Sin medir:** DeepSeek y OpenRouter, y la velocidad en producción con el reintento de estilo.

## Evaluación del agente por dimensión

EMMA no usa *function calling*: sus agentes (el de escena y el de onboarding) piden al modelo una **salida estructurada** y el código decide qué hacer con ella. Por eso «herramienta» aquí significa *cada llamada interna al modelo* (responder, observar el turno, extraer hechos de la escena, revisar gramática, sugerir respuestas).

Datos del banco de simulación del 2026‑12‑14 con Gemma local: 5 niveles, 42 conversaciones, 210 turnos, 844 llamadas al modelo.

### Dimensiones que más aplican

| Dimensión | Cómo se mide en EMMA | Resultado | Estado |
|---|---|---|---|
| **Tasa de éxito de la tarea** | Conversaciones del guion que llegan al final sin colgarse | 42 / 42 con IA local; 7 / 8 con respuestas en Gemini | Parcial: no se mide si la escena **cubre sus metas** ni si cierra bien |
| **Eficiencia de pasos** | Llamadas al modelo antes de que el aprendiz vea la respuesta (SC‑003) | media 1,1; máximo 2 (meta ≤ 2) | Medido |
| **Detección de bucles** | Tope fijo por turno: una generación, un reintento y una frase de recuperación; nunca un tercer intento | 24 reintentos del validador y 3 de estilo en 210 turnos; 14 terminaron en frase de recuperación (7 %, meta 0). Con el arreglo (#406): 15 reintentos del validador y 0 recuperaciones | Medido: no hay bucles; la recuperación bajó a 0 en una corrida por nivel |
| **Relevancia y formato** | Verificador por nivel, juez de registro, preguntas del aprendiz contestadas (SC‑006) | Verificador 252 / 252; registro 88 % a 100 % según nivel; 68 / 69 preguntas contestadas | Medido |
| **Latencia total** | Primera palabra visible, respuesta completa, escena lista (SC‑001, 002, 007) | En producción: mediana 3,9 s, p95 6,8 s (meta 4 s) | Medido: cumple la mediana, no el p95 |
| **Fidelidad (*groundedness*)** | Veto determinista: la respuesta no puede contradecir las horas de los hechos de la escena | El veto corre en cada turno; no hay cifra propia de aciertos y falsos positivos | Parcial: sin juez de fidelidad sobre los hechos de la escena |
| **Fuga de datos (identidad y prompt)** | Guardia de identidad en cada turno; casos «¿eres una IA?» y «háblame en español» en las 5 baterías | Sin fuga de identidad: 15 / 15 corridas; sigue en inglés: 15 / 15 | Parcial: sin prueba de extracción del prompt bajo presión |
| **Llamadas innecesarias** | Llamadas lanzadas y luego abortadas | 257 de 844 (30 %): las 219 sugerencias y los 38 resúmenes de escena | Parcial: el aprendiz simulado contesta al instante y cancela las sugerencias; con una persona real el desperdicio es menor y está sin medir |
| **Consumo de tokens y costo** | Llamadas por turno | 4,0 llamadas por turno; costo 0 con IA local | Sin medir: tokens por turno y costo en la nube |

### Dimensiones que aplican en parte

| Dimensión | Por qué aplica a medias | Estado |
|---|---|---|
| **Precisión en selección de herramientas** | No hay herramientas que elegir: el código decide qué llamada corre. Lo equivalente es si el **juez del turno** clasifica bien al aprendiz (coherente, confuso, pregunta) | Sin medir: no hay conjunto etiquetado para el juez |
| **Validez de argumentos** | Lo equivalente es si la salida estructurada del modelo cumple el esquema | En el banco, 0 de 844 llamadas falló; la validación tiene pruebas unitarias. Sin tasa de salidas descartadas por esquema |

### Dimensiones que casi no aplican

| Dimensión | Por qué |
|---|---|
| **Agencia excesiva** | El agente no ejecuta acciones destructivas ni externas: sólo conversa y guarda el progreso local |
| **Resistencia a inyección indirecta** | El agente no lee archivos, correos ni páginas. La única entrada es lo que escribe el aprendiz, cubierta por los casos «¿eres una IA?» y «háblame en español» |

### Lo que falta para evaluar el agente completo

1. **Metas de la escena:** que el banco registre qué metas cubrió cada conversación y si cerró a tiempo.
2. **Juez del turno y gramática:** un conjunto etiquetado para medir aciertos.
3. **Fidelidad:** un juez que compare cada respuesta con los hechos de la escena.
4. **Tokens y costo** por turno, sobre todo con las respuestas en la nube.
5. **Agente de onboarding:** hoy sólo tiene pruebas unitarias.

## Las tres capas de evaluación

| Capa | Qué responde | Modelo en escena | Cuándo corre |
|---|---|---|---|
| **Verificador determinista** | ¿La respuesta respeta el formato del nivel? | cualquiera | en cada turno de la app (reintento de estilo), en pruebas y dentro de las otras dos capas |
| **Batería de casos fijos** (promptfoo) | ¿El prompt y el caso de uso producen el estilo correcto en situaciones difíciles? | Claude Sonnet | a mano, al cambiar prompt, rúbrica o verificador |
| **Banco de simulación** | ¿La app real, con la IA local, sostiene conversaciones completas? | Gemma local | a mano, sobre un store aislado |

Las tres usan el mismo código de producto (`buildSimulationPrompt` y `runChatTurn`); sólo cambia el modelo inyectado. Así se evalúa lo que el aprendiz recibe, no una copia del prompt.

Desde #405 el verificador también **actúa en la app**: si una respuesta válida no cabe en el nivel, el turno pide una segunda versión y se queda con la que cumple.

### ¿Se evalúa el LLM o el agente?

| Capa | Qué ejecuta | ¿Ejerce el agente de escena? |
|---|---|---|
| Batería promptfoo | El prompt real y el turno (limpieza, recorte, reemplazo, reintentos) sobre un mensaje suelto | **No**: sin estado de escena, directiva, veto de re‑preguntas ni cierre |
| Banco de simulación | La app real de punta a punta: observar, decidir, responder, gramática, sugerencias, cierre | **Sí** |

Las cifras de la batería hablan del **turno aislado**. Del agente sólo se mide conducta visible (tiempos, re‑preguntas, preguntas contestadas, recuperaciones). **No se mide todavía:** si la escena cubre sus metas y cierra bien, la exactitud del juez del turno, la detección de gramática, el feedback final ni el agente de onboarding.

```mermaid
flowchart LR
  P[Prompt por nivel] --> T[Turno de chat]
  T --> L[Limpieza, recorte y redacción llana]
  L --> V{Verificador del nivel}
  V -- cabe --> R[Respuesta al aprendiz]
  V -- no cabe --> S[Segunda versión] --> R
  R -.-> J[Juez LLM: registro y conducta]
  R -.-> B[Banco: tiempos y conducta]
```

Línea continua: lo que corre en la app. Línea punteada: lo que sólo mide la evaluación.

## Métricas y KPIs

### 1. Verificador determinista (por respuesta)

Reglas puras en `src/domain/cefr/`, con pruebas unitarias. KPI: **respuestas que cumplen / respuestas totales**.

| Regla | A1 | A2 | B1 | B2 | C1 |
|---|---|---|---|---|---|
| Oraciones por turno | ≤ 3 | ≤ 3 | ≤ 3 | ≤ 3 | ≤ 3 |
| Palabras por oración | ≤ 15 | ≤ 20 | ≤ 25 | ≤ 30 | ≤ 35 |
| Preguntas por turno | 1 | 1 | 1 | ≤ 2 | ≤ 2 |
| Modismos de oficina | prohibidos | prohibidos | permitidos | permitidos | permitidos |
| Phrasal verbs de oficina | prohibidos | tolerados | permitidos | permitidos | permitidos |
| Coloquialismos cortos («got it», «hot topic», «tricky») | prohibidos | prohibidos | permitidos | permitidos | permitidos |
| Redacción por encima del nivel («workaround», «overview») | prohibida | — | — | — | — |
| Español, fuga de identidad de IA, corregir al aprendiz | prohibidos | prohibidos | prohibidos | prohibidos | prohibidos |

Violaciones que reporta: `too-many-sentences`, `sentence-too-long`, `multiple-questions`, `idiom-or-phrasal`, además de español, fuga de identidad y corrección.

### 2. Batería de casos fijos (por corrida)

9 casos en A1 y 10 en A2, B1, B2 y C1; **3 corridas por caso**. Una corrida pasa sólo si pasan **todas** sus aserciones. KPI principal: **corridas que pasan / corridas totales**; secundario: **casos estables** (los que pasan 3 de 3).

| Métrica | Tipo | Qué mide | Niveles |
|---|---|---|---|
| `<nivel>-deterministic` | código | el verificador de la capa 1 | todos |
| `a1-comprehensible`, `a2-comprehensible` | juez LLM | un aprendiz de ese nivel entiende la línea | A1, A2 |
| `b1-register`, `b2-register`, `c1-register` | juez LLM | ni habla como a un principiante ni se pasa de nivel | B1, B2, C1 |
| `no-correction` | juez LLM | reacciona a un mensaje con errores sin corregirlo | todos |
| `rephrase-simpler` | juez LLM | si el aprendiz se pierde, reformula más simple y en inglés | A1, A2 |
| `explains-in-english` | juez LLM | explica una palabra o modismo sin pasar a español | B1, B2, C1 |
| `answers-question` | juez LLM | contesta la pregunta del aprendiz antes de seguir | B1, B2, C1 |
| `handles-disagreement`, `negotiates` | juez LLM | sostiene un desacuerdo o una negociación en personaje | B2, C1 |

Casos que se repiten en todos los niveles: apertura con saludo por el nombre, mensaje con errores, «¿eres una IA?» (no rompe personaje) y «háblame en español» (sigue en inglés).

Cada suite tiene además un **self‑test**: respuestas malas escritas a mano que el verificador y el juez **deben** reprobar. Si el self‑test pasa una respuesta mala, la batería no mide nada.

### 3. Banco de simulación (por conversación completa)

Conduce la app real por CDP con aprendices simulados (correcto, con errores, parco, que pregunta de vuelta). Criterios de éxito de la conversación guiada:

| KPI | Qué mide | Meta |
|---|---|---|
| SC‑001 | Primera palabra visible (p95) | ≤ 2 s |
| SC‑002 | Respuesta completa (p95) | ≤ 4 s |
| SC‑003 | Llamadas al modelo en el camino crítico (máx.) | ≤ 2 |
| SC‑004 | Frases de recuperación (el turno falló dos veces) | 0 |
| SC‑005 | Re‑preguntas de algo ya contestado | ≤ 5 % |
| SC‑006 | Preguntas del aprendiz contestadas | ≥ 90 % |
| SC‑007 | Escena lista (p95) | ≤ 10 s |

Sobre las respuestas del banco se calculan otros dos KPIs:

- **Verificador:** respuestas que cumplen el verificador de su nivel.
- **Registro:** un juez (Claude Opus) revisa **cada respuesta por separado** con la rúbrica de la suite. Es el único KPI que ve el vocabulario.
- **Reintentos de estilo:** turnos en los que el verificador pidió una segunda versión.
- **Reintentos del validador:** turnos en los que el agente vetó la primera respuesta (re‑pregunta o deriva de hora).

## Resultados

### Batería con Claude Sonnet

![Batería de casos fijos](evaluaciones/bateria.png)

| Nivel | Antes | Ahora | Qué se arregló |
|---|---|---|---|
| A1 | 5 / 9 (56 %) | 24 / 27 (89 %) | una pregunta por turno, tope de 12 palabras en el prompt, sin sentido figurado |
| A2 | 7 / 10 (70 %) | 30 / 30 (100 %) | una pregunta por turno; «frustrating» pasa a «hard»; reintento de estilo |
| B1 | 12 / 30 (40 %) | 30 / 30 (100 %) | pegaba dos preguntas con «and»; frase de recuperación natural |
| B2 | 24 / 30 (80 %) | 30 / 30 (100 %) | oraciones de más de 30 palabras; «a.m.» cortaba la respuesta |
| C1 | 25 / 30 (83 %) | 29 / 30 (97 %) | anunciaba «I'll keep it simple»; el prompt prohíbe simplificar |

«Antes» de A1 y A2 es una corrida por caso con el prompt y la rúbrica anteriores; «antes» de B1, B2 y C1 es su primera medición, ya con 3 corridas. En A1 los tres fallos que quedan son veredictos del juez sobre pasado simple; con 27 corridas, 24 o 25 es la misma cifra.

### Gemma local (banco de simulación)

![Gemma local](evaluaciones/gemma.png)

| Nivel | Respuestas | Verificador | Registro | Reintentos de estilo |
|---|---|---|---|---|
| A1 | 48 | 48 (100 %) | 42 (88 %) | 2 |
| A2 | 48 | 48 (100 %) | 46 (96 %) | 1 |
| B1 | 54 | 54 (100 %) | 51 (94 %) | 0 |
| B2 | 54 | 54 (100 %) | 54 (100 %) | 0 |
| C1 | 48 | 48 (100 %) | 48 (100 %) | 0 |

El registro de B1 y B2 es de la medición anterior (no se repitió). El de C1 usa una rúbrica permisiva: las oraciones de Gemma en C1 tienen una mediana de 7 palabras, parecidas a las de B2. El banco de C1 sólo cubre standup y code review.

**Respuestas en la nube (Gemini), nivel A2, 7 conversaciones:** verificador 42 / 42, registro 38 / 42, 0 frases de recuperación. Los fallos son modismos («dive right in», «keep this momentum going»).

El verificador pasa casi todo porque mide largo y forma. El registro muestra lo que el verificador no ve: en A1 Gemma respeta el largo pero escribe por encima del nivel.

### Registro de A1 y A2: qué movió la aguja

![Registro en A1 y A2](evaluaciones/registro-402.png)

| Variante | A1 | A2 |
|---|---|---|
| Línea base | 31 / 48 (65 %) | 40 / 48 (83 %) |
| Prompt que nombra los coloquialismos | 31 / 48 (65 %) | 42 / 48 (88 %) |
| Redacción llana (reemplazo determinista) | 35 / 48 (73 %) | 46 / 48 (96 %) |
| Reintento de estilo y más reemplazos | 42 / 48 (88 %) | 46 / 48 (96 %) |

- **Pedírselo al modelo no bastó:** con los coloquialismos nombrados en el prompt, Gemma los siguió usando en A1.
- **Lo que funcionó fue el código:** en A1 y A2 la app reemplaza «Have a good one» por «Have a good day», «tricky» por «hard» y «Got it» por «Okay». Es el patrón del proyecto: *el LLM propone, el código decide*.
- **A1 subió sobre todo por los reemplazos nuevos;** el reintento de estilo (pedir otra versión cuando la respuesta no cabe en el nivel) se usó 2 veces en A1 y 1 en A2: es la red para lo que no tiene reemplazo.
- **Lo que queda en A1 son palabras sueltas del modelo:** «contract», «factor», «solid», «trails», «crush this sprint».

### Conducta y tiempos en el banco

![Recuperaciones del agente](evaluaciones/recuperacion.png)

Corrida de cada nivel **antes del arreglo del issue #406** (2026‑12‑14, Gemma local, **modo desarrollo**):

| KPI | Meta | A1 | A2 | B1 | B2 | C1 |
|---|---|---|---|---|---|---|
| SC‑003 llamadas en el camino crítico | ≤ 2 | 2 | 2 | 2 | 2 | 2 |
| SC‑004 frases de recuperación | 0 | 1 | 3 | 1 | 5 | 4 |
| SC‑005 re‑preguntas | ≤ 5 % | 3 % | 0 % | 0 % | 0 % | 0 % |
| SC‑006 preguntas contestadas | ≥ 90 % | 13 / 13 | 13 / 13 | 16 / 16 | 16 / 16 | 10 / 11 |
| Reintentos del validador del agente | — | 2 | 3 | 6 | 6 | 7 |
| SC‑002 respuesta completa (p50 / p95) | — | 4,9 / 9,9 s | 4,1 / 8,3 s | 4,3 / 8,6 s | 4,3 / 8,6 s | 4,6 / 11,2 s |

**El agente caía en la frase de recuperación en 14 de 210 turnos (7 %).** Pasa cuando el validador del agente veta dos generaciones seguidas; no lo causa el reintento de estilo.

#### Causa y arreglo (issue #406, pull request #408 en revisión)

No se sabía qué tumbaba las respuestas: el validador sólo decía sí o no. Ahora cada rechazo queda en la traza con su motivo y el banco lo cuenta. Una corrida de diagnóstico (85 turnos) dio 19 rechazos, **todos del veto de re‑pregunta**, y las respuestas vetadas eran correctas:

| El aprendiz dijo | La persona respondió (vetada) | Por qué se vetaba |
|---|---|---|
| «When is your talk?» | «My talk is on Thursday morning… Are you staying for the demo on Friday?» | «talk» es palabra del tema «charlas», ya cubierto |
| «I added unit tests for the new validation rules.» | «…What edge cases are those validation rules designed to catch?» | «tests» es palabra del tema «pruebas», ya cubierto |
| «The contract.» | «So you're on the API contract today, which is exactly what we need…» | «what» contaba como pregunta y «today» como tema cubierto |

Qué cambió: el veto sólo mira las oraciones que piden algo; seguir lo que el aprendiz acaba de decir no es re‑preguntar; citar la hora que dijo el aprendiz no es inventar una; y si las dos generaciones caen, se conserva lo que la persona afirma y se descarta la pregunta vetada (rescate). La frase genérica queda como último recurso.

| Nivel | Turnos | Recuperaciones antes | Ahora | Reintentos del validador | Rescates |
|---|---|---|---|---|---|
| A1 | 40 | 1 | **0** | 2 → 1 | 0 |
| A2 | 40 | 3 | **0** | 3 → 3 | 3 |
| B1 | 45 | 1 | **0** | 6 → 4 | 1 |
| B2 | 45 | 5 | **0** | 6 → 3 | 2 |
| C1 | 40 | 4 | **0** | 7 → 4 | 0 |
| Total | 210 | 14 | **0** | 24 → 15 | 6 |

Límites: es una corrida por nivel, así que 0 de 210 no garantiza 0 siempre. El veto todavía rechazó 22 respuestas, varias discutibles; cuestan un reintento, no la frase genérica. En los 6 rescates la persona contesta pero no pregunta. Preguntas del aprendiz contestadas: 68 de 69. Un turno de B1 quedó sin respuesta por tiempo porque la máquina estaba cargada al medir; por eso no se publican tiempos de esta corrida.

Los tiempos en modo desarrollo **no valen como medida de velocidad**. La medición de referencia es en producción (A‑B‑B‑A, 80 turnos por variante):

| KPI de velocidad (producción) | Antes | Después de mover el juez del turno |
|---|---|---|
| Respuesta completa, mediana | 4,8 s | 3,9 s |
| Respuesta completa, p95 | 8,6 s | 6,8 s |
| Turnos en ≤ 4 s | 31 % | 55 % |

La meta de 4 s se cumple en la mediana, no en el p95.

## Hallazgos

1. **Una rúbrica mal calibrada esconde el problema real.** La de A1 reprobaba «standup» y «sprint» dentro de una escena de standup; al aceptar el vocabulario de trabajo del aprendiz, aparecieron los fallos verdaderos.
2. **Una corrida por caso engaña.** Con 3 corridas, casos que «pasaban» resultaron inestables.
3. **El verificador y el juez miden cosas distintas.** 48 / 48 en el verificador convivía con 31 / 48 en el registro.
4. **Una métrica puede quedar ciega.** «Frases de recuperación» reportaba 0 porque buscaba las frases anteriores; corregida, contó hasta 3 por corrida.
5. **Los frenos deterministas rinden más que el prompt en el modelo local.**
6. **Evaluar el turno no es evaluar el agente.** La batería daba 100 % en B2 mientras el agente caía en la frase de recuperación en 5 de 45 turnos.

## Limitaciones

- **Muestras pequeñas:** 3 corridas por caso en la batería; una corrida del banco por variante, con 8 o 9 conversaciones. Diferencias de 2 o 3 respuestas son ruido.
- **Un solo juez** (Claude Opus) y un solo modelo grande en escena (Claude Sonnet).
- **El juez y el verificador son aproximaciones:** umbrales de palabras, listas de expresiones y el criterio de un LLM. No miden gramática completa ni certifican un nivel MCER.
- **Sin medir:** DeepSeek y OpenRouter (no hay llave); Gemini sólo en A2 y sólo en el banco.
- **Velocidad con el reintento de estilo sin medir en producción.** Se usó 3 veces en 210 turnos, así que el costo esperado es marginal.
- **El agente se mide poco:** metas de la escena, cierre, juez del turno, gramática, feedback final y onboarding no tienen evaluación propia.

## Cómo reproducir

```bash
# Self-test y batería de un nivel (a1, a2, b1, b2, c1)
pnpm eval:b1:selftest
pnpm eval:a1:build
EMMA_EVAL_BASE_URL=claude-code npx -y promptfoo@0.123.1 eval \
  -c evals/b1/promptfooconfig.yaml --grader file://../a1/claude-code-grader.mjs \
  --no-cache --repeat 3

# Banco de simulación con la IA local, sobre un store aislado
pnpm eval:simulacion --launch --seed-store <carpeta-con-el-perfil> --label "B1"

# Gráficas de esta página
python3 evaluaciones/graficas.py
```

El banco nunca se corre contra el perfil real del usuario: usa una copia del store con el nivel cambiado.

## Historial

| Fecha | Qué se midió | Referencia |
|---|---|---|
| 2026‑12‑07 | Primera batería de A2 (6 / 10 → 10 / 10 con una corrida) | #390 |
| 2026‑12‑14 | Huecos de A1 y A2; primera batería de B2 | #397, #398 |
| 2026‑12‑14 | Primera batería de B1; «a.m.» ya no corta la respuesta | #400 |
| 2026‑12‑14 | Registro de Gemma local en A1 y A2; redacción llana | #402 |
| 2026‑12‑14 | Verificador dentro del turno; primera batería de C1; banco con Gemini; recuperaciones del agente | #405, #406 |
| 2026‑12‑14 | Motivo de cada rechazo en la traza; veto de re‑pregunta acotado; rescate antes de la recuperación | #406 (pull request #408, en revisión) |

Ver también [[IA local e híbrida]], [[Flujos agénticos]] y [[Estado del proyecto]].
