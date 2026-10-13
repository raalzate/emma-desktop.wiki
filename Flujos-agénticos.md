# Flujos agénticos

EMMA no es «un chat con un prompt». Cada interacción es un pequeño **agente acotado**: el modelo hace una tarea corta y etiquetada, y una máquina determinista decide qué pasa después. El principio que atraviesa todo el producto se resume en una frase que aparece en el código:

> **El LLM juzga; el código decide.**

## Por qué este reparto

Con modelos pequeños en el equipo del usuario, dos cosas fallan seguido: la memoria (el KV‑cache pierde turnos) y la obediencia a formatos (el modelo olvida emitir el JSON pedido). Y con reglas escritas a mano falla lo contrario: la comprensión (una regex que cubre «No, I am fine for now.» falla con «No, I am fine today.»). El reparto de EMMA usa a cada uno para lo que sirve:

| Tarea | Quién | Cómo se protege |
|---|---|---|
| Entender lenguaje natural (qué dijo, con qué intención, cuánta sustancia) | LLM | salida corta, etiquetada, validada con guarda; si no pasa, heurística de respaldo |
| Llevar el estado (checklist de la escena, presupuesto de turnos, campos capturados, cajas SRS) | código puro | máquina de estados determinista, probada |
| Redactar diálogo, lecciones y explicaciones | LLM | saneado, verificado (identidad, idioma, repetición, brevedad), con reintentos acotados |
| Decidir cuándo terminar, promover, recomendar | código puro | políticas explícitas con umbrales declarados |

Todo flujo tiene **degradación diseñada**: timeout con rescate de tokens parciales, pregunta determinista si el modelo se cuelga, disculpa en personaje en vez de error técnico. La UI nunca queda «pensando».

## 1. Onboarding ReAct

En vez de un cuestionario, Emma conversa. Cada turno hace **una sola llamada** al modelo que (a) reacciona a lo que dijo el aprendiz, (b) pregunta con naturalidad **un único** dato faltante y (c) emite al final una línea oculta `DATA: {json}` con lo que pudo inferir **solo del último intercambio**. El código nunca envía toda la conversación y decide por reglas puras cuándo el perfil está completo.

Campos requeridos: `name`, `role`, `techStack`, `skills` (`yearsInRole` es opcional). El nivel de inglés **no se pregunta**: todos arrancan en A1 y suben por escenarios.

```mermaid
flowchart LR
  subgraph Aprendiz
    ini(("Abre la app<br/>por primera vez"))
    responde["Contesta a Emma"]
    fin(("Perfil listo"))
    pausa(("Perfil en pausa"))
  end
  subgraph Tutora["Tutora EMMA"]
    saludo["Saluda al instante<br/>(sin esperar al modelo)"]
    warm["Precalienta el modelo<br/>en segundo plano"]
    elige["Elige el dato faltante<br/>(máx. 2 intentos por campo)"]
    prompt["Arma el turno:<br/>reaccionar + 1 pregunta + DATA"]
    gwLlm{"¿Respondió<br/>en 60 s?"}
    fallback["Pregunta determinista<br/>del campo"]
    parse["Separa mensaje visible<br/>y línea DATA"]
    merge["Fusiona y guarda"]
    gwFalta{"¿Sigue faltando<br/>el campo pedido?"}
    red["Red de extracción estricta<br/>(puede decir NONE)"]
    gwTope{"¿Agotó los<br/>2 intentos?"}
    abandona["Abandona el campo<br/>y pasa al siguiente"]
    gwCompleto{"¿Perfil<br/>completo?"}
    cierra["Resumen de cierre<br/>o de pausa"]
  end
  subgraph Modelo["Modelo de lenguaje"]
    llm["Escribe el turno"]
  end
  ini --> saludo --> responde
  saludo -.-> warm
  responde --> elige --> prompt --> llm --> gwLlm
  gwLlm -- "no" --> fallback --> merge
  gwLlm -- "sí" --> parse --> merge --> gwFalta
  gwFalta -- "sí" --> red --> gwTope
  gwFalta -- "no" --> gwCompleto
  gwTope -- "sí" --> abandona --> gwCompleto
  gwTope -- "no" --> gwCompleto
  gwCompleto -- "no (hasta 12 turnos)" --> responde
  gwCompleto -- "sí" --> cierra --> fin
  abandona -. "sin datos suficientes" .-> cierra --> pausa
```

### UML · Estados del onboarding ReAct

```mermaid
stateDiagram-v2
  [*] --> Saludando : saludo instantáneo + warmup
  Saludando --> Preguntando : aprendiz responde
  Preguntando --> Generando : campo objetivo elegido
  Generando --> Extrayendo : respuesta del modelo
  Generando --> PreguntaDeterminista : timeout / error
  PreguntaDeterminista --> Fusionando
  Extrayendo --> Fusionando : DATA parseada
  Fusionando --> Recuperando : campo pedido sigue vacío
  Fusionando --> Evaluando : campo capturado
  Recuperando --> Evaluando : extracción estricta (valor o NONE)
  Evaluando --> Abandonando : 2º intento fallido
  Abandonando --> Evaluando
  Evaluando --> Preguntando : faltan campos y quedan turnos
  Evaluando --> Completado : 4 campos requeridos
  Evaluando --> EnPausa : sin turnos o campos abandonados
  Completado --> [*] : resumen de cierre, perfil marcado
  EnPausa --> [*] : resumen de pausa, se retoma después
```

Garantías: nunca repregunta lo que ya sabe; nunca guarda lo que el aprendiz dijo sobre otra cosa (la red estricta puede responder `NONE`); si algo queda sin contestar lo dice de frente en vez de cerrar con datos inventados.

Código: `domain/onboarding/agentic-onboarding.ts`, `domain/onboarding/strict-extraction.ts`, `application/onboarding/agentic-onboarding-use-case.ts`. Existe además un **motor por pasos** (`onboarding-state-engine-use-case.ts`, 6 pasos con `skip`) como camino determinista.

## 2. Apertura de la escena

Antes de hablar, la escena se **narra** en inglés compás a compás (briefing generado con tope de 180 tokens, se puede saltar, respeta «menos movimiento»). Luego la protopersona habla primero: el *kickoff* reutiliza el turno de chat con historial vacío. El aprendiz nunca tiene que romper el hielo. Durante la conversación la escena se puede volver a ver en un modal.

## 3. Turno de chat

Cada turno reconstruye el contexto **completo** en un solo prompt: memoria de escena (hechos concretos que sobreviven al recorte), historial en capas (recientes verbatim, smalltalk viejo colapsado a una nota), mensaje nuevo, ancla de personaje y directiva de continuidad. Luego, tres compuertas:

1. **Apertura segura**: el streaming se muestra en la burbuja solo si las primeras palabras no traen fuga de identidad («as an AI»), script no latino ni resaludo. Si es sospechosa, se oculta y se valida completa.
2. **¿La respuesta sirve?** Saneado (identidad, saludo repetido, muletilla repetida, brevedad de 3 oraciones). Si suena a máquina: se pide otra versión; si tampoco: «dilo más simple»; al tercer fallo la tutora **retoma la pregunta abierta** con una recuperación anclada a la escena, sin declarar amnesia.
   - **Juez de escena** (desde v0.9.0): una línea válida en el 1.er o 2.º intento se contrasta con los hechos de la escena (quién es, qué pasó, a qué hora) y con el rol del personaje. Primero un chequeo determinista gratis (deriva de hora), después el LLM con 60 tokens y 4 s de tope. Si la línea se sale de la escena, cuenta como fallida y pasa al siguiente intento; si el juez no responde a tiempo o su JSON no es válido, la línea se acepta: el juez nunca bloquea la conversación.
3. **Timeout de 60 s**: se rescatan los tokens parciales; si no hay ninguno, una disculpa en personaje. Nunca un error técnico.

Diagrama completo en [[Diagramas BPMN]] (Turno de chat).

## 4. El juez del turno

En paralelo al diálogo, un **clasificador corto** (80 tokens, 4 s de presupuesto) etiqueta el mensaje del aprendiz: qué ítem del checklist de la escena contesta, si es una negación que zanja el tema, la intención (respuesta, pedido de ayuda, meta‑pregunta…) y cuánta sustancia trae relativa a su nivel. Con esa etiqueta, la **máquina de estados de la escena** (checklist, presupuesto de turnos, veto, memoria) decide la directiva del siguiente turno. Si el JSON no pasa la guarda o se agota el tiempo, mandan las heurísticas deterministas: el peor caso es el comportamiento anterior, nunca un turno colgado.

Pedidos de aclaración («What do you mean?», «one more time») se reconocen como tales y la persona **reformula más simple sin salirse del personaje**, sin confundirlos con preguntas de la escena.

## 5. Corrección silenciosa

Cada mensaje del aprendiz pasa por un corrector con prompt determinista y conservador («cambia solo lo que está mal; si está bien responde OK»). Se hace diff contra el original; si cambió, se clasifica el error por taxonomía (`article`, `preposition`, `word_order`, …) y se guarda como `SilentError`. **Nunca se muestra a media conversación**: alimenta la lección y las tarjetas de repaso. Las correcciones triviales (puntuación) se filtran para que el reporte no tenga ruido.

## 6. Andamiaje en el turno

- **Sugerencias**: mientras el aprendiz escribe, Emma propone 3 respuestas graduadas coherentes con la escena (chips).
- **Autocompletado fantasma**: completa la frase parcial; TAB acepta.
- **Teach me**: fonética, gramática con las tres formas (afirmativa/negativa/interrogativa), tiempo verbal y verbos resaltados, respuestas modelo. Explicado en español.
- **Translate**: traducción bajo demanda.

Estas acciones son el único puente al español dentro de la práctica.

## 7. Cierre de escena

Cerrar en seco al agotar los turnos expulsaba al aprendiz justo después de una pregunta. Ahora: una pregunta abierta es un turno prometido (hasta 2 turnos de gracia) y desde el penúltimo turno la persona recibe la directiva de **rematar en personaje sin preguntar nada nuevo**. La escena termina por decisión narrativa, no por corte.

## 8. Feedback, lección y progresión

Al terminar, el cierre corre **todo en secuencia** y ningún guardado puede impedirlo:

```mermaid
flowchart LR
  A["Resume lo practicado<br/>(turnos, errores, tiempos)"] --> B["Separa lo corregible<br/>(fuera trivialidades)"]
  B --> C["Lección hablada de Emma<br/>en inglés, 4–7 oraciones, karaoke"]
  C --> D["Deja repaso pendiente<br/>(errores → tarjetas Leitner)"]
  D --> E["Registra el avance<br/>(métricas del método)"]
  E --> F["Sugiere qué practicar<br/>(ejercicio, repaso, par mínimo, escenario)"]
  F --> G["Juzga si aprobó<br/>(errores/turno vs barra del nivel)"]
  G --> H["Racha y nivel CEFR<br/>(3 aprobados seguidos promueven)"]
  H --> I["Marca el escenario<br/>y elige el próximo"]
  I --> J["Anota lecciones pendientes<br/>en la lista del estudiante"]
```

La lección de Emma es generada (380 tokens); si el modelo falla o devuelve basura, el resumen usa un respaldo determinista. Las recomendaciones llevan siempre un `reasonEs` explicable. Todo lo que Emma recomendó queda en la **lista de lecciones**, que nace únicamente del feedback de cierre (regla dura del dominio).

## 9. Prácticas dinámicas (v0.6.0)

- **Ejercicios**: veredicto correcto / casi / mal con diff por hueco; ante un «casi», segundo intento antes de la clave; pistas graduales; los fallos se vuelven tarjetas SRS con id estable.
- **Retos**: la rúbrica del libro como checklist de autoevaluación; «Pedir opinión a Emma» revisa criterio a criterio en español y propone versión mejorada en inglés (salida validada con Zod; si falla, la UI sigue).
- **Repaso**: recuerdo activo escrito con tolerancia a tipeo; caja Leitner visible.
- **Panel «Hoy»**: plan del día en el orden del método (repaso → ejercicios → reto → sonidos).

## 10. Voz

Un mismo mecanismo de micrófono sirve al chat y al laboratorio: se graba, se transcribe con Whisper sin salir del equipo y, según desde dónde se grabó, el texto entra como nota de voz o se compara con lo que había que pronunciar. Emma habla con una voz neuronal **local** (Kokoro en un Web Worker con WASM, desde v0.9.0–v0.9.1) con karaoke por palabra; la voz del sistema (Web Speech) solo cubre mientras baja el modelo o si falla. Algunos turnos exigen voz (con salida de emergencia). Ver [[IA local e híbrida]].

## Invariantes que fijan las pruebas

- Emma nunca cambia de idioma ni revela ser una IA.
- Nunca repregunta lo ya contestado.
- Ningún flujo depende de que el JSON del modelo salga bien.
- Ningún turno queda colgado: todo tiene presupuesto de reloj y respaldo.
- El dominio decide con enteros inyectados (día, turnos), nunca con `Date.now()`.
