# Chatbot educativo de cinemática basado en IA generativa y RAG

**Desarrollo y evaluación de un chatbot educativo basado en IA generativa y RAG para reforzar el aprendizaje de cinemática preuniversitaria en una academia de Chachapoyas**

| | |
|---|---|
| **Autor** | Elmer Dante Rojas Zuta |
| **Programa** | Maestría en Inteligencia Artificial — Universidad Nacional de Ingeniería (UNI) |
| **Curso** | Proyecto de Investigación II |
| **Docente** | Glen Dario Rodriguez Rafael |
| **Tipo de tesis** | LLM + RAG (Retrieval-Augmented Generation) |
| **Estado** | Datos preparados y analizados: corpus v5.1 (136 fichas), batería v4 (400 preguntas) análisis exploratorio ([EDA](results/eda/EDA_resumen.md)), buscador, tutor con Gemma 3 12B (versión 1.0-candidata.3) e interfaz web de demostración con texto y fotografía. Pendientes: evaluación final, piloto y estudio con estudiantes. |

---

## 1. Descripción

Este repositorio contiene el trabajo de tesis sobre un **tutor de cinemática con interfaz web, accesible desde el teléfono móvil,** que, antes de responder, recupera información de una base de conocimiento de cinemática (136 fichas; validación por expertos pendiente) y genera una respuesta pedagógica con **enfoque socrático**: guía al estudiante paso a paso en lugar de entregarle solo el resultado. Resuelve cada consulta cinco veces: si coinciden menos de cuatro soluciones, **deriva la consulta al docente**; si la pregunta no es de cinemática, **se abstiene**.

**Dominio:** cinemática preuniversitaria — MRU, MRUV, caída libre, tiro parabólico y movimiento circular.

El sistema es una herramienta de **refuerzo extracurricular**; no reemplaza al docente. No se entrena ningún modelo fundacional: se utiliza un LLM accesible por API, integrado con una arquitectura RAG.

## 2. Preguntas de investigación

- **Problema general:** ¿En qué medida el uso de un chatbot educativo basado en IA generativa y RAG, accesible desde dispositivos móviles mediante una interfaz web y con capacidad para recibir consultas textuales y visuales, mejora el rendimiento en cinemática de los estudiantes preuniversitarios, en comparación con el refuerzo académico convencional?
- **Pregunta técnica:** ¿En qué medida la recuperación de información (RAG) mejora la corrección y la fidelidad de las respuestas respecto del mismo LLM sin recuperación?

Problemas, objetivos e hipótesis completos, con su operacionalización: [`docs/matriz_consistencia.md`](docs/matriz_consistencia.md).

## 3. Arquitectura del sistema

![Esquema del tutor](docs/figuras/arquitectura_tutor_v1.png)

Una consulta recorre el siguiente flujo:

```
Consulta escrita o fotografía (interfaz web) → el estudiante confirma el texto
→ buscador: 3 fichas (BM25 con expansión + multilingual-e5-small)
→ Gemma 3 12B plantea 5 soluciones y Python calcula → voto
→ 4 o 5 votos: guía sin la respuesta final · menos de 4: deriva al docente · otro tema: se abstiene
→ registro de la consulta
```

## 4. Diseño experimental

La evaluación tiene dos componentes:

1. **Evaluación técnica (offline):** un banco controlado de 400 preguntas de cinemática, dividido en desarrollo (200), validación (80) y evaluación final (120, sellada). Se compara el sistema **con RAG** frente al **mismo LLM sin RAG** (línea base), y se comparan modelos de distinto costo.
2. **Estudio educativo:** dos grupos asignados por sorteo dentro de cada aula (tutor y refuerzo convencional), pre-test y post-test, analizado con ANCOVA. Piloto descriptivo desde la quincena de enero hasta fines de febrero de 2027; estudio principal de marzo a julio de 2027.

### Métricas principales

| Dimensión | Métrica principal | Métricas complementarias |
|---|---|---|
| Recuperación | Recall@k | Precision@k, MRR, tasa de recuperación fallida |
| Generación | Corrección | Fidelidad al contexto, afirmaciones no sustentadas, calidad socrática, abstención |
| Operación | — | Latencia p50/p95, tokens, costo por consulta, disponibilidad |

### Principios de reproducibilidad

- La configuración del tutor está en un solo lugar, la clase `ConfigTutor` de `src/rag/tutor.py`, y se identifica por su hash.
- El corpus, el índice, los embeddings y la plantilla del prompt se versionan.
- Cada consulta genera un registro trazable (`evaluation/log_schema.json`).
- El conjunto de evaluación final se usa en **una sola evaluación**, con la configuración congelada de antemano: tres ejecuciones seguidas sin cambios; la primera es la oficial y las otras dos miden la variación. Prevista para la primera quincena de febrero de 2027.
- Los LLM no garantizan respuestas idénticas entre ejecuciones: se reproduce la **configuración** y la variabilidad se mide repitiendo un subconjunto fijo de preguntas.

## 5. Análisis exploratorio de datos (EDA)

Antes de experimentar se verificó que el material con el que **se construye** el chatbot (corpus) y el material con el que **se le evalúa** (batería) sean adecuados. Informe: [`results/eda/EDA_resumen.md`](results/eda/EDA_resumen.md) · Notebook: [`notebooks/01_eda.ipynb`](notebooks/01_eda.ipynb).

| Resultado | Valor |
|---|---|
| Fichas del corpus | 136 (55–146 palabras; una ficha = un fragmento del RAG) |
| Preguntas de la batería | 400 = 5 subtemas × (18 teoría + 54 práctica + 8 no respondibles) |
| Material real en la batería | 70 % (230 de la academia Ágora; toda la práctica es original) |
| Partición desarrollo / validación / evaluación final | 200 / 80 / 120, exacta en cada subtema y estrato |
| Banco de origen | 890 preguntas revisadas → 694 verificadas → 280 seleccionadas |
| Filtración batería → corpus | Ninguna pregunta copiada |

![Origen de las preguntas](results/eda/figuras/03_bateria_origen.png)

## 6. Feature engineering y experimentos A/B de recuperación

Se comparó una línea base y 3 variantes del buscador, **un cambio por vez**, sin usar el LLM (costo de API = 0). Métrica principal: **Recall@5**. Informe completo: [`experiments/feature_engineering/README.md`](experiments/feature_engineering/README.md).

| Variante (holdout de validación, 72 preguntas) | Recall@5 | Δ vs línea base (p) | MRR@10 | Acierto de subtema@1 | Consulta (ms) |
|---|---|---|---|---|---|
| Línea base: BM25 | 0,377 | — | 0,285 | 0,71 | 0,8 |
| **V1: + palabras vacías y raíces (adoptada)** | **0,444** | +0,067 (0,10) | 0,314 | 0,69 | 0,4 |
| V2: V1 + híbrido BM25 + LSA | 0,417 | +0,039 (0,29) | 0,319 | 0,74 | 2,1 |
| V3: V1 + enrutador de subtema (retirado después) | 0,470 | +0,093 (0,03) | 0,376 | 0,93 | 1,2 |

![Recall@k vs k](experiments/feature_engineering/resultados/recall_vs_k.png)

- **Validación:** validación cruzada de 5 particiones en desarrollo (estratificada por subtema y agrupada por familia) más holdout de validación. La evaluación final sigue sellada.
- **Cero leakage verificado:** [`verificar_fugas.py`](experiments/feature_engineering/verificar_fugas.py).
- **Hallazgo:** lo que falta es la ficha precisa dentro del subtema, sobre todo en práctica. Eso se abordó cambiando los datos (sección 7).
- **Actualización:** siguiendo la observación de la docente, en el sprint siguiente **se retiró el enrutador de subtema**. Frente a V1 su aporte no es significativo (+0,025, p = 0,26) y agrega un modelo entrenado aparte. El buscador adoptado es **V1**.

## 7. Variantes de datos (informe de sprint)

Con el buscador fijo (V1, sin enrutador), se comparó el corpus original con dos variantes **de los mismos datos**: las mismas 136 fichas, cambiando solo el texto que se indexa. Informe de sprint: [`docs/informe_sprint.md`](docs/informe_sprint.md) · detalle: [`experiments/variantes_datos/`](experiments/variantes_datos/README.md) · notebook: [`notebooks/03_variantes_datos.ipynb`](notebooks/03_variantes_datos.ipynb).

| Variante (holdout de validación, 72 preguntas) | Recall@5 | Δ vs D0 (p) | Recall@5 en práctica |
|---|---|---|---|
| **D0 · corpus v5.1 (baseline, se mantiene)** | **0,444** | — | 0,30 |
| D1 · sin campos estructurados | 0,451 | +0,007 (0,92) | 0,33 |
| D2 · + enunciados de los ejemplos del propio corpus (filtro anti-fuga) | 0,486 | +0,042 (0,21) | 0,35 |

![Recall@k vs k — variantes de datos](experiments/variantes_datos/resultados/recall_vs_k.png)

- **Decisión:** se mantiene **D0 con el buscador V1**, porque ninguna variante construida con los mismos datos lo supera de forma significativa.
- **Lección:** mejorar la búsqueda en problemas de práctica requiere datos nuevos.
- **Ampliación con problemas de la reserva de Ágora:** se trata aparte, como candidata para el corpus v6, porque mete información nueva y no es una variante comparable.

## 8. Importancia de variables

Detalle: [`experiments/importancia_variables/`](experiments/importancia_variables/README.md) · notebook: [`notebooks/04_importancia_variables.ipynb`](notebooks/04_importancia_variables.ipynb) · matriz de consistencia: [`docs/matriz_consistencia.md`](docs/matriz_consistencia.md).

Se analizó la configuración vigente (buscador V1 + corpus v5.1) desde dos lados:

- **Variables de los datos** (ablación de los campos de la ficha):
  - el **contenido** es decisivo: sin él, el Recall@5 cae de 0,44 a 0,29;
  - el **enunciado de las fichas de ejemplo** estorba: ocupa en promedio 2,4 de los 5 lugares, y sin él el Recall@5 sube a 0,51.
- **Variables de las preguntas** (modelo explicativo del fallo, AUC ≈ 0,85):
  - lo que más explica el fallo es el **poco vocabulario compartido** con la ficha correcta: 82 % de fallo en el tercil bajo frente al 12 % en el alto;
  - después, la **cantidad de números** del enunciado.

![Importancia de los campos](experiments/importancia_variables/resultados/importancia_campos.png)

## 9. Optimización de hiperparámetros

Detalle: [`experiments/optimizacion_hiperparametros/`](experiments/optimizacion_hiperparametros/README.md) · notebook de todo el sprint: [`notebooks/05_optimizacion_hiperparametros.ipynb`](notebooks/05_optimizacion_hiperparametros.ipynb).

**Búsqueda:** rejilla de 576 configuraciones (preprocesamiento, k1, b, peso del título y papel de las fichas de ejemplo en el índice), elegida con la CV de 5 particiones en desarrollo, con CV anidada y una sola comparación en validación.

| Candidata (holdout de validación, 72 preguntas) | Recall@5 | Δ vs vigente (p) | Fallo@5 |
|---|---|---|---|
| Vigente (k1 1,5 · b 0,75) | 0,444 | — | 49 % |
| Solo BM25 optimizado (k1 3,0 · b 0 · título ×3) | 0,477 | +0,032 (0,26) | 44 % |
| **Optimizada (k1 4,0 · b 0,1 · título ×2 · ejemplos sin enunciado)** | **0,581** | **+0,137 (< 0,001)** | **33 %** |

- **Configuración adoptada:** la optimizada. La CV anidada confirma la mejora sin optimismo (0,465 → 0,554, en 5 de 5 particiones).
- **Origen de la ganancia:** casi toda viene de indexar las fichas de ejemplo sin su enunciado.
- **Cautela:** la clave no marca esas fichas como esperadas, así que la decisión es provisional hasta el experimento de generación.

![Recall@k vs k — optimización](experiments/optimizacion_hiperparametros/resultados/recall_vs_k.png)

## 10. Otros algoritmos y arquitecturas del buscador

Detalle: [`experiments/arquitectura_busqueda/`](experiments/arquitectura_busqueda/README.md) · notebook: [`notebooks/06_arquitectura_busqueda.ipynb`](notebooks/06_arquitectura_busqueda.ipynb).

| Candidata (holdout de validación, 72 preguntas) | Recall@5 | Δ vs BM25 optimizado (p) | Fallo@5 |
|---|---|---|---|
| BM25 optimizado (referencia) | 0,581 | — | 33 % |
| Denso: embeddings de palabras en español (spaCy) | 0,241 | −0,340 (< 0,001) | 71 % |
| Híbrido: 0,9·BM25 + 0,1·denso | 0,574 | −0,007 (0,78) | 33 % |
| BM25 + expansión supervisada con preguntas de entrenamiento (Jaccard ≤ 0,45) | 0,706 | +0,125 (< 0,001) | 18 % |

CV anidada en desarrollo: BM25 optimizado 0,568 · denso 0,248 · híbrido 0,562 · expansión 0,633 (supera a BM25 en 5 de 5 particiones). Con el filtro de Jaccard ≤ 0,35, la diferencia de la expansión en validación es +0,014 (p = 0,82).

![Comparación en validación](experiments/arquitectura_busqueda/resultados/comparacion_validacion.png)

## 11. Embeddings contextuales

Detalle: [`experiments/embeddings_contextuales/`](experiments/embeddings_contextuales/README.md) · notebook (Google Colab): [`notebooks/07_embeddings_contextuales.ipynb`](notebooks/07_embeddings_contextuales.ipynb).

| Candidata (holdout de validación, 72 preguntas) | Recall@5 | Δ vs BM25 optimizado (p) | Fallo@5 |
|---|---|---|---|
| BM25 optimizado (referencia) | 0,581 | — | 33 % |
| e5 solo (`multilingual-e5-small`) | 0,440 | −0,141 (0,003) | 46 % |
| Híbrido BM25 + e5 | 0,581 | 0,000 (1,00) | 32 % |
| BM25 + expansión | 0,727 | +0,146 (0,007) | 15 % |
| **Expansión + e5** | **0,755** | **+0,174 (< 0,001)** | **12,5 %** |

CV anidada en desarrollo: expansión 0,603 · expansión + e5 0,676 (supera a la expansión en 5 de 5 particiones). Configuración adoptada de forma provisional para el experimento con Llama: expansión + e5-small.

## 12. Chatbot completo con Llama (con RAG frente a sin RAG)

Detalle: [`experiments/chatbot_llama/`](experiments/chatbot_llama/README.md) · notebook (Google Colab): [`notebooks/08_chatbot_llama.ipynb`](notebooks/08_chatbot_llama.ipynb) · código del chatbot: [`src/rag/chatbot.py`](src/rag/chatbot.py).

Flujo: consulta → buscador adoptado (BM25 + expansión supervisada + `multilingual-e5-small`, α = 0,7, k = 5) → plantilla [`prompts/tutor_v0.2.txt`](prompts/tutor_v0.2.txt) → Llama vía OpenRouter. Diseño 2 × 2 pareado sobre las 80 preguntas de validación: con/sin RAG × Llama 3.3 70B / Llama 3.1 8B. Medidas: exactitud (alternativa interna frente a la clave), abstención correcta e indebida, formato, fuentes válidas, tokens, latencia y costo; McNemar exacto e IC 95 % bootstrap.

| Validación (72 respondibles + 8 fuera de alcance), plantilla v0.3 | Exactitud [IC 95 %] | Abstención correcta | US$ / 1000 consultas |
|---|---|---|---|
| Llama 3.3 70B con RAG | 0,847 [0,764; 0,931] | 7 de 8 | 1,09 |
| Llama 3.3 70B sin RAG | 0,875 [0,806; 0,944] | 2 de 8 | 0,52 |
| Llama 3.1 8B con RAG | 0,542 [0,431; 0,653] | 3 de 8 | 0,09 |
| Llama 3.1 8B sin RAG | 0,542 [0,431; 0,667] | 2 de 8 | 0,06 |

70B, con RAG − sin RAG: −0,028 [−0,111; +0,042], McNemar p = 0,73. Historia de las corridas (v0.2 → v0.3) y tablas completas en el README del experimento. Pendiente: rúbrica experta a ciegas.

## 13. Modelos pequeños y dosis de contexto

Detalle: [`experiments/modelos_pequenos/`](experiments/modelos_pequenos/README.md) · notebook (Google Colab, GPU T4): [`notebooks/09_modelos_pequenos.ipynb`](notebooks/09_modelos_pequenos.ipynb).

¿Con qué modelo pequeño —ejecutable en un equipo propio— y con cuántas fichas mejora el RAG? Llama 3.1 8B, Llama 3.2 3B, Gemma 3 12B y Gemma 3 4B (Qwen3 8B fue retirado de OpenRouter), sin RAG y con 1, 2, 3 o 5 fichas, sobre las 200 preguntas de desarrollo en 5 pliegues (índice de expansión construido sin las preguntas de cada pliegue; k elegido por validación cruzada anidada). Prueba de velocidad en equipo propio con Ollama (GPU y CPU).

| Modelo | Sin RAG | RAG (k elegido) | p (McNemar) |
|---|---|---|---|
| Gemma 3 4B | 0,428 | 0,556 | 0,004 |
| Gemma 3 12B | 0,739 | 0,767 | 0,442 |
| Llama 3.1 8B | 0,517 | 0,528 | 0,899 |
| Llama 3.2 3B | 0,328 | 0,328 | 1,000 |

Equipo propio (Gemma 3 4B, k = 3): latencia p50 6,9 s con GPU T4 y 193 s solo con CPU de 2 núcleos.

## 14. Razonamiento: resolver aparte, calcular con Python y votar

Detalle: [`experiments/razonamiento/`](experiments/razonamiento/README.md) · notebook (Google Colab): [`notebooks/10_razonamiento.ipynb`](notebooks/10_razonamiento.ipynb).

En el sprint anterior el RAG ayudó en teoría pero casi nada en práctica: el límite era el cálculo. Se comparan cuatro formas de resolver, todas con RAG y 3 fichas, en Gemma 3 4B y 12B y Llama 3.1 8B y 3.3 70B: el tutor v0.4 (referencia), resolver en una llamada aparte, resolver con los cálculos en Python (ejecutados y comparados con las alternativas) y el voto de 5 soluciones, cuyo acuerdo sirve para derivar al docente cuando el tutor duda. 200 preguntas de desarrollo, mismos pliegues.

| Modelo | base | resolver | resolver_py | voto_py | p de Holm (voto_py − base) |
|---|---|---|---|---|---|
| Gemma 3 12B | 0,706 | 0,800 | 0,817 | 0,839 | 0,002 |
| Llama 3.3 70B | 0,794 | 0,800 | 0,856 | 0,861 | 0,536 |
| Llama 3.1 8B | 0,544 | 0,506 | 0,528 | 0,689 | 0,006 |
| Gemma 3 4B | 0,550 | 0,589 | 0,522 | 0,556 | 1,000 |

## 15. Tutor, preguntas sin alternativas e interfaz web

- **Tutor:** [`src/rag/tutor.py`](src/rag/tutor.py) · notebook: [`notebooks/11_tutor.ipynb`](notebooks/11_tutor.ipynb) · decisiones de diseño: [`docs/bitacora_decisiones.md`](docs/bitacora_decisiones.md).
- **Preguntas sin alternativas:** [`experiments/sin_alternativas/`](experiments/sin_alternativas/README.md) · notebook: [`notebooks/12_sin_alternativas.ipynb`](notebooks/12_sin_alternativas.ipynb).
- **Interfaz web de demostración (texto y fotografía):** [`app/`](app/README.md) · notebook (Google Colab): [`notebooks/13_prototipo_web.ipynb`](notebooks/13_prototipo_web.ipynb).

| Umbral de votos, Gemma 3 12B (desarrollo, 180 respondibles) | Responde | Exactitud al responder | Errores por cada 100 |
|---|---|---|---|
| Sin umbral | 100 % | 83,9 % | 16,1 |
| 3 de 5 | 92,2 % | 86,8 % | 12,2 |
| **4 de 5 (adoptado)** | **81,1 %** | **91,8 %** | **6,7** |
| 5 de 5 | 66,1 % | 95,0 % | 3,3 |

| Mismas 119 preguntas de cálculo (desarrollo) | Exactitud | Responde (4 o más votos) | Errores entregados |
|---|---|---|---|
| Con alternativas | 81,5 % | 77,3 % | 9 |
| Sin alternativas | 63,0 % | 63,9 % | 9 |

Son resultados de desarrollo, no de la evaluación final. La interfaz web es una demostración: el enlace cambia en cada sesión de Colab y todavía no se ha usado con estudiantes.

## 16. Estructura del repositorio

```
chatbot-cinematica-rag/
├── README.md               ← este archivo
├── .gitignore              ← excluye datos sensibles, credenciales y resultados pesados
├── .env.example            ← plantilla de variables de entorno (sin claves reales)
├── requirements.txt        ← dependencias previstas (preliminar)
├── app/                    ← interfaz web de demostración (Gradio)
├── docs/                   ← documentación de la tesis (informe_sprint.md, matriz_consistencia.md, bitacora_decisiones.md)
│   ├── entregables/        ← entregables del curso (diseño del flujo experimental)
│   └── figuras/            ← diagramas: arquitectura, flujo experimental, modelo conceptual
├── config/                 ← plantilla inicial del diseño (histórica); la configuración vigente está en src/rag/tutor.py
├── data/                   ← datos publicados (ver data/README.md)
│   ├── corpus/             ← corpus v5.1: 136 fichas (síntesis elaboradas con asistencia de IA y revisadas por el autor) + manifiesto; variantes/: datos de las variantes y de la ampliación candidata a v6
│   ├── bateria/            ← batería v4: versión pública, metadatos y registro de verificación
│   └── eda/                ← inventario de fuentes revisadas
├── prompts/                ← plantillas versionadas del prompt pedagógico
├── src/                    ← código fuente (rag/: recuperación, enrutador, métricas, búsqueda densa, expansión, chatbot, tutor y lectura de fotos)
├── evaluation/             ← protocolo, métricas y esquema de registro
├── experiments/            ← ejecuciones registradas (feature_engineering/, variantes_datos/, importancia_variables/, optimizacion_hiperparametros/, arquitectura_busqueda/, embeddings_contextuales/, chatbot_llama/, modelos_pequenos/, razonamiento/, sin_alternativas/)
├── notebooks/              ← análisis ejecutados: 01_eda, 02_feature_engineering, 03_variantes_datos, 04_importancia_variables, 05_optimizacion_hiperparametros, 06_arquitectura_busqueda, 07_embeddings_contextuales, 08_chatbot_llama, 09_modelos_pequenos, 10_razonamiento, 11_tutor, 12_sin_alternativas, 13_prototipo_web
└── results/                ← resultados agregados (eda/: informe, figuras y tablas)
```

Cada carpeta contiene su propio `README.md` con su propósito y su contenido previsto.

## 17. Política de datos y ética

- **Este repositorio no contiene datos personales de estudiantes.** Los registros de interacción se anonimizan y se almacenan fuera del repositorio.
- **El corpus se publica completo:** son síntesis elaboradas con asistencia de IA y revisadas por el autor, que citan sus fuentes (Lumbreras y Giancoli). Los ejemplos resueltos provienen de problemas resueltos de esos libros.
- **La batería se publica para que pueda verificarse:** las preguntas de la academia Ágora y las generadas, con su texto completo; las tomadas de libros con derechos de autor, con su referencia exacta, su clave y su solución, pero sin el enunciado. Cada pregunta tiene su fuente y su estado de verificación, y cada modificación tiene su motivo registrado.
- **Versión congelada:** como la batería es pública, los resultados se reportan sobre la versión congelada e identificada por su hash (ver `data/bateria/README.md`).
- **Escaneos:** los escaneos de libros no se publican.
- Las claves de API se gestionan con variables de entorno (`.env`), nunca en el código.
- El tratamiento de datos se ajusta a la Ley N.° 29733, Ley de Protección de Datos Personales (Perú).

## 18. Hoja de ruta

- [x] Proyecto de investigación (capítulos I–IV)
- [x] Diseño reproducible del flujo experimental
- [x] Estructura del repositorio
- [x] Construcción de la base de conocimiento (corpus v5.1, 136 fichas) — validación por expertos pendiente
- [x] Construcción del banco de 400 preguntas y su partición (batería v4)
- [x] Análisis exploratorio de datos (EDA)
- [x] Feature engineering y experimentos A/B de recuperación
- [x] Variantes de datos con el mismo corpus (informe de sprint, versión corregida)
- [x] Importancia de variables del buscador y matriz de consistencia
- [x] Experimento de generación: LLM solo vs LLM + RAG (validación y desarrollo)
- [x] Optimización de hiperparámetros del buscador
- [x] Otros algoritmos y arquitecturas del buscador (denso, híbrido y expansión supervisada)
- [x] Embeddings contextuales (e5) y combinación con la expansión supervisada
- [ ] Corpus v6: fichas nuevas, ejemplos resueltos y problemas de la academia
- [x] Tutor con voto de cinco soluciones, cálculo en Python y derivación al docente
- [x] Interfaz web de demostración, con texto y fotografía
- [ ] Enlace fijo, código por estudiante y prueba con fotografías — antes del piloto
- [ ] Evaluación final con las 120 preguntas reservadas — primera quincena de febrero de 2027
- [ ] Validación de instrumentos (pre-test, post-test, cuestionario y rúbrica)
- [ ] Piloto descriptivo con 30 estudiantes — quincena de enero a fines de febrero de 2027
- [ ] Estudio principal — marzo a julio de 2027
- [ ] Análisis de resultados y tesis

## 19. Cómo citar

> Rojas Zuta, E. D. (2026). *Desarrollo y evaluación de un chatbot educativo basado en IA generativa y RAG para reforzar el aprendizaje de cinemática preuniversitaria en una academia de Chachapoyas* [Proyecto de tesis de maestría]. Universidad Nacional de Ingeniería.
