# Contexto académico

## El programa

| Dato | Valor |
|---|---|
| Programa | **Maestría Virtual en Computación para el Desarrollo de Aplicaciones Inteligentes (CODING)** |
| Unidad académica | Escuela de Ingeniería de Sistemas y Computación (EISC) |
| Universidad | Universidad del Valle (Cali, Colombia) |
| Modalidad | Virtual |
| Duración | 3 semestres de 18 semanas |
| Código SNIES | 116068 |
| Líneas | Procesos · Interacciones · Plataformas · Seguridad |
| Página oficial | https://eisc.univalle.edu.co/index.php/programas-academicos/maestria-en-computacion-para-el-desarrollo-de-aplicaciones-inteligentes |

El programa forma expertos en «ideación y materialización de aplicaciones inteligentes para responder a problemas concretos del mundo actual», profundizando en desarrollo de software, inteligencia artificial e interacción humano‑computador, con gestión de proyectos interdisciplinarios. El perfil del egresado incluye desarrollar aplicaciones inteligentes orientadas a servicios, aplicar fundamentos de programación, ciencia de datos e IA, identificar requerimientos computacionales apropiados y aplicar principios avanzados de diseño de software con énfasis en experiencia del usuario.

## El Trabajo Integrador

El plan de estudios contempla **tres Trabajos Integradores (I, II y III)**, uno por semestre, en momentos de 9 semanas y con 12 créditos prácticos en total. EMMA Desktop es el proyecto que atraviesa esos tres momentos: un producto real, instalable, evaluable con métricas y con una arquitectura que se puede defender.

## Equipo

| Rol | Nombre | Contacto |
|---|---|---|
| Estudiante | Oscar Andrés Osorio | oscar.andres.osorio@correounivalle.edu.co |
| Estudiante | Raúl Alzate (GitHub `raalzate`) | raul.alzate@correounivalle.edu.co |
| Asesor | **Raúl E. Gutiérrez de Piñerez Reyes, Ph.D.** | raul.gutierrez@correounivalle.edu.co |

Sobre el asesor: Docente Asociado de la EISC, profesor del **GUIA** (Grupo de Investigación de Inteligencia Artificial), área de **Procesamiento de Lenguaje Natural**. La asesoría es la que orienta las decisiones de IA y PLN del proyecto: el reparto «el LLM juzga, el código decide», la corrección silenciosa por clasificación de errores y la línea de destilación de la [[Propuesta de Machine Learning]].

Repositorio: https://github.com/raalzate/emma-desktop.

## Referencias

- Programa CODING (EISC, Universidad del Valle): https://eisc.univalle.edu.co/index.php/programas-academicos/maestria-en-computacion-para-el-desarrollo-de-aplicaciones-inteligentes
- Escuela de Ingeniería de Sistemas y Computación: https://eisc.univalle.edu.co/
- Repositorio del proyecto: https://github.com/raalzate/emma-desktop
- Vitrina pública: https://raalzate.github.io/emma-desktop/

## Cómo EMMA responde a los objetivos del programa

| Objetivo del programa | Cómo lo materializa EMMA |
|---|---|
| Aplicación inteligente para un problema concreto | Practicar inglés de trabajo sin exponer los errores a nadie: tutora conversacional que corre en el equipo del usuario. |
| Inteligencia artificial | LLM local (Gemma 4 sobre WebGPU) e híbrido (Gemini/OpenAI/Anthropic), reconocimiento de voz local (Whisper), síntesis de voz, flujos agénticos con validación determinista. Ver [[IA local e híbrida]] y [[Flujos agénticos]]. |
| Desarrollo de software | Arquitectura por capas + hexagonal, TDD con 1378 pruebas, gate único de calidad, CI y releases firmadas por workflow. Ver [[Arquitectura]] y [[Arnés y proceso de desarrollo]]. |
| Interacción humano‑computador | Inmersión 100 % en inglés con andamiaje en español, corrección silenciosa (los errores no interrumpen), voz en los dos sentidos, karaoke por palabra, rediseño visual «Café sereno». Ver [[Alcance y producto]]. |
| Procesos (línea) | Los flujos del producto están modelados en BPMN y sincronizados con el código por una señal del gate. Ver [[Diagramas BPMN]]. |
| Plataformas (línea) | App de escritorio multiplataforma (macOS, Windows, Linux), local‑first, sin servidor. |
| Seguridad (línea) | Sin cuenta ni telemetría; llaves de nube cifradas con el llavero del sistema; datos en JSON local; el modo local no envía un byte fuera del equipo. |
| Gestión de proyectos | Cuatro sprints de dos semanas seguidos de milestones versionados, artefactos SDD (specs, tareas) en issues de GitHub, tablero con prioridad/tamaño/estimación. |

## Fundamento pedagógico

El contenido no es improvisado: deriva del libro **«English for Software Engineers»** (material fuente en el repo), del que se trazan el ciclo de siete pasos, el plan de 24 semanas, las cinco métricas con umbrales A1–B2, el repaso Leitner y los pares mínimos. La matriz de trazabilidad sección‑a‑dinámica vive en `docs/BOOK_MAPPING.md`. Ver [[Pedagogía y currículo]].

## Contribución de tesis (línea de investigación abierta)

El proyecto deja planteada la tercera inteligencia que le falta al producto: la **predictiva**. Hoy conviven la generativa (LLM) y las reglas deterministas con constantes fijas (intervalos Leitner, barra de promoción, boosts de recomendación). La [[Propuesta de Machine Learning]] plantea reemplazar esas constantes por parámetros aprendidos de la telemetría del propio aprendiz, sin salir del dispositivo, con evaluación offline, modo sombra y activación reversible. La intervención más «de tesis» es cuantificar cuánto del LLM puede sustituir un clasificador destilado sin perder calidad de detección de errores.
