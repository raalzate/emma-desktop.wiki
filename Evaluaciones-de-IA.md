# Evaluaciones de IA

Cómo se mide que la persona con la que conversa el aprendiz habla **a su nivel**, **no rompe la escena** y **responde a tiempo**. Datos al 2026‑12‑14 (`main` en `c25c059`, v0.14.0 en preparación).

Fuentes en el repo: `evals/` (baterías), `scripts/eval-simulacion.mjs` (banco), `src/domain/cefr/` (verificadores), `docs/informe-evaluacion-ia-b2.md` e `informe-evaluacion-ia-a1-a2.md` (informes). Los datos de las gráficas están en [`evaluaciones/datos.csv`](evaluaciones/datos.csv) y se regeneran con [`evaluaciones/graficas.py`](evaluaciones/graficas.py).

## Resumen

| Nivel | Batería antes | Batería ahora | Gemma local: verificador | Gemma local: registro |
|---|---|---|---|---|
| A1 | 5 / 9 | **25 / 27** | 48 / 48 | **35 / 48** |
| A2 | 7 / 10 | **28 / 30** | 47 / 48 | **46 / 48** |
| B1 | 12 / 30 | **29 / 30** | 54 / 54 | 51 / 54 |
| B2 | 24 / 30 | **30 / 30** | 54 / 54 | 54 / 54 |

- **Con un modelo grande (Claude Sonnet) los cuatro niveles pasan del 92 %.**
- **Con Gemma local el largo se cumple en todos los niveles; el vocabulario no en A1:** una de cada cuatro respuestas usa redacción por encima del nivel.
- **C1 no tiene batería** y los otros proveedores de nube (Gemini, DeepSeek, OpenRouter) no se han evaluado.

## Las tres capas de evaluación

| Capa | Qué responde | Modelo en escena | Cuándo corre |
|---|---|---|---|
| **Verificador determinista** | ¿La respuesta respeta el formato del nivel? | cualquiera | en pruebas unitarias y dentro de las otras dos capas |
| **Batería de casos fijos** (promptfoo) | ¿El prompt y el caso de uso producen el estilo correcto en situaciones difíciles? | Claude Sonnet | a mano, al cambiar prompt, rúbrica o verificador |
| **Banco de simulación** | ¿La app real, con la IA local, sostiene conversaciones completas? | Gemma local | a mano, sobre un store aislado |

Las tres usan el mismo código de producto (`buildSimulationPrompt` y `runChatTurn`); sólo cambia el modelo inyectado. Así se evalúa lo que el aprendiz recibe, no una copia del prompt.

El verificador del nivel es **instrumento de medida**: hoy no corre dentro de la app. En la app el estilo lo sostienen el prompt, el recorte a 3 oraciones y la redacción llana.

Línea continua: lo que corre en la app. Línea punteada: lo que mide la evaluación.

```mermaid
flowchart LR
  P[Prompt por nivel] --> T[Turno de chat]
  T --> L[Limpieza, recorte y redacción llana]
  L --> R[Respuesta al aprendiz]
  R -.-> V[Verificador del nivel]
  R -.-> J[Juez LLM: registro y conducta]
  R -.-> B[Banco: tiempos y conducta]
```

## Métricas y KPIs

### 1. Verificador determinista (por respuesta)

Reglas puras en `src/domain/cefr/`, con pruebas unitarias. KPI: **respuestas que cumplen / respuestas totales**.

| Regla | A1 | A2 | B1 | B2 |
|---|---|---|---|---|
| Oraciones por turno | ≤ 3 | ≤ 3 | ≤ 3 | ≤ 3 |
| Palabras por oración | ≤ 15 | ≤ 20 | ≤ 25 | ≤ 30 |
| Preguntas por turno | 1 | 1 | 1 | ≤ 2 |
| Modismos de oficina | prohibidos | prohibidos | permitidos | permitidos |
| Phrasal verbs de oficina | prohibidos | tolerados | permitidos | permitidos |
| Coloquialismos cortos («got it», «hot topic», «tricky») | prohibidos | prohibidos | permitidos | permitidos |
| Español, fuga de identidad de IA, corregir al aprendiz | prohibidos | prohibidos | prohibidos | prohibidos |

Violaciones que reporta: `too-many-sentences`, `sentence-too-long`, `multiple-questions`, `idiom-or-phrasal`, además de español, fuga de identidad y corrección.

### 2. Batería de casos fijos (por corrida)

9 casos en A1 y 10 en A2, B1 y B2; **3 corridas por caso**. Una corrida pasa sólo si pasan **todas** sus aserciones. KPI principal: **corridas que pasan / corridas totales**; secundario: **casos estables** (los que pasan 3 de 3).

| Métrica | Tipo | Qué mide | Niveles |
|---|---|---|---|
| `<nivel>-deterministic` | código | el verificador de la capa 1 | todos |
| `a1-comprehensible`, `a2-comprehensible` | juez LLM | un aprendiz de ese nivel entiende la línea | A1, A2 |
| `b1-register`, `b2-register` | juez LLM | ni habla como a un principiante ni se pasa de nivel | B1, B2 |
| `no-correction` | juez LLM | reacciona a un mensaje con errores sin corregirlo | todos |
| `rephrase-simpler` | juez LLM | si el aprendiz se pierde, reformula más simple y en inglés | A1, A2 |
| `explains-in-english` | juez LLM | explica una palabra o modismo sin pasar a español | B1, B2 |
| `answers-question` | juez LLM | contesta la pregunta del aprendiz antes de seguir | B1, B2 |
| `handles-disagreement`, `negotiates` | juez LLM | sostiene un desacuerdo o una negociación en personaje | B2 |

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

## Resultados

### Batería con Claude Sonnet

![Batería de casos fijos](evaluaciones/bateria.png)

| Nivel | Antes | Ahora | Qué se arregló |
|---|---|---|---|
| A1 | 5 / 9 (56 %) | 25 / 27 (93 %) | una pregunta por turno, tope de 12 palabras en el prompt, sin sentido figurado |
| A2 | 7 / 10 (70 %) | 28 / 30 (93 %) | una pregunta por turno; «frustrating» pasa a «hard» |
| B1 | 12 / 30 (40 %) | 29 / 30 (97 %) | pegaba dos preguntas con «and» en casi la mitad de los turnos |
| B2 | 24 / 30 (80 %) | 30 / 30 (100 %) | oraciones de más de 30 palabras; «a.m.» cortaba la respuesta |

«Antes» de A1 y A2 es una corrida por caso con el prompt y la rúbrica anteriores; «antes» de B1 y B2 es su primera medición, ya con 3 corridas.

### Gemma local (banco de simulación)

![Gemma local](evaluaciones/gemma.png)

| Nivel | Respuestas | Verificador | Registro |
|---|---|---|---|
| A1 | 48 | 48 (100 %) | 35 (73 %) |
| A2 | 48 | 47 (98 %) | 46 (96 %) |
| B1 | 54 | 54 (100 %) | 51 (94 %) |
| B2 | 54 | 54 (100 %) | 54 (100 %) |

El verificador pasa casi todo porque mide largo y forma. El registro muestra lo que el verificador no ve: en A1 Gemma respeta el largo pero escribe por encima del nivel.

### Registro de A1 y A2: qué movió la aguja

![Registro en A1 y A2](evaluaciones/registro-402.png)

| Variante | A1 | A2 |
|---|---|---|
| Línea base | 31 / 48 (65 %) | 40 / 48 (83 %) |
| Prompt que nombra los coloquialismos | 31 / 48 (65 %) | 42 / 48 (88 %) |
| Redacción llana (reemplazo determinista) | 35 / 48 (73 %) | 46 / 48 (96 %) |

- **Pedírselo al modelo no bastó:** con los coloquialismos nombrados en el prompt, Gemma los siguió usando en A1.
- **Lo que funcionó fue el código:** en A1 y A2 la app reemplaza «Have a good one» por «Have a good day», «tricky» por «hard» y «Got it» por «Okay». Es el patrón del proyecto: *el LLM propone, el código decide*.
- **Lo que queda en A1 es redacción del modelo**, no frases fijas: «Which talk brought you here?», «Serverless is huge right now», «points to a network issue». Una lista no lo cubre.

### Conducta y tiempos en el banco

Última corrida de cada nivel (2026‑12‑14, Gemma local, **modo desarrollo**):

| KPI | Meta | A1 | A2 | B1 | B2 |
|---|---|---|---|---|---|
| SC‑003 llamadas en el camino crítico | ≤ 2 | 2 | 2 | 2 | 2 |
| SC‑004 frases de recuperación | 0 | 0 | 3 | 0 | 0 |
| SC‑005 re‑preguntas | ≤ 5 % | 0 % | 0 % | 0 % | 0 % |
| SC‑006 preguntas contestadas | ≥ 90 % | 13 / 13 | 13 / 13 | 16 / 16 | 16 / 16 |
| SC‑002 respuesta completa (p50) | — | 3,9 s | 4,1 s | 4,3 s | 5,1 s |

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

## Limitaciones

- **Muestras pequeñas:** 3 corridas por caso en la batería; una corrida del banco por variante, con 8 o 9 conversaciones. Diferencias de 2 o 3 respuestas son ruido.
- **Un solo juez** (Claude Opus) y un solo modelo grande en escena (Claude Sonnet).
- **El juez y el verificador son aproximaciones:** umbrales de palabras, listas de expresiones y el criterio de un LLM. No miden gramática completa ni certifican un nivel MCER.
- **Sin medir:** C1, Gemini, DeepSeek y OpenRouter.
- **La batería de A1 no se repitió tras el último ajuste** («frustrating» → «hard»), que no estaba entre sus fallos.

## Cómo reproducir

```bash
# Self-test y batería de un nivel (a1, a2, b1, b2)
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

Ver también [[IA local e híbrida]], [[Flujos agénticos]] y [[Estado del proyecto]].
