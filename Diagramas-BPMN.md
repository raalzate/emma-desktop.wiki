# Diagramas BPMN

La arquitectura del producto vive en Processflow Architect (PFA), conectado por MCP, repartida en cuatro proyectos con el prefijo «EMMA ·»:

| Proyecto | Vistas |
|---|---|
| **EMMA · Arquitectura** | C4 (contexto + contenedores) · Capas del renderer |
| **EMMA · Conversación** | Simulación y feedback · BPMN · Turno de chat · BPMN · Voz y pronunciación |
| **EMMA · Progreso y práctica** | Ruta y progresión · BPMN · Repaso SRS |
| **EMMA · Onboarding** | Onboarding ReAct (BPMN) · UML · Estados del agente |

## Cómo se mantienen sincronizados con el código

- Lo que se lee en el lienzo va en **lenguaje de producto**, no en rutas del repo: «Propone 3 respuestas», no `suggest-replies-use-case.ts`.
- El ancla al código vive **solo** en la instantánea de cada vista (`docs/diagramas/*.json`, campo `codigo` con `ruta/al/archivo.ts:símbolo`).
- La señal **«diagramas sincronizados»** del gate (`node scripts/diagrams-check.mjs`) falla si una caja no tiene descripción, si habla en rutas, o si su ancla apunta a un archivo o símbolo que ya no existe. Hoy verifica 4 vistas y 87 elementos.
- Regla aprendida (gotcha 2026‑09‑15): al dibujar un flujo se leen los **callers**, no solo el módulo. Un caso de uso dice lo que hace; solo su caller dice cuándo corre, o si no corre nunca. Tres de cuatro vistas describían secuencias que el código no ejecutaba; de ahí nació la señal.

Las cuatro vistas con instantánea se reproducen abajo: el Mermaid sale de `docs/diagramas/*.mmd` y está al día; los PNG son la última exportación y se indica cuál ya no corresponde. Las vistas de onboarding y de simulación/feedback están en [[Flujos agénticos]]; el C4 en [[Arquitectura]].

---

## BPMN · Turno de chat

*Revisado 2026‑10‑12.* Un turno de conversación: las sugerencias siguen al borrador mientras la persona escribe, la respuesta se muestra solo si su apertura es segura, un **juez de escena** revisa que la línea respete los hechos y el rol, y hay tres intentos antes de que la tutora retome la pregunta abierta. Si el juez no responde a tiempo, la línea pasa: nunca bloquea la conversación.

Carriles → código: Aprendiz (`run-chat-turn-use-case.ts:RunChatTurnArgs`) · Pantalla de chat (`use-suggestions.ts:useSuggestions`) · Tutora EMMA (`run-chat-turn-use-case.ts:runChatTurn`; juez de escena en `judge-scene-fidelity-use-case.ts:judgeSceneFidelity`) · Modelo de lenguaje (`LlmGenerate`).

> El PNG es de la exportación del 2026‑09‑21 y **no incluye el juez de escena** (v0.9.0). El Mermaid de abajo sí está al día.

![Turno de chat](diagramas/turno-de-chat.png)

```mermaid
flowchart LR
  subgraph agg_Aprendiz["Aprendiz"]
    ini_mensaje(("Envía su mensaje<br><i>Evento de Inicio</i>"))
    elige_chip("Elige o redacta<br><i>Tarea</i>")
    fin_respuesta(("Sigue la conversación<br><i>Evento de Fin</i>"))
  end
  subgraph agg_Pantalla_de_chat["Pantalla de chat"]
    pide_sugerencias("Sugiere mientras escribe<br><i>Tarea</i>")
    stream_burbuja("Aparece en la burbuja<br><i>Tarea</i>")
  end
  subgraph agg_Tutora_EMMA["Tutora EMMA"]
    genera_chips("Propone 3 respuestas<br><i>Tarea</i>")
    arma_prompt("Reconstruye la escena<br><i>Tarea</i>")
    gw_stream{"¿Apertura segura?<br><i>Compuerta Exclusiva</i>"}
    fallback("Disculpa en personaje<br><i>Tarea</i>")
    sanea_valida("Limpia y controla<br><i>Tarea</i>")
    gw_valida{"¿La respuesta sirve?<br><i>Compuerta Exclusiva</i>"}
    juez_escena("Juez de escena<br><i>Tarea</i>")
    juez_escena2("Juez de escena (2º intento)<br><i>Tarea</i>")
    reintento_nudge("Pide otra versión<br><i>Tarea</i>")
    reformula("Dilo más simple<br><i>Tarea</i>")
    recuperacion("Retoma la pregunta<br><i>Tarea</i>")
    gw_valida2{"¿Sirve el 2º intento?<br><i>Compuerta Exclusiva</i>"}
    gw_valida3{"¿Sirve el 3º intento?<br><i>Compuerta Exclusiva</i>"}
  end
  subgraph agg_Modelo_de_lenguaje["Modelo de lenguaje"]
    genera_llm("Escribe el diálogo<br><i>Tarea</i>")
    timeout_60s(("Se pasa de un minuto<br><i>Evento Temporizador</i>"))
  end
  elige_chip -->|"envía"| ini_mensaje
  gw_stream -->|"sospechosa: se oculta"| sanea_valida
  sanea_valida -->|"revisa"| gw_valida
  gw_valida -->|"suena a máquina"| reintento_nudge
  reintento_nudge -->|"revisa de nuevo"| gw_valida2
  gw_valida2 -->|"tampoco sirve"| reformula
  reformula -->|"última revisión"| gw_valida3
  gw_valida3 -->|"tres fallidos"| recuperacion
  genera_llm -->|"tarda demasiado"| timeout_60s
  pide_sugerencias -->|"pide ideas"| genera_chips
  genera_chips -->|"muestra chips"| elige_chip
  ini_mensaje -->|"su línea"| arma_prompt
  arma_prompt -->|"escena + consigna"| genera_llm
  genera_llm -->|"primeras palabras"| gw_stream
  gw_stream -->|"apertura segura"| stream_burbuja
  stream_burbuja -->|"línea completa"| sanea_valida
  timeout_60s -->|"sin tokens parciales"| fallback
  timeout_60s -->|"rescata lo dicho"| sanea_valida
  gw_valida -->|"válida"| juez_escena
  juez_escena -->|"en escena o sin respuesta a tiempo"| fin_respuesta
  juez_escena -->|"se sale de la escena"| reintento_nudge
  gw_valida2 -->|"válida"| juez_escena2
  juez_escena2 -->|"en escena o sin respuesta a tiempo"| fin_respuesta
  juez_escena2 -->|"se sale de la escena"| reformula
  gw_valida3 -->|"válida"| fin_respuesta
  recuperacion -->|"sin declarar amnesia"| fin_respuesta
  fallback -->|"nunca un error técnico"| fin_respuesta
  elige_chip -->|"mientras teclea"| pide_sugerencias
```

---

## BPMN · Ruta y progresión

*Revisado 2026‑10‑09.* El cierre corre TODO en secuencia (corregir, enseñar, dejar repaso, medir, sugerir), ningún guardado puede impedirlo, y recién después se decide racha y nivel. Subir de nivel escribe el nivel nuevo en el perfil y archiva las conversaciones del nivel superado. Al final, con correcciones las lecciones se asignan solas y el aprendiz va a «My lessons»; sin correcciones se le pregunta si practica otra vez o continúa.

Carriles → código: Aprendiz (`use-end-session.ts:useEndSession`) · Cierre de sesión (`use-finish-session.ts:useFinishSession`) · Tutora EMMA (`emma-runtime.ts:createEmmaRuntime`) · Datos del aprendiz (`emma-runtime.ts:repos`).

![Ruta y progresión](diagramas/ruta-y-progresion.png)

```mermaid
flowchart LR
  subgraph agg_Aprendiz["Aprendiz"]
    ini_terminar(("Termina la sesión<br><i>Evento de Inicio</i>"))
    fin_lecciones(("Va a sus lecciones<br><i>Evento de Fin</i>"))
    fin_eleccion(("Practica otra vez o continúa<br><i>Evento de Fin</i>"))
  end
  subgraph agg_Cierre_de_sesion["Cierre de sesión"]
    arma_metrica("Resume lo practicado<br><i>Tarea</i>")
    ispass_ui("Juzga si aprobó<br><i>Tarea</i>")
    gw_marcar{"¿Aprobó o subió?<br><i>Compuerta Exclusiva</i>"}
    marca_passed("Marca el escenario<br><i>Tarea</i>")
    recomienda("Elige el próximo<br><i>Subproceso</i>")
    plan_cierre("Decide el cierre<br><i>Tarea</i>")
    gw_correcciones{"¿Hubo algo que corregir?<br><i>Compuerta Exclusiva</i>"}
    asigna_lecciones("Asigna las lecciones<br><i>Tarea</i>")
  end
  subgraph agg_Tutora_EMMA["Tutora EMMA"]
    filtra_errores("Separa lo corregible<br><i>Tarea</i>")
    lecion("Enseña y reporta<br><i>Tarea</i>")
    tarjetas_srs("Deja repaso pendiente<br><i>Tarea</i>")
    metricas("Registra el avance<br><i>Tarea</i>")
    recomendaciones("Sugiere qué practicar<br><i>Tarea</i>")
    evalua("Actualiza racha y nivel<br><i>Tarea</i>")
    gw_promovio{"¿Subió de nivel?<br><i>Compuerta Exclusiva</i>"}
    actualiza_perfil("Sube el nivel del perfil<br><i>Tarea</i>")
    archiva_historial("Archiva las conversaciones del nivel anterior<br><i>Tarea</i>")
  end
  subgraph agg_Datos_del_aprendiz["Datos del aprendiz"]
    store_progreso[("Historial del aprendiz<br><i>Almacén de Datos</i>")]
    store_perfil[("Perfil del aprendiz<br><i>Almacén de Datos</i>")]
    store_conversaciones[("Conversaciones<br><i>Almacén de Datos</i>")]
    store_lecciones[("Mis lecciones<br><i>Almacén de Datos</i>")]
  end
  ini_terminar -->|"cierra la escena"| arma_metrica
  arma_metrica -->|"turnos y errores"| filtra_errores
  filtra_errores -->|"errores accionables"| lecion
  lecion -->|"luego (secuencial)"| tarjetas_srs
  tarjetas_srs -->|"falle o no"| metricas
  metricas -->|"falle o no"| recomendaciones
  tarjetas_srs -->|"guarda tarjetas"| store_progreso
  metricas -->|"guarda el avance"| store_progreso
  recomendaciones -->|"reporte, lección y correcciones"| ispass_ui
  ispass_ui -->|"decide el nivel"| evalua
  evalua -->|"racha y nivel"| store_progreso
  evalua -->|"resultado"| gw_promovio
  gw_promovio -->|"subió"| actualiza_perfil
  actualiza_perfil -->|"nivel nuevo"| store_perfil
  actualiza_perfil -->|"luego"| archiva_historial
  archiva_historial -->|"marca archivadas"| store_conversaciones
  archiva_historial --> gw_marcar
  gw_promovio -->|"no subió"| gw_marcar
  gw_marcar -->|"passed o promoted"| marca_passed
  gw_marcar -->|"ninguna: no se marca"| recomienda
  marca_passed -->|"escenario superado"| store_progreso
  marca_passed -->|"¿y ahora qué?"| recomienda
  store_progreso -->|"ruta, metas y errores"| recomienda
  recomienda -->|"escenario o nada"| plan_cierre
  plan_cierre --> gw_correcciones
  gw_correcciones -->|"hubo correcciones"| asigna_lecciones
  asigna_lecciones -->|"lecciones asignadas"| store_lecciones
  asigna_lecciones -->|"Start my lessons"| fin_lecciones
  gw_correcciones -->|"nada que corregir"| fin_eleccion
```

---

## BPMN · Repaso SRS

*Revisado 2026‑09‑15.* Los errores que EMMA calló durante la práctica se vuelven tarjetas de producción; otro día, la tanda trae solo lo vencido, primero lo más frágil y con tope de 15. Desde v0.6.0 el repaso es de **recuerdo activo**: el aprendiz escribe y se comprueba con tolerancia a tipeo.

Carriles → código: Aprendiz y Pantalla de repaso (`srs-review.tsx:SrsReview`) · Repaso espaciado (`review-session-use-case.ts:startReviewSession`) · Datos del aprendiz (`ISrsRepository`).

![Repaso SRS](diagramas/repaso-srs.png)

```mermaid
flowchart LR
  subgraph agg_Aprendiz["Aprendiz"]
    ini_practica(("Termina la práctica"))
    ini_repaso(("Abre el repaso"))
    responde("Intenta producirla")
    fin_repaso(("Tanda completa"))
  end
  subgraph agg_Pantalla["Pantalla de repaso"]
    muestra_tarjeta("Muestra la tarjeta")
    fin_sin_vencidas(("Nada por repasar"))
  end
  subgraph agg_SRS["Repaso espaciado"]
    crea_tarjetas("Convierte errores en tarjetas")
    guarda_nuevas("Guarda sólo lo nuevo")
    arma_sesion("Arma la tanda del día")
    gw_vencidas{"¿Hay algo vencido?"}
    gw_acierta{"¿Le salió?"}
    sube_caja("Espacia el repaso")
    baja_caja("Vuelve al principio")
    gw_quedan{"¿Quedan tarjetas?"}
  end
  subgraph agg_Datos["Datos del aprendiz"]
    store_tarjetas[("Tarjetas de repaso")]
  end
  ini_practica -->|"errores callados"| crea_tarjetas
  crea_tarjetas -->|"tarjetas de la sesión"| guarda_nuevas
  guarda_nuevas -->|"guarda en el equipo"| store_tarjetas
  ini_repaso -->|"pide la tanda"| arma_sesion
  store_tarjetas -->|"tarjetas guardadas"| arma_sesion
  arma_sesion -->|"vencidas para hoy"| gw_vencidas
  gw_vencidas -->|"ninguna vencida"| fin_sin_vencidas
  gw_vencidas -->|"hasta 15, frágiles primero"| muestra_tarjeta
  muestra_tarjeta -->|"pide producción"| responde
  responde -->|"se califica"| gw_acierta
  gw_acierta -->|"le salió"| sube_caja
  gw_acierta -->|"no le salió"| baja_caja
  sube_caja -->|"nueva fecha"| store_tarjetas
  baja_caja -->|"vuelve pronto"| store_tarjetas
  store_tarjetas -->|"tarjeta actualizada"| gw_quedan
  gw_quedan -->|"sí: siguiente"| muestra_tarjeta
  gw_quedan -->|"no: sesión completa"| fin_repaso
```

---

## BPMN · Voz y pronunciación

*Revisado 2026‑10‑12.* Un mismo mecanismo de micrófono sirve al chat y al laboratorio: se graba, se transcribe sin salir del equipo y, según desde dónde se grabó, el texto entra como nota de voz o se compara con lo que había que pronunciar. La **voz de Emma es local**: una voz neuronal que se genera en el equipo (Kokoro) y, solo como respaldo mientras baja el modelo (~326 MB, una vez) o si falla, la voz del sistema. Deuda declarada en el propio diagrama: la comprobación de duración mínima no corre en el camino real.

Carriles → código: Aprendiz, Grabación de voz y Dictado local (`use-voice-input.ts:useVoiceInput`, `whisper-transcribe`) · Lab de pronunciación (`minimal-pair-lab.tsx:useSpokenAttempt`) · Voz de Emma (`use-karaoke.ts:useKaraoke`; voz neuronal en `kokoro-tts.ts:synthesizeKokoro`, respaldo en `web-speech-tts.ts:speak`).

> El PNG es de la exportación del 2026‑09‑21 y **no incluye el carril «Voz de Emma»** (voz local, v0.9.0–v0.9.1). El Mermaid de abajo sí está al día.

![Voz y pronunciación](diagramas/voz-y-pronunciacion.png)

```mermaid
flowchart LR
  subgraph agg_Aprendiz["Aprendiz"]
    ini_toggle(("Toca el micrófono<br><i>Evento de Inicio</i>"))
    detiene(("Suelta el micrófono<br><i>Evento Intermedio</i>"))
    nota_voz("Va como nota de voz<br><i>Tarea</i>")
    fin_chat(("Sigue la conversación<br><i>Evento de Fin</i>"))
  end
  subgraph agg_Grabacion_de_voz["Grabación de voz"]
    getusermedia("Pide permiso y graba<br><i>Tarea</i>")
    resamplea("Prepara el audio<br><i>Tarea</i>")
    gw_texto{"¿Se entendió algo?<br><i>Compuerta Exclusiva</i>"}
  end
  subgraph agg_Dictado_local["Dictado local"]
    whisper("Transcribe sin subir nada<br><i>Tarea</i>")
    deuda_casos_uso["Deuda conocida<br><i>Anotación</i>"]
    compara("Compara con lo esperado<br><i>Tarea</i>")
  end
  subgraph agg_Lab_de_pronunciacion["Lab de pronunciación"]
    gw_modo{"¿Desde dónde grabó?<br><i>Compuerta Exclusiva</i>"}
    err_permiso(("Sin permiso de micro<br><i>Evento de Error</i>"))
    sin_texto("No te entendí<br><i>Tarea</i>")
    fin_veredicto(("Ve su veredicto<br><i>Evento de Fin</i>"))
  end
  subgraph agg_Voz_de_Emma["Voz de Emma"]
    ini_play(("Pulsa reproducir<br><i>Evento de Inicio</i>"))
    voz_neuronal("Voz neuronal en el equipo<br><i>Tarea</i>")
    voz_sistema("Voz del sistema<br><i>Tarea</i>")
    fin_escucha(("Escucha a Emma<br><i>Evento de Fin</i>"))
  end
  nota_voz -->|"texto y audio"| fin_chat
  deuda_casos_uso ---|"comprobación omitida"| whisper
  sin_texto -->|"cuenta como no logrado"| fin_veredicto
  err_permiso -->|"avisa y corta"| fin_veredicto
  gw_texto -->|"hay transcripción"| gw_modo
  compara -->|"qué se entendió"| fin_veredicto
  ini_toggle -->|"empieza a grabar"| getusermedia
  getusermedia -->|"permiso negado"| err_permiso
  getusermedia -->|"grabando"| detiene
  detiene -->|"audio grabado"| resamplea
  resamplea -->|"manda a transcribir"| whisper
  whisper -->|"lo que oyó"| gw_texto
  gw_texto -->|"nada entendible"| sin_texto
  gw_modo -->|"desde el chat"| nota_voz
  gw_modo -->|"desde el lab"| compara
  ini_play -->|"pide la voz"| voz_neuronal
  voz_neuronal -->|"lista a tiempo"| fin_escucha
  voz_neuronal -->|"aún descargando o falló"| voz_sistema
  voz_sistema -->|"habla sin esperar"| fin_escucha
```

---

## Deuda conocida de sincronización

Los **lienzos de PFA siguen pendientes** (tareas #203 y #213): «Turno de chat», «Voz y pronunciación», «Ruta y progresión» y «Simulación y feedback» describen el flujo anterior en Processflow Architect, porque la app no estaba conectada cuando se cambió el código. Las instantáneas de `docs/diagramas/` (y el Mermaid de esta página) sí están al día y pasan la señal del gate; el dibujo se sincroniza con el skill `disenar-diagrama` cuando la app esté abierta. Los PNG de «Turno de chat» y «Voz y pronunciación» se re‑exportan junto con ese trabajo.
