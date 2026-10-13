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
- La señal **«diagramas sincronizados»** del gate (`node scripts/diagrams-check.mjs`) falla si una caja no tiene descripción, si habla en rutas, o si su ancla apunta a un archivo o símbolo que ya no existe. Hoy verifica 4 vistas y 94 elementos.
- Regla aprendida (gotcha 2026‑09‑15): al dibujar un flujo se leen los **callers**, no solo el módulo. Un caso de uso dice lo que hace; solo su caller dice cuándo corre, o si no corre nunca. Tres de cuatro vistas describían secuencias que el código no ejecutaba; de ahí nació la señal.

Las cinco vistas con instantánea se reproducen abajo: el Mermaid sale de `docs/diagramas/*.mmd` y está al día; los PNG son la última exportación y se indica cuál ya no corresponde. Las vistas de onboarding y de simulación/feedback están en [[Flujos agénticos]]; el C4 en [[Arquitectura]].

---

## BPMN · Turno de chat

*Revisado 2026‑10‑13.* Un turno de conversación: antes de responder, un juez corto lee la intención del aprendiz; si no se entiende, la tutora le pide que lo diga de otra forma, y si se fue de tema lo reconoce y vuelve a la escena. Las sugerencias siguen al borrador mientras escribe, la respuesta se muestra sólo si su apertura es segura, un juez de escena revisa que la línea respete los hechos y el rol, y hay tres intentos antes de que la tutora retome la pregunta abierta.

Carriles → código: Aprendiz (`run-chat-turn-use-case.ts:RunChatTurnArgs`) · Pantalla de chat (`use-suggestions.ts:useSuggestions`) · Tutora EMMA (`run-chat-turn-use-case.ts:runChatTurn`; juez de escena en `judge-scene-fidelity-use-case.ts:judgeSceneFidelity`) · Modelo de lenguaje (`LlmGenerate`).


> El PNG es de la exportación del 2026‑10‑10: trae el juez de coherencia pero **no el juez de escena** (v0.9.0). El Mermaid de abajo sí está al día.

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
    sanea_valida("Limpia y controla<br><i>Tarea</i>")
    gw_valida{"¿La respuesta sirve?<br><i>Compuerta Exclusiva</i>"}
    juez_escena("Juez de escena<br><i>Tarea</i>")
    juez_escena2("Juez de escena (2º intento)<br><i>Tarea</i>")
    reintento_nudge("Pide otra versión<br><i>Tarea</i>")
    gw_valida2{"¿Sirve el 2º intento?<br><i>Compuerta Exclusiva</i>"}
    reformula("Dilo más simple<br><i>Tarea</i>")
    gw_valida3{"¿Sirve el 3º intento?<br><i>Compuerta Exclusiva</i>"}
    recuperacion("Retoma la pregunta<br><i>Tarea</i>")
    fallback("Disculpa en personaje<br><i>Tarea</i>")
    observa("Lee la intención<br><i>Tarea</i>")
    gw_coherencia{"¿Se entiende?<br><i>Compuerta Exclusiva</i>"}
    pide_reformular("Pide que lo reformule<br><i>Tarea</i>")
    reencauza("Vuelve a la escena<br><i>Tarea</i>")
    decide_consigna("Decide qué pedir<br><i>Tarea</i>")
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
  ini_mensaje -->|"su línea"| observa
  observa -->|"etiqueta el turno"| gw_coherencia
  gw_coherencia -->|"se entiende"| decide_consigna
  gw_coherencia -->|"no se entiende"| pide_reformular
  gw_coherencia -->|"se fue de tema"| reencauza
  decide_consigna -->|"consigna"| arma_prompt
  pide_reformular -->|"consigna"| arma_prompt
  reencauza -->|"consigna"| arma_prompt
```

---

## BPMN · Ruta y progresión

*Revisado 2026‑10‑10.* Entrar a una escena pasa por la lista de lecciones: con lecciones pendientes sólo se repite lo ya superado o la escena que pide una lección. El cierre corre TODO en secuencia —corregir, enseñar, dejar repaso, medir, sugerir—, ningún guardado puede impedirlo, y recién después se decide racha y nivel. Subir de nivel escribe el nivel nuevo en el perfil y archiva las conversaciones del nivel superado. Luego se suma el XP de la sesión y, con correcciones, las lecciones se asignan solas y el aprendiz va a My lessons; sin correcciones se le pregunta si practica otra vez o continúa.

Carriles → código: Aprendiz (`use-end-session.ts:useEndSession`) · Cierre de sesión (`use-finish-session.ts:useFinishSession`) · Tutora EMMA (`emma-runtime.ts:createEmmaRuntime`) · Datos del aprendiz (`emma-runtime.ts:repos`).

![Ruta y progresión](diagramas/ruta-y-progresion.png)

```mermaid
flowchart LR
  subgraph agg_Aprendiz["Aprendiz"]
    ini_terminar(("Termina la sesión<br><i>Evento de Inicio</i>"))
    fin_lecciones(("Va a sus lecciones<br><i>Evento de Fin</i>"))
    fin_eleccion(("Practica otra vez o continúa<br><i>Evento de Fin</i>"))
    ini_elige(("Elige una escena<br><i>Evento de Inicio</i>"))
    fin_escena(("Entra a la escena<br><i>Evento de Fin</i>"))
    fin_aviso(("Ve sus pendientes<br><i>Evento de Fin</i>"))
  end
  subgraph agg_Cierre_de_sesi_n["Cierre de sesión"]
    arma_metrica("Resume lo practicado<br><i>Tarea</i>")
    ispass_ui("Juzga si aprobó<br><i>Tarea</i>")
    gw_marcar{"¿Aprobó o subió?<br><i>Compuerta Exclusiva</i>"}
    marca_passed("Marca el escenario<br><i>Tarea</i>")
    recomienda("Elige el próximo<br><i>Subproceso</i>")
    plan_cierre("Decide el cierre<br><i>Tarea</i>")
    gw_correcciones{"¿Hubo algo que corregir?<br><i>Compuerta Exclusiva</i>"}
    asigna_lecciones("Asigna las lecciones<br><i>Tarea</i>")
    suma_xp("Suma XP de la sesión<br><i>Tarea</i>")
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
    archiva_historial("Archiva el historial<br><i>Tarea</i>")
  end
  subgraph agg_Datos_del_aprendiz["Datos del aprendiz"]
    store_progreso[("Historial del aprendiz<br><i>Almacén de Datos</i>")]
    store_perfil[("Perfil del aprendiz<br><i>Almacén de Datos</i>")]
    store_conversaciones[("Conversaciones<br><i>Almacén de Datos</i>")]
    store_lecciones[("Mis lecciones<br><i>Almacén de Datos</i>")]
    store_xp[("XP y logros<br><i>Almacén de Datos</i>")]
  end
  subgraph agg_Ruta["Ruta"]
    revisa_pendientes("Revisa sus lecciones<br><i>Tarea</i>")
    gw_puede{"¿Puede entrar?<br><i>Compuerta Exclusiva</i>"}
  end
  ini_terminar -->|"cierra la escena"| arma_metrica
  arma_metrica -->|"turnos y errores"| filtra_errores
  filtra_errores -->|"errores accionables"| lecion
  lecion -->|"luego (secuencial)"| tarjetas_srs
  tarjetas_srs -->|"falle o no"| metricas
  metricas -->|"falle o no"| recomendaciones
  tarjetas_srs -->|"guarda tarjetas"| store_progreso
  metricas -->|"guarda el avance"| store_progreso
  recomendaciones -->|"reporte y correcciones"| ispass_ui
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
  plan_cierre --> gw_correcciones
  gw_correcciones -->|"hubo correcciones"| asigna_lecciones
  asigna_lecciones -->|"lecciones asignadas"| store_lecciones
  asigna_lecciones -->|"Start my lessons"| fin_lecciones
  gw_correcciones -->|"nada que corregir"| fin_eleccion
  ini_elige -->|"pide abrirla"| revisa_pendientes
  store_lecciones -->|"pendientes"| revisa_pendientes
  revisa_pendientes -->|"decide"| gw_puede
  gw_puede -->|"permitida"| fin_escena
  gw_puede -->|"bloqueada"| fin_aviso
  recomienda -->|"escenario o nada"| suma_xp
  suma_xp -->|"guarda el XP"| store_xp
  suma_xp -->|"luego"| plan_cierre
```

---

## BPMN · Repaso SRS

*Revisado 2026‑10‑10.* Los errores que EMMA calló durante la práctica se vuelven tarjetas de producción; otro día, la tanda trae sólo lo vencido, primero lo más frágil y con tope de 15.

Carriles → código: Aprendiz y Pantalla de repaso (`srs-review.tsx:SrsReview`) · Repaso espaciado (`review-session-use-case.ts:startReviewSession`) · Datos del aprendiz (`ISrsRepository`).

![Repaso SRS](diagramas/repaso-srs.png)

```mermaid
flowchart LR
  subgraph agg_Aprendiz["Aprendiz"]
    ini_practica(("Termina la práctica<br><i>Evento de Inicio</i>"))
    ini_repaso(("Abre el repaso<br><i>Evento de Inicio</i>"))
    responde("Intenta producirla<br><i>Tarea</i>")
    fin_repaso(("Tanda completa<br><i>Evento de Fin</i>"))
  end
  subgraph agg_Pantalla_de_repaso["Pantalla de repaso"]
    muestra_tarjeta("Muestra la tarjeta<br><i>Tarea</i>")
    fin_sin_vencidas(("Nada por repasar<br><i>Evento de Fin</i>"))
    suma_xp_tarjeta("Suma XP<br><i>Tarea</i>")
  end
  subgraph agg_Repaso_espaciado["Repaso espaciado"]
    crea_tarjetas("Convierte errores en tarjetas<br><i>Tarea</i>")
    guarda_nuevas("Guarda sólo lo nuevo<br><i>Tarea</i>")
    arma_sesion("Arma la tanda del día<br><i>Tarea</i>")
    gw_vencidas{"¿Hay algo vencido?<br><i>Compuerta Exclusiva</i>"}
    gw_acierta{"¿Le salió?<br><i>Compuerta Exclusiva</i>"}
    sube_caja("Espacia el repaso<br><i>Tarea</i>")
    baja_caja("Vuelve al principio<br><i>Tarea</i>")
    gw_quedan{"¿Quedan tarjetas?<br><i>Compuerta Exclusiva</i>"}
  end
  subgraph agg_Datos_del_aprendiz["Datos del aprendiz"]
    store_tarjetas[("Tarjetas de repaso<br><i>Almacén de Datos</i>")]
  end
  crea_tarjetas -->|"tarjetas de la sesión"| guarda_nuevas
  arma_sesion -->|"vencidas para hoy"| gw_vencidas
  gw_acierta -->|"le salió"| sube_caja
  gw_acierta -->|"no le salió"| baja_caja
  ini_practica -->|"errores callados"| crea_tarjetas
  guarda_nuevas -->|"guarda en el equipo"| store_tarjetas
  ini_repaso -->|"pide la tanda"| arma_sesion
  store_tarjetas -->|"tarjetas guardadas"| arma_sesion
  gw_vencidas -->|"ninguna vencida"| fin_sin_vencidas
  gw_vencidas -->|"hasta 15, frágiles primero"| muestra_tarjeta
  muestra_tarjeta -->|"pide producción"| responde
  sube_caja -->|"nueva fecha"| store_tarjetas
  baja_caja -->|"vuelve pronto"| store_tarjetas
  store_tarjetas -->|"tarjeta actualizada"| gw_quedan
  gw_quedan -->|"sí: siguiente"| muestra_tarjeta
  gw_quedan -->|"no: sesión completa"| fin_repaso
  responde -->|"se califica"| suma_xp_tarjeta
  suma_xp_tarjeta --> gw_acierta
```

---

## BPMN · Voz y pronunciación

*Revisado 2026‑10‑13.* Un mismo mecanismo de micrófono sirve al chat y al laboratorio: mientras se graba se ve la onda de la voz, se transcribe sin salir del equipo y, según desde dónde se grabó, el texto entra como nota de voz o se compara con lo que había que pronunciar. En el laboratorio, el par mínimo se escucha dentro de una oración del nivel del aprendiz, se elige qué palabra sonó y cada respuesta suma XP. La voz de Emma es local: una voz neuronal que se genera en el equipo y, solo como respaldo mientras baja el modelo o si falla, la voz del sistema. Queda declarada la deuda: la comprobación de duración mínima no corre en el camino real.

Carriles → código: Aprendiz, Grabación de voz y Dictado local (`use-voice-input.ts:useVoiceInput`, `whisper-transcribe`) · Lab de pronunciación (`minimal-pair-lab.tsx:useSpokenAttempt`) · Voz de Emma (`use-karaoke.ts:useKaraoke`; voz neuronal en `kokoro-tts.ts:synthesizeKokoro`, respaldo en `web-speech-tts.ts:speak`).


> El PNG es de la exportación del 2026‑10‑10: trae la onda en vivo y los pares en oraciones pero **no el carril «Voz de Emma»** (voz local, v0.9.0–v0.9.1). El Mermaid de abajo sí está al día.

![Voz y pronunciación](diagramas/voz-y-pronunciacion.png)

```mermaid
flowchart LR
  subgraph agg_Aprendiz["Aprendiz"]
    ini_toggle(("Toca el micrófono<br><i>Evento de Inicio</i>"))
    detiene(("Suelta el micrófono<br><i>Evento Intermedio</i>"))
    nota_voz("Va como nota de voz<br><i>Tarea</i>")
    fin_chat(("Sigue la conversación<br><i>Evento de Fin</i>"))
  end
  subgraph agg_Grabaci_n_de_voz["Grabación de voz"]
    getusermedia("Pide permiso y graba<br><i>Tarea</i>")
    resamplea("Prepara el audio<br><i>Tarea</i>")
    gw_texto{"¿Se entendió algo?<br><i>Compuerta Exclusiva</i>"}
    onda_en_vivo("Muestra la onda<br><i>Tarea</i>")
  end
  subgraph agg_Dictado_local["Dictado local"]
    whisper("Transcribe sin subir nada<br><i>Tarea</i>")
    compara("Compara con lo esperado<br><i>Tarea</i>")
    deuda_casos_uso["Deuda conocida<br><i>Anotación</i>"]
  end
  subgraph agg_Lab_de_pronunciaci_n["Lab de pronunciación"]
    err_permiso(("Sin permiso de micro<br><i>Evento de Error</i>"))
    gw_modo{"¿Desde dónde grabó?<br><i>Compuerta Exclusiva</i>"}
    sin_texto("No te entendí<br><i>Tarea</i>")
    fin_veredicto(("Ve su veredicto<br><i>Evento de Fin</i>"))
    ini_par(("Abre un par mínimo<br><i>Evento de Inicio</i>"))
    escucha_oracion("Escucha la oración<br><i>Tarea</i>")
    elige_palabra("Elige lo que oyó<br><i>Tarea</i>")
    suma_xp_par("Suma XP<br><i>Tarea</i>")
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
  detiene -->|"audio grabado"| resamplea
  resamplea -->|"manda a transcribir"| whisper
  whisper -->|"lo que oyó"| gw_texto
  gw_texto -->|"nada entendible"| sin_texto
  gw_modo -->|"desde el chat"| nota_voz
  gw_modo -->|"desde el lab"| compara
  getusermedia -->|"grabando"| onda_en_vivo
  onda_en_vivo -->|"termina de hablar"| detiene
  ini_par -->|"reproduce"| escucha_oracion
  escucha_oracion -->|"elige"| elige_palabra
  elige_palabra -->|"acierto o intento"| suma_xp_par
  suma_xp_par -->|"ve si acertó"| fin_veredicto
  ini_play -->|"pide la voz"| voz_neuronal
  voz_neuronal -->|"lista a tiempo"| fin_escucha
  voz_neuronal -->|"aún descargando o falló"| voz_sistema
  voz_sistema -->|"habla sin esperar"| fin_escucha
```

---

## Simulación y feedback

*Revisado 2026‑10‑10.* La sesión completa de punta a punta: entrar a la escena (con el bloqueo por lecciones pendientes), la antesala, cada turno con su juez de coherencia y tres intentos de respuesta, la corrección silenciosa en paralelo y el cierre: reporte, nivel, XP y el plan de lecciones. El detalle de cada tramo vive en «BPMN · Turno de chat» y «BPMN · Ruta y progresión».

![Simulación y feedback](diagramas/simulacion-y-feedback.png)

```mermaid
flowchart LR
  subgraph agg_Estudiante["Estudiante"]
    abre_practica(("Abre la práctica<br><i>Evento de Inicio</i>"))
    elige_escenario("Elige escenario<br><i>Tarea</i>")
    fin_a_lecciones(("Va a sus lecciones<br><i>Evento de Fin</i>"))
    lee_antesala_es("Lee la antesala<br><i>Tarea</i>")
    habla_escribe_en("Habla o escribe<br><i>Tarea</i>")
    lee_el_reporte("Lee su lección<br><i>Tarea</i>")
    sesion_cerrada(("Practica o continúa<br><i>Evento de Fin</i>"))
  end
  subgraph agg_Tutora_EMMA["Tutora EMMA"]
    gw_pendientes{"¿Tiene pendientes?<br><i>Compuerta Exclusiva</i>"}
    genera_contrato_escena("Prepara la escena<br><i>Tarea</i>")
    contrato_valido{"¿Hechos válidos?<br><i>Compuerta Exclusiva</i>"}
    framing_del_catalogo("Usa el catálogo<br><i>Tarea</i>")
    arma_system_briefing("Arma la escena<br><i>Tarea</i>")
    observa_turno("Lee la intención<br><i>Tarea</i>")
    construye_prompt_turno("Decide la consigna<br><i>Tarea</i>")
    limpia_y_valida("Limpia y valida<br><i>Tarea</i>")
    respuesta_valida{"¿La respuesta sirve?<br><i>Compuerta Exclusiva</i>"}
    recupera_en_personaje("Retoma la pregunta<br><i>Tarea</i>")
    muestra_linea_voz("Muestra y lee la línea<br><i>Tarea</i>")
    chequea_gramatica("Revisa la gramática<br><i>Tarea</i>")
    bufer_de_errores["Errores de la sesión<br><i>Objeto de Datos</i>"]
    fin_de_sesion{"¿Termina la escena?<br><i>Compuerta Exclusiva</i>"}
    persiste_errores("Guarda los errores<br><i>Tarea</i>")
    arma_reporte_feedback("Arma la lección<br><i>Tarea</i>")
    evalua_progresion("Decide el nivel<br><i>Tarea</i>")
    suma_xp("Suma XP<br><i>Tarea</i>")
    perfil_sqlite[("Datos del aprendiz<br><i>Almacén de Datos</i>")]
    gw_cierre{"¿Hubo correcciones?<br><i>Compuerta Exclusiva</i>"}
    asigna_lecciones("Asigna las lecciones<br><i>Tarea</i>")
  end
  subgraph agg_Modelo_de_lenguaje["Modelo de lenguaje"]
    genera_hechos_escena("Escribe los hechos<br><i>Tarea</i>")
    genera_respuesta("Genera la respuesta<br><i>Tarea</i>")
    corrige_turno("Corrige el turno<br><i>Tarea</i>")
  end
  abre_practica -->|"entra"| elige_escenario
  elige_escenario -->|"escena elegida"| gw_pendientes
  gw_pendientes -->|"bloqueada"| fin_a_lecciones
  gw_pendientes -->|"permitida"| genera_contrato_escena
  genera_contrato_escena -->|"pide hechos"| genera_hechos_escena
  genera_hechos_escena -->|"4 líneas"| contrato_valido
  contrato_valido -->|"hechos válidos"| arma_system_briefing
  contrato_valido -->|"el modelo falló"| framing_del_catalogo
  framing_del_catalogo -->|"respaldo"| arma_system_briefing
  arma_system_briefing -->|"antesala en español"| lee_antesala_es
  lee_antesala_es -->|"comienza"| habla_escribe_en
  habla_escribe_en -->|"su línea"| observa_turno
  habla_escribe_en -->|"en paralelo"| chequea_gramatica
  observa_turno -->|"intención"| construye_prompt_turno
  construye_prompt_turno -->|"consigna"| genera_respuesta
  genera_respuesta -->|"palabra por palabra"| limpia_y_valida
  limpia_y_valida -->|"revisa"| respuesta_valida
  respuesta_valida -->|"sirve"| muestra_linea_voz
  respuesta_valida -->|"otro intento (hasta 3)"| genera_respuesta
  respuesta_valida -->|"tres fallidos"| recupera_en_personaje
  recupera_en_personaje -->|"retoma"| muestra_linea_voz
  muestra_linea_voz -->|"turno completo"| fin_de_sesion
  fin_de_sesion -->|"sigue la escena"| habla_escribe_en
  fin_de_sesion -->|"objetivo o tope"| persiste_errores
  chequea_gramatica -->|"pide corrección"| corrige_turno
  corrige_turno -->|"errores enseñables"| bufer_de_errores
  bufer_de_errores -->|"errores de la sesión"| arma_reporte_feedback
  persiste_errores -->|"guarda errores"| perfil_sqlite
  persiste_errores -->|"luego"| arma_reporte_feedback
  arma_reporte_feedback -->|"luego"| evalua_progresion
  evalua_progresion -->|"racha y nivel"| perfil_sqlite
  evalua_progresion -->|"resultado"| suma_xp
  suma_xp -->|"guarda el XP"| perfil_sqlite
  suma_xp -->|"lección, nivel y XP"| lee_el_reporte
  lee_el_reporte -->|"cierra la lección"| gw_cierre
  gw_cierre -->|"hubo correcciones"| asigna_lecciones
  asigna_lecciones -->|"Start my lessons"| fin_a_lecciones
  gw_cierre -->|"nada que corregir"| sesion_cerrada
```

## Deuda conocida de sincronización

Los lienzos de PFA se regeneraron el 2026‑10‑10 desde las instantáneas (#203 y #213, cerradas con el PR #227), repartidos en cuatro proyectos «EMMA ·». Queda por llevar al lienzo lo fusionado el 2026‑10‑12: el **juez de escena** en «Turno de chat» y el carril **«Voz de Emma»** (Kokoro local) en «Voz y pronunciación». Las instantáneas de `docs/diagramas/` ya lo tienen; el lienzo se sincroniza con el skill `disenar-diagrama` cuando la app esté abierta.
