# notebooks/

| Notebook | Estado | Contenido |
|---|---|---|
| [`01_eda.ipynb`](01_eda.ipynb) | ✅ Ejecutado | Análisis exploratorio del corpus v5.1 y de la batería v4: composición, longitudes, origen, partición, posición de la clave, valor de g, cobertura del corpus, control de filtración y embudo de fuentes. |
| [`02_feature_engineering.ipynb`](02_feature_engineering.ipynb) | ✅ Ejecutado | Feature engineering del buscador (normalización, palabras vacías, raíces), variantes B0–V3 con un ejemplo real, Recall@k, validación cruzada de 5 particiones, holdout de validación con IC y p, gráfico Recall@k vs k y verificación de cero leakage. |
| [`03_variantes_datos.ipynb`](03_variantes_datos.ipynb) | ✅ Ejecutado | Variantes de datos con el buscador fijo V1 (sin enrutador): cómo cambia cada ficha, ejemplo real, holdout con IC y p, Recall@k vs k, validación cruzada, D2 construida solo con datos del corpus, sensibilidad al filtro anti-fuga, prueba adicional del enrutador retirado y verificación de cero leakage. |
| [`04_importancia_variables.ipynb`](04_importancia_variables.ipynb) | ✅ Ejecutado | Importancia de variables del buscador: ablación de los campos de la ficha (CV + holdout con IC y p) y modelo explicativo del fallo (regresión logística y bosque aleatorio, AUC con CV agrupada, importancia por permutación en validación). |
| [`05_optimizacion_hiperparametros.ipynb`](05_optimizacion_hiperparametros.ipynb) | ✅ Ejecutado | Avance del sprint de punta a punta hasta la optimización de hiperparámetros: datos y partición, preprocesamiento, modelo base, rejilla de 576 configuraciones con CV de 5 particiones, CV anidada, importancia de los hiperparámetros, comparación final en validación con IC y p, y verificación de cero leakage. |
| [`06_arquitectura_busqueda.ipynb`](06_arquitectura_busqueda.ipynb) | ✅ Ejecutado | Otros algoritmos y arquitecturas del buscador: denso, híbrido y expansión supervisada; ejemplo real de una pregunta que pasa de fallo a acierto, CV en desarrollo, CV anidada, holdout con IC y p, Recall@k vs k, subgrupos, sensibilidad del filtro anti-fuga y verificación de cero leakage. |
| [`07_embeddings_contextuales.ipynb`](07_embeddings_contextuales.ipynb) | ✅ Ejecutado en Google Colab | Embeddings contextuales multilingües (e5 y MiniLM) solos y combinados con BM25 y con la expansión supervisada: CV en desarrollo, CV anidada, holdout con IC y p, Recall@k vs k y verificación de cero leakage. |
| [`08_chatbot_llama.ipynb`](08_chatbot_llama.ipynb) | ✅ Ejecutado en Google Colab (requiere clave de OpenRouter en Secrets) | Chatbot completo con Llama 3.3 70B y 3.1 8B, con RAG frente a sin RAG en validación: exactitud, abstención, costo y latencia, McNemar, hoja de revisión a ciegas y verificación de cero leakage. |
| [`09_modelos_pequenos.ipynb`](09_modelos_pequenos.ipynb) | ✅ Ejecutado en Google Colab con GPU T4 (requiere clave de OpenRouter en Secrets) | Modelos pequeños (Llama 8B y 3B, Gemma 12B y 4B) sin RAG y con 1, 2, 3 o 5 fichas en desarrollo con validación cruzada; prueba de velocidad en equipo propio con Ollama (GPU y CPU); verificación de cero leakage. |
| [`10_razonamiento.ipynb`](10_razonamiento.ipynb) | ✅ Ejecutado en Google Colab, sin GPU (requiere clave de OpenRouter en Secrets) | Resolver aparte, calcular con Python y votar 5 soluciones (Gemma 4B y 12B, Llama 8B y 70B, k = 3) en desarrollo; responder solo con acuerdo suficiente; segunda etapa del mensaje al estudiante; verificación de cero leakage. |
| [`11_tutor.ipynb`](11_tutor.ipynb) | Se publica sin salidas (Google Colab) | Tutor completo: buscar, resolver cinco veces, votar, decidir y redactar la guía. |
| [`12_sin_alternativas.ipynb`](12_sin_alternativas.ipynb) | Se publica sin salidas (Google Colab); resultados en [`experiments/sin_alternativas/`](../experiments/sin_alternativas/README.md) | Tutor con 119 preguntas de desarrollo sin alternativas. |
| [`13_prototipo_web.ipynb`](13_prototipo_web.ipynb) | Se publica sin salidas (Google Colab) | Interfaz web de demostración, con texto y fotografía. |
| Diagnóstico inicial | Previsto | Subtemas con menor rendimiento. |
| Métricas de la evaluación técnica | Previsto | Recall@k, MRR, corrección, fidelidad y abstención. |
| Estudio educativo | Previsto | ANCOVA y tamaño del efecto. |
| Encuesta | Previsto | Alfa de Cronbach y descriptivos por dimensión. |

Ningún cuaderno contiene datos personales de estudiantes. Para reproducirlos:

```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute notebooks/01_eda.ipynb
jupyter nbconvert --to notebook --execute notebooks/02_feature_engineering.ipynb
jupyter nbconvert --to notebook --execute notebooks/03_variantes_datos.ipynb
jupyter nbconvert --to notebook --execute notebooks/04_importancia_variables.ipynb
jupyter nbconvert --to notebook --execute notebooks/05_optimizacion_hiperparametros.ipynb
jupyter nbconvert --to notebook --execute notebooks/06_arquitectura_busqueda.ipynb
```
