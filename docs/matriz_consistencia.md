# Matriz de consistencia

**Tesis:** *Desarrollo y evaluación de un chatbot educativo basado en IA generativa y RAG para reforzar el aprendizaje de cinemática preuniversitaria en una academia de Chachapoyas*
**Autor:** Elmer Dante Rojas Zuta · Proyecto de Investigación II (MIA-UNI)
**Versión:** diciembre de 2026. Objetivos e hipótesis reorientados a un diseño experimental, según la observación del docente (ver [historial de cambios](#5-historial-de-cambios)). Versiones en Word: [`entregables/Matriz_consistencia_operacionalizacion_Rojas_Zuta.docx`](entregables/Matriz_consistencia_operacionalizacion_Rojas_Zuta.docx) y [`entregables/Problemas_objetivos_hipotesis_Rojas_Zuta.docx`](entregables/Problemas_objetivos_hipotesis_Rojas_Zuta.docx).

## 1. Matriz resumida

| Problema | Objetivo | Hipótesis | Variables | Indicador | Prueba |
|---|---|---|---|---|---|
| **PG.** Efecto del chatbot en el rendimiento frente al refuerzo convencional | **OG.** Desarrollar el chatbot, evaluar el aporte de RAG, determinar la satisfacción y comparar el rendimiento | **HG.** Rendimiento significativamente mayor con el chatbot, ajustado por el rendimiento inicial | VI: condición de grupo · VD: rendimiento en cinemática · Covariable: rendimiento inicial | Puntaje de post-test (0–20) | ANCOVA |
| **PE1.** Efecto de RAG en la corrección | **OE1.** Determinar el efecto de RAG en la proporción de respuestas correctas | **HE1.** Proporción de respuestas correctas significativamente mayor con RAG | VI: configuración del sistema · VD: calidad de la respuesta (corrección) | Proporción de respuestas correctas | McNemar |
| **PE2.** Efecto de RAG en el sustento | **OE2.** Determinar el efecto de RAG en las respuestas con afirmaciones no sustentadas | **HE2.** Proporción de respuestas con al menos una afirmación no sustentada significativamente menor con RAG | VI: configuración del sistema · VD: calidad de la respuesta (sustento) | Proporción de respuestas con al menos una afirmación no sustentada | McNemar |
| **PE3.** Satisfacción frente al punto neutro | **OE3.** Verificar si la satisfacción supera el punto neutro | **HE3.** Mediana de satisfacción significativamente superior a 3 | VD: satisfacción con el chatbot | Mediana del puntaje global (1–5) | Wilcoxon de una muestra |
| **PE4.** Diferencia en el post-test ajustada por el pre-test | **OE4.** Estimar la diferencia en el puntaje promedio del post-test | **HE4.** Puntaje promedio de post-test significativamente mayor en el grupo con chatbot | VI: condición de grupo · VD: rendimiento en cinemática · Covariable: rendimiento inicial | Puntaje de post-test (0–20) | ANCOVA |

## 2. Matriz desarrollada

### 2.1 Problema, objetivo e hipótesis generales

| | |
|---|---|
| **Problema general (PG)** | ¿En qué medida el uso de un chatbot educativo basado en IA generativa y RAG, accesible a través de WhatsApp, mejora el rendimiento en cinemática de los estudiantes preuniversitarios de la Academia Ágora de Chachapoyas, en comparación con el refuerzo académico convencional? |
| **Objetivo general (OG)** | Desarrollar un chatbot educativo basado en inteligencia artificial generativa con generación aumentada por recuperación (RAG), evaluar el aporte de RAG a la calidad de sus respuestas, determinar la satisfacción de los estudiantes con el chatbot y comparar el rendimiento en cinemática de los estudiantes preuniversitarios de la Academia Ágora de Chachapoyas con acceso al chatbot frente al de quienes reciben refuerzo académico convencional. |
| **Hipótesis general (HG)** | Los estudiantes preuniversitarios de la Academia Ágora de Chachapoyas que tienen acceso al chatbot educativo basado en inteligencia artificial generativa con RAG como recurso de refuerzo alcanzan un rendimiento en cinemática significativamente mayor que quienes reciben refuerzo académico convencional, al ajustar la comparación por el rendimiento inicial. |
| **Variables** | Independiente: condición de grupo (experimental / control). Dependiente: rendimiento en cinemática. Covariable: rendimiento inicial. |
| **Indicador** | Puntaje de post-test (escala 0–20). Covariable: puntaje de pre-test (0–20). |
| **Instrumento** | Prueba de cinemática en dos formas paralelas (A y B), con el orden contrabalanceado. |
| **Análisis** | Equivalencia inicial (diferencias estandarizadas) y ANCOVA del post-test con el pre-test como covariable, con tamaño del efecto (α = 0,05). |

### 2.2 Problemas, objetivos e hipótesis específicos

| Problema específico | Objetivo específico | Hipótesis específica | Variables e indicadores | Instrumento y análisis |
|---|---|---|---|---|
| **PE1.** ¿Cuál es el efecto de incorporar RAG sobre la proporción de respuestas correctas de un modelo de lenguaje, respecto del mismo modelo sin recuperación de información, ante el mismo conjunto de preguntas de cinemática y las mismas instrucciones pedagógicas? | **OE1.** Determinar el efecto de incorporar RAG sobre la proporción de respuestas correctas, comparando el mismo modelo de lenguaje con y sin recuperación de información sobre el mismo conjunto de preguntas de cinemática y con las mismas instrucciones pedagógicas. | **HE1.** El modelo de lenguaje con RAG genera una proporción de respuestas correctas significativamente mayor que el mismo modelo sin recuperación de información, al responder el mismo conjunto de preguntas de cinemática con las mismas instrucciones pedagógicas. | **VI:** configuración del sistema (con RAG / sin RAG). **VD:** calidad de la respuesta, dimensión corrección. **Indicador:** proporción de respuestas correctas. | Banco controlado de preguntas (evaluación final: 120 preguntas), verificación contra la clave y rúbrica experta a ciegas. McNemar e intervalo bootstrap. |
| **PE2.** ¿Cuál es el efecto de incorporar RAG sobre la proporción de respuestas que contienen al menos una afirmación no sustentada, respecto del mismo modelo sin recuperación de información? | **OE2.** Determinar el efecto de incorporar RAG sobre la proporción de respuestas que contienen al menos una afirmación no sustentada, comparando el mismo modelo de lenguaje con y sin recuperación sobre el mismo conjunto de preguntas, mediante una rúbrica aplicada a ciegas con la misma evidencia de referencia. | **HE2.** El modelo de lenguaje con RAG genera una proporción de respuestas con al menos una afirmación no sustentada significativamente menor que el mismo modelo sin recuperación de información, bajo las mismas condiciones de evaluación. | **VI:** configuración del sistema (con RAG / sin RAG). **VD:** calidad de la respuesta, dimensión sustento. **Indicador:** proporción de respuestas con al menos una afirmación no sustentada. | Rúbrica experta aplicada a ciegas; evidencia de referencia común: clave, solución de referencia y fichas del corpus. McNemar; acuerdo entre evaluadores (kappa). |
| **PE3.** ¿La mediana del puntaje de satisfacción con el chatbot en el grupo experimental supera el punto neutro de la escala (valor 3 en una escala de 1 a 5)? | **OE3.** Verificar si la mediana del puntaje de satisfacción con el chatbot en el grupo experimental supera el punto neutro de la escala (valor 3 en una escala de 1 a 5), mediante un cuestionario con ítems tipo Likert validado por juicio de expertos. | **HE3.** La mediana del puntaje de satisfacción con el chatbot en el grupo experimental es significativamente superior a 3, valor correspondiente al punto neutro de la escala de 1 a 5. | **VD:** satisfacción con el chatbot. **Indicador:** mediana del puntaje global de satisfacción (1–5). **Valor de referencia:** 3. | Cuestionario tipo Likert validado por juicio de expertos (V de Aiken; alfa de Cronbach). Wilcoxon de una muestra frente a 3. |
| **PE4.** ¿Cuál es la diferencia en el puntaje promedio del post-test de cinemática entre el grupo con acceso al chatbot como recurso de refuerzo y el grupo con refuerzo académico convencional, ajustando por el puntaje del pre-test? | **OE4.** Estimar la diferencia en el puntaje promedio del post-test de cinemática entre el grupo con acceso al chatbot como recurso de refuerzo y el grupo con refuerzo académico convencional, ajustando por el puntaje del pre-test. | **HE4.** El grupo con acceso al chatbot como recurso de refuerzo obtiene un puntaje promedio de post-test de cinemática significativamente mayor que el grupo con refuerzo académico convencional, después de ajustar por el puntaje de pre-test. | **VI:** condición de grupo (experimental / control). **VD:** rendimiento en cinemática. **Covariable:** rendimiento inicial. **Indicador:** puntaje de post-test (0–20). | Prueba de cinemática, formas paralelas A y B (V de Aiken; KR-20). ANCOVA con el pre-test como covariable y tamaño del efecto. |

**Criterio de los verbos:** «Determinar el efecto» en las comparaciones controladas con y sin RAG (OE1, OE2); «Verificar si» en el contraste contra un valor de referencia (OE3); «Estimar la diferencia» en la diferencia de promedios ajustada por el pre-test (OE4).

## 3. Operacionalización de variables

| Variable | Tipo | Definición operacional | Dimensiones | Indicadores | Escala | Instrumento |
|---|---|---|---|---|---|---|
| **Configuración del sistema** | Independiente (componente técnico) | Variante del sistema que responde el banco controlado de preguntas: el mismo modelo de lenguaje (Llama 3.3 70B) y la misma plantilla pedagógica, con o sin recuperación de fichas del corpus. | — | Con RAG / sin RAG. | Nominal | Archivo de configuración versionado. |
| **Calidad de la respuesta** | Dependiente (componente técnico) | Grado en que la respuesta del tutor es correcta y está sustentada, evaluado sobre el mismo banco de preguntas de cinemática en ambas configuraciones. | D1. Corrección.<br>D2. Sustento. | D1. Proporción de respuestas correctas.<br>D2. Proporción de respuestas con al menos una afirmación no sustentada. | Nominal dicotómica por respuesta; se resume como proporción. | D1. Verificación contra la clave y rúbrica experta a ciegas.<br>D2. Rúbrica experta a ciegas. |
| **Condición de grupo** | Independiente (componente educativo) | Aula asignada al uso del chatbot como recurso de refuerzo o al refuerzo académico convencional. | — | Experimental / control. | Nominal | Registro de asignación. |
| **Rendimiento en cinemática** | Dependiente (componente educativo) | Logro en MRU, MRUV, caída libre, tiro parabólico y movimiento circular al final de la intervención. | D1. Conceptual.<br>D2. Procedimental (resolución de problemas). | Puntaje total del post-test (0–20).<br>Subpuntaje por dimensión. | Intervalo | Prueba de cinemática, forma de post-test (V de Aiken; KR-20). |
| **Rendimiento inicial** | Covariable | Logro en cinemática antes de la intervención. | — | Puntaje del pre-test (0–20). | Intervalo | Prueba de cinemática, forma de pre-test. |
| **Satisfacción con el chatbot** | Dependiente (componente educativo, solo grupo experimental) | Valoración que el estudiante del grupo experimental hace del chatbot al final de la intervención. | D1. Calidad de las respuestas.<br>D2. Facilidad de uso.<br>D3. Satisfacción general y disposición de uso. | Puntaje medio por dimensión (1–5).<br>Puntaje global (1–5) y su mediana. | Ordinal (Likert de 1 a 5) | Cuestionario tipo Likert (V de Aiken; alfa de Cronbach). |
| **Variables complementarias (sin hipótesis)** | Descriptivas | Aspectos del sistema y del uso que ayudan a interpretar los resultados. | Recuperación · seguridad · desempeño operativo · uso y percepción. | Recall@5 · abstención correcta ante preguntas fuera de alcance · latencia p50/p95 y costo por consulta · n.º de consultas, días activos, utilidad percibida, ganancia normalizada. | Razón / ordinal | Registros del sistema; encuesta; entrevista semiestructurada. |

**Notas.**
1. HE4 y HG se contrastan con el puntaje total del post-test. Las dimensiones conceptual y procedimental se reportan como análisis secundario, con los ítems de la prueba clasificados por dimensión.
2. Las dimensiones de la satisfacción son una propuesta: se confirmarán al construir el cuestionario y someterlo a juicio de expertos. HE3 se contrasta con el puntaje global.

### 3.1 Variables moderadoras y de control

| Variable | Indicadores | Fuente |
|---|---|---|
| Asistencia | % de asistencia | Registro de asistencia |
| Acceso tecnológico | Acceso a smartphone y datos | Encuesta inicial |
| Aula | Aula, docente y horario | Registro de asignación |

## 4. Metodología

| Aspecto | Descripción |
|---|---|
| **Enfoque** | Mixto, con predominio cuantitativo. |
| **Tipo** | Aplicada y tecnológica. |
| **Nivel** | Explicativo. |
| **Diseño** | Dos componentes secuenciales: (1) **componente técnico** experimental controlado y pareado: ambas configuraciones (con RAG / sin RAG) responden el mismo banco de preguntas; (2) **componente educativo** cuasi-experimental con pre-test, post-test y grupo de control no equivalente, con la configuración del sistema ya congelada. |
| **Población** | Estudiantes del programa preuniversitario de la Academia Ágora matriculados en física en el ciclo regular 2027-I. |
| **Muestra** | No probabilística y censal respecto de dos aulas (≈ 50 estudiantes por grupo). Componente técnico: las 120 preguntas de evaluación final del banco (108 respondibles y 12 fuera de alcance), que se usan una sola vez. |
| **Técnicas e instrumentos** | Prueba de cinemática (formas paralelas A y B), cuestionario de satisfacción tipo Likert, rúbrica de evaluación experta a ciegas, registros del sistema y entrevista semiestructurada (complementaria). |
| **Análisis** | McNemar (HE1, HE2); Wilcoxon de una muestra (HE3); ANCOVA con el pre-test como covariable (HE4 y HG); α = 0,05; intervalos de confianza y tamaños del efecto. |

## 5. Historial de cambios

| Fecha | Cambio | Motivo |
|---|---|---|
| Diciembre de 2026 | Objetivos e hipótesis reorientados a un diseño experimental: cada OE contrasta una manipulación o un valor de referencia. Se retiran como objetivos el diagnóstico (antiguo OE1) y el desarrollo del prototipo (antiguo OE2): el diagnóstico pasa a ser caracterización inicial y el desarrollo queda en el OG. La relación entre intensidad de uso y ganancia (antigua HE4, exploratoria) pasa a ser análisis complementario; la nueva HE4 contrasta el rendimiento frente al grupo de control. HE2 pasa de «tasa de afirmaciones no sustentadas» a «proporción de respuestas con al menos una afirmación no sustentada». La satisfacción se contrasta frente al punto neutro (3). | Observación del docente: los objetivos estaban alineados con una tesis de investigación descriptiva y no con una tesis experimental. |
| Noviembre de 2026 | Primera versión de la matriz, transcrita del proyecto de investigación (capítulos I–IV). | — |
