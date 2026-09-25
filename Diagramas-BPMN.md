# Diagramas BPMN

La arquitectura del producto vive como proyecto **«EMMA Desktop»** en Processflow Architect (PFA), conectado por MCP. Vistas del proyecto: **C4** (contexto + contenedores), **BPMN · Onboarding ReAct**, **UML · Estados ReAct**, **BPMN · Simulación y feedback**, **BPMN · Turno de chat**, **BPMN · Repaso SRS**, **BPMN · Ruta y progresión** y **BPMN · Voz y pronunciación**.

## Cómo se mantienen sincronizados con el código

- Lo que se lee en el lienzo va en **lenguaje de producto**, no en rutas del repo: «Propone 3 respuestas», no `suggest-replies-use-case.ts`.
- El ancla al código vive **solo** en la instantánea de cada vista (`docs/diagramas/*.json`, campo `codigo` con `ruta/al/archivo.ts:símbolo`).
- La señal **«diagramas sincronizados»** del gate (`node scripts/diagrams-check.mjs`) falla si una caja no tiene descripción, si habla en rutas, o si su ancla apunta a un archivo o símbolo que ya no existe. Hoy verifica 4 vistas y 77 elementos.
- Regla aprendida (gotcha 2026‑09‑15): al dibujar un flujo se leen los **callers**, no solo el módulo. Un caso de uso dice lo que hace; solo su caller dice cuándo corre, o si no corre nunca. Tres de cuatro vistas describían secuencias que el código no ejecutaba; de ahí nació la señal.

Las cuatro vistas con instantánea se reproducen abajo (Mermaid y PNG exportado). Las vistas de onboarding y de simulación/feedback están en [[Flujos agénticos]]; el C4 en [[Arquitectura]].

---

## BPMN · Turno de chat

*Revisado 2026‑09‑15.* Un turno de conversación: las sugerencias siguen al borrador mientras la persona escribe, la respuesta se muestra solo si su apertura es segura, y hay tres intentos antes de que la tutora retome la pregunta abierta.

Carriles → código: Aprendiz (`run-chat-turn-use-case.ts:RunChatTurnArgs`) · Pantalla de chat (`use-suggestions.ts:useSuggestions`) · Tutora EMMA (`run-chat-turn-use-case.ts:runChatTurn`) · Modelo de lenguaje (`LlmGenerate`).

![Turno de chat](diagramas/turno-de-chat.png)

```mermaid
flowchart LR
  subgraph agg_Aprendiz["Aprendiz"]
    ini_mensaje(("Envía su mensaje"))
    elige_chip("Elige o redacta")
    fin_respuesta(("Sigue la conversación"))
  end
  subgraph agg_Pantalla["Pantalla de chat"]
    pide_sugerencias("Sugiere mientras escribe")
    stream_burbuja("Aparece en la burbuja")
  end
  subgraph agg_Tutora["Tutora EMMA"]
    genera_chips("Propone 3 respuestas")
    arma_prompt("Reconstruye la escena")
    gw_stream{"¿Apertura segura?"}
    fallback("Disculpa en personaje")
    sanea_valida("Limpia y controla")
    gw_valida{"¿La respuesta sirve?"}
    reintento_nudge("Pide otra versión")
    reformula("Dilo más simple")
    recuperacion("Retoma la pregunta")
    gw_valida2{"¿Sirve el 2º intento?"}
    gw_valida3{"¿Sirve el 3º intento?"}
  end
  subgraph agg_Modelo["Modelo de lenguaje"]
    genera_llm("Escribe el diálogo")
    timeout_60s(("Se pasa de un minuto"))
  end
  elige_chip -->|"envía"| ini_mensaje
  elige_chip -->|"mientras teclea"| pide_sugerencias
  pide_sugerencias -->|"pide ideas"| genera_chips
  genera_chips -->|"muestra chips"| elige_chip
  ini_mensaje -->|"su línea"| arma_prompt
  arma_prompt -->|"escena + consigna"| genera_llm
  genera_llm -->|"primeras palabras"| gw_stream
  genera_llm -->|"tarda demasiado"| timeout_60s
  gw_stream -->|"apertura segura"| stream_burbuja
  gw_stream -->|"sospechosa: se oculta"| sanea_valida
  stream_burbuja -->|"línea completa"| sanea_valida
  timeout_60s -->|"sin tokens parciales"| fallback
  timeout_60s -->|"rescata lo dicho"| sanea_valida
  sanea_valida -->|"revisa"| gw_valida
  gw_valida -->|"válida"| fin_respuesta
  gw_valida -->|"suena a máquina"| reintento_nudge
  reintento_nudge -->|"revisa de nuevo"| gw_valida2
  gw_valida2 -->|"válida"| fin_respuesta
  gw_valida2 -->|"tampoco sirve"| reformula
  reformula -->|"última revisión"| gw_valida3
  gw_valida3 -->|"válida"| fin_respuesta
  gw_valida3 -->|"tres fallidos"| recuperacion
  recuperacion -->|"sin declarar amnesia"| fin_respuesta
  fallback -->|"nunca un error técnico"| fin_respuesta
```

---

## BPMN · Ruta y progresión

*Revisado 2026‑09‑15.* El cierre corre TODO en secuencia (corregir, enseñar, dejar repaso, medir, sugerir), ningún guardado puede impedirlo, y recién después se decide racha, nivel, escenario superado y qué practicar ahora.

Carriles → código: Aprendiz y Cierre de sesión (`use-finish-session.ts:useFinishSession`) · Tutora EMMA (`emma-runtime.ts:createEmmaRuntime`) · Datos del aprendiz (`emma-runtime.ts:repos`).

![Ruta y progresión](diagramas/ruta-y-progresion.png)

```mermaid
flowchart LR
  subgraph agg_Aprendiz["Aprendiz"]
    ini_terminar(("Termina la sesión"))
    fin_veredicto(("Recibe el veredicto"))
  end
  subgraph agg_Cierre["Cierre de sesión"]
    arma_metrica("Resume lo practicado")
    ispass_ui("Juzga si aprobó")
    gw_marcar{"¿Aprobó o subió?"}
    marca_passed("Marca el escenario")
    recomienda("Elige el próximo")
  end
  subgraph agg_Tutora["Tutora EMMA"]
    filtra_errores("Separa lo corregible")
    evalua("Actualiza racha y nivel")
    lecion("Enseña y reporta")
    tarjetas_srs("Deja repaso pendiente")
    metricas("Registra el avance")
    recomendaciones("Sugiere qué practicar")
    store_progreso[("Historial del aprendiz")]
  end
  ini_terminar -->|"cierra la escena"| arma_metrica
  arma_metrica -->|"turnos y errores"| filtra_errores
  filtra_errores -->|"errores accionables"| lecion
  lecion -->|"luego (secuencial)"| tarjetas_srs
  tarjetas_srs -->|"falle o no"| metricas
  metricas -->|"falle o no"| recomendaciones
  tarjetas_srs -->|"guarda tarjetas"| store_progreso
  metricas -->|"guarda el avance"| store_progreso
  recomendaciones -->|"reporte y lección"| ispass_ui
  ispass_ui -->|"decide el nivel"| evalua
  evalua -->|"racha y nivel"| store_progreso
  evalua -->|"resultado"| gw_marcar
  gw_marcar -->|"passed o promoted"| marca_passed
  gw_marcar -->|"ninguna: no se marca"| recomienda
  marca_passed -->|"escenario superado"| store_progreso
  marca_passed -->|"¿y ahora qué?"| recomienda
  store_progreso -->|"ruta, metas y errores"| recomienda
  recomienda -->|"escenario o nada"| fin_veredicto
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

*Revisado 2026‑09‑15.* Un mismo mecanismo de micrófono sirve al chat y al laboratorio: se graba, se transcribe sin salir del equipo y, según desde dónde se grabó, el texto entra como nota de voz o se compara con lo que había que pronunciar. Deuda declarada en el propio diagrama: la comprobación de duración mínima no corre en el camino real.

Carriles → código: Aprendiz, Grabación de voz y Dictado local (`use-voice-input.ts:useVoiceInput`, `whisper-transcribe`) · Lab de pronunciación (`minimal-pair-lab.tsx:useSpokenAttempt`).

![Voz y pronunciación](diagramas/voz-y-pronunciacion.png)

```mermaid
flowchart LR
  subgraph agg_Aprendiz["Aprendiz"]
    ini_toggle(("Toca el micrófono"))
    detiene(("Suelta el micrófono"))
    nota_voz("Va como nota de voz")
    fin_chat(("Sigue la conversación"))
  end
  subgraph agg_Grabacion["Grabación de voz"]
    getusermedia("Pide permiso y graba")
    resamplea("Prepara el audio")
    gw_texto{"¿Se entendió algo?"}
  end
  subgraph agg_Dictado["Dictado local"]
    whisper("Transcribe sin subir nada")
    deuda["Deuda conocida: comprobación<br/>de duración mínima omitida"]
    compara("Compara con lo esperado")
  end
  subgraph agg_Lab["Lab de pronunciación"]
    gw_modo{"¿Desde dónde grabó?"}
    err_permiso(("Sin permiso de micro"))
    sin_texto("No te entendí")
    fin_veredicto(("Ve su veredicto"))
  end
  ini_toggle -->|"empieza a grabar"| getusermedia
  getusermedia -->|"permiso negado"| err_permiso
  err_permiso -->|"avisa y corta"| fin_veredicto
  getusermedia -->|"grabando"| detiene
  detiene -->|"audio grabado"| resamplea
  resamplea -->|"manda a transcribir"| whisper
  deuda -.- whisper
  whisper -->|"lo que oyó"| gw_texto
  gw_texto -->|"nada entendible"| sin_texto
  sin_texto -->|"cuenta como no logrado"| fin_veredicto
  gw_texto -->|"hay transcripción"| gw_modo
  gw_modo -->|"desde el chat"| nota_voz
  nota_voz -->|"texto y audio"| fin_chat
  gw_modo -->|"desde el lab"| compara
  compara -->|"qué se entendió"| fin_veredicto
```

---

## Deuda conocida de sincronización

Tras lo fusionado el 2026‑09‑25, tres lienzos en PFA describen el flujo anterior: «Voz y pronunciación» (turnos con voz obligatoria), «Simulación y feedback» (lista de lecciones) y «Repaso SRS» (recuerdo escrito). Las instantáneas pasan la señal del gate (anclas válidas), pero el dibujo se sincroniza con el skill `disenar-diagrama` cuando la app esté abierta.
