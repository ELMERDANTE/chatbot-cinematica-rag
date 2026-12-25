# experiments/

Ejecuciones registradas de la evaluación técnica.

| Carpeta | Contenido |
|---|---|
| [`variantes_datos/`](variantes_datos/README.md) | Variantes de datos con el buscador fijo: D0 (corpus v5.1), D1 (sin campos estructurados) y D2 (+ problemas reales de Ágora); CV + holdout, sensibilidad y verificación de cero leakage |
| [`arquitectura_busqueda/`](arquitectura_busqueda/README.md) | Otros algoritmos y arquitecturas del buscador: denso (embeddings de spaCy), híbrido BM25 + denso y BM25 + expansión supervisada; CV, CV anidada, holdout, sensibilidad del filtro anti-fuga y verificación de cero leakage |
| [`embeddings_contextuales/`](embeddings_contextuales/README.md) | Embeddings contextuales multilingües (e5 y MiniLM) solos y combinados con BM25 y con la expansión supervisada; se ejecuta en Google Colab con el notebook 07 |
| [`feature_engineering/`](feature_engineering/README.md) | Feature engineering y experimentos A/B del componente de recuperación: línea base BM25 y 3 variantes, validación cruzada + holdout, gráfico Recall@k vs k y verificación de cero leakage |
| [`importancia_variables/`](importancia_variables/README.md) | Importancia de los campos de la ficha en la búsqueda |
| [`optimizacion_hiperparametros/`](optimizacion_hiperparametros/README.md) | Ajuste del buscador BM25: 576 configuraciones con validación cruzada |
| [`chatbot_llama/`](chatbot_llama/README.md) | Llama 3.3 70B y 3.1 8B con RAG y sin RAG, en validación |
| [`modelos_pequenos/`](modelos_pequenos/README.md) | Modelos pequeños (Llama y Gemma) sin RAG y con 1, 2, 3 o 5 fichas, en desarrollo |
| [`razonamiento/`](razonamiento/README.md) | Resolver aparte, calcular con Python y votar cinco soluciones, en desarrollo |
| [`sin_alternativas/`](sin_alternativas/README.md) | Preguntas sin alternativas, en desarrollo |

Cada ejecución se guarda en `runs/<run_id>/` con:

- copia de la configuración usada y su hash (`config.yaml`);
- registro JSONL de todas las consultas (`log.jsonl`, según `evaluation/log_schema.json`);
- resumen de métricas (`metricas.json`).

Los runs de `feature_engineering/runs/` y `variantes_datos/runs/` se publican porque no contienen datos personales ni enunciados protegidos (las preguntas de libros se registran solo con su identificador). La carpeta `experiments/runs/` de nivel superior queda reservada para ejecuciones con el LLM y no se publica.

El conjunto de evaluación final se evalúa una sola vez, con la configuración congelada: tres ejecuciones seguidas sin cambios; la primera es la oficial y las otras dos miden la variación. Todavía no se ha ejecutado.
