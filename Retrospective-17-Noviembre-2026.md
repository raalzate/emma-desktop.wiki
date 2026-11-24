# EMMA Desktop — Retrospectiva al 17 de noviembre de 2026

Nov 17, 2026 · @Oscar Andrés

## Cómo correr la sesión

Esta retrospectiva cubre los dos últimos sprints: v0.10.0 (13 al 23 oct) y v0.11.0 (24 oct al 17 nov). Viene preparada con hechos del repositorio; lo que cada integrante vivió y no dejó rastro en GitHub se agrega en la sesión.


| Fase | Minutos | Qué se hace |
| --- | --- | --- |
| 1. Abrir | 5 | Leer el acuerdo de partida y revisar las acciones de la retro anterior, si las hay |
| 2. Recopilar datos | 10 | Repasar la línea de tiempo y agregar lo que falte |
| 3. Entender | 20 | Completar «qué salió bien» y «qué no», y votar los 2 o 3 problemas que más pesan |
| 4. Decidir | 15 | Elegir máximo tres acciones, cada una con responsable y fecha |
| 5. Cerrar | 5 | Calificar la sesión del 1 al 5 y fijar cuándo se revisan las acciones |


## Datos del periodo

Los dos sprints entregaron en ráfagas de un solo día, separadas por semanas sin movimiento en `main`. Esta es la línea de tiempo, de lo más reciente a lo más antiguo:

| Fecha | Qué pasó |
| --- | --- |
| 17 nov | El PR #320 cumple 7 días abierto; el milestone v0.11.0 sigue en 0 de 40 |
| 10 nov | Se fusiona el PR #280. Se abre el PR #320 con 17 commits hechos entre las 9:27 y las 11:03; sus tres checks pasan |
| 6 nov | Primer commit en `main` después de v0.10.0: el arreglo de la puerta de IA en modo nube sin llave |
| 5 nov | Vence el milestone v0.10.0; queda abierto aunque está al 100 % |
| 24 oct–5 nov | 13 días sin commits en `main` |
| 23 oct | 26 commits en una tarde: puerta de IA con nube, voz nativa y gate de Windows (falla 3 veces y se corrige en el PR #276). Tag v0.10.0 y publicación como Latest |
| 13 oct | v0.9.2 publicada; empieza el sprint de v0.10.0 |

Cifras del periodo: 21 elementos cerrados en v0.10.0 y 0 en v0.11.0; 5 PR fusionados (cuatro el 23 oct y el #280 el 10 nov); v0.10.0 salió 13 días antes de su fecha límite.

## Qué salió bien

El producto avanzó rápido y con red de seguridad: v0.10.0 salió antes de su fecha y el gate detuvo los errores antes de que llegaran al usuario.

- **Entrega antes de lo planeado.** v0.10.0 salió el 23 oct con fecha límite el 5 nov, y v0.9.0 salió 11 días antes de la suya.
- **El gate cumplió su función.** En Windows falló tres veces por diferencias reales del sistema (finales de línea, rutas cortas, permisos) y no dejó pasar nada hasta corregirlas (#276).
- **Decisiones guiadas por medición.** La voz bajó de 9,6 s a 0,68 s porque se midió cada alternativa; el umbral del smoke de voz se ajustó a lo que midió el runner de macOS en vez de aceptar falsos rojos (#273).
- **Cada incidente deja un freno.** El arreglo de Windows quedó registrado en `docs/gotchas.md`, como antes el dmg roto de v0.1.0 dejó el smoke de producción en el gate.
- **Especificación antes de código.** v0.11.0 llegó al PR con 8 historias, 38 requisitos, 10 criterios de éxito y 37 tareas enlazadas.
- **Privacidad como requisito.** El audio de v0.11.0 nunca sale del equipo, ni siquiera con la IA en la nube.


## Qué no salió bien

El código avanzó bien, pero el seguimiento no lo refleja: desde afuera, el proyecto parece detenido desde el 23 oct.

- **Trabajo en ráfagas.** 26 commits en una tarde el 23 oct y 17 en hora y media el 10 nov, con 13 días sin commits en el medio. Con ese ritmo, un burndown diario no muestra nada útil.
- **Las tareas solo se cierran al fusionar.** v0.11.0 marca 0 de 40 aunque el código está listo, y el backlog lleva 25 días sin bajar.
- **El PR espera.** El #320 lleva 7 días abierto y no tiene una revisión visible del otro integrante.
- **Tablero desordenado.** v0.10.0 sigue abierto después de vencer, v0.11.0 no tiene fecha límite y #281 figura en Backlog aunque está en desarrollo.
- **Documentación que se queda atrás.** La página «Estado del proyecto» de la wiki sigue en v0.9.2, el lienzo de Processflow Architect no cambia desde el 12 oct y los PNG de los diagramas son del 10 oct.
- **Backlog sin refinar.** No hay ninguna historia registrada para después de v0.11.0.
- **Métricas de IA a medias.** Las evals A1 no tienen resultados guardados, y el costo y la energía no se han medido.
- **Autoría concentrada.** Todos los commits de `main` salen de las cuentas de Raúl, así que el aporte del otro integrante no queda registrado.


## Por qué pasó

Casi todos los problemas salen de cuatro causas. Son hipótesis a partir de los datos y se confirman o se descartan en la sesión.

| Causa probable | Síntomas que explica |
| --- | --- |
| **El gate cuida el código, no la gestión.** Lo que tiene una señal automática se mantiene (pruebas, instantáneas de diagramas, notas de release); lo que no la tiene se desactualiza. | Milestones abiertos o sin fecha, wiki en v0.9.2, lienzo de Processflow Architect y PNG atrasados |
| **La unidad de trabajo es la feature, no la tarea.** Con Claude Code una feature completa sale en una sesión, y sus tareas se cierran juntas con el PR final. | Ráfagas de un día, 0 de 40 en v0.11.0, burndown plano |
| **Un solo punto de paso.** Revisar, fusionar, publicar y editar el lienzo depende de las cuentas y del equipo de Raúl. | PR #320 esperando, 13 días sin commits, autoría concentrada |
| **Sin fecha meta no hay cierre.** v0.11.0 no tiene fecha límite ni una review agendada que obligue a fusionar. | PR abierto sin urgencia, backlog sin refinar para el siguiente sprint |