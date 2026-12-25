# src/

Código fuente del tutor. Versión de la demostración: `1.0-candidata.3`.

**Scripts disponibles**

| Archivo | Función |
|---|---|
| `eda_utils.py` | Carga de datos públicos, estilo de gráficos y utilidades del EDA (`notebooks/01_eda.ipynb`). |
| `rag/preprocesamiento.py` | Normalización, palabras vacías y raíces (Snowball): el *feature set* textual del buscador. |
| `rag/recuperacion.py` | Buscador BM25, híbrido BM25 + LSA y combinación con el enrutador; el índice se ajusta solo con el corpus. |
| `rag/enrutador.py` | Clasificador de subtema (TF-IDF + regresión logística), entrenado solo con datos de entrenamiento. |
| `rag/metricas.py` | Recall@k, Precision@k, MRR, nDCG, IC bootstrap y diferencias pareadas. |
| `preparar_expansion.py` | Construye la variante de datos D2: agrega a cada ficha problemas reales de la reserva de Ágora (no están en la batería), con filtro de parecido Jaccard ≤ 0,45. |
| `preparar_datos_publicos.py` | Genera los archivos públicos de `data/` a partir de los archivos de trabajo privados: corpus completo, batería sin textos protegidos, metadatos, registro de verificación e inventario. |
| `preparar_ejemplos_d2.py` | Prepara los ejemplos de la variante de datos D2. |
| `rag/denso.py` | Búsqueda por significado con vectores (embeddings). |
| `rag/expansion.py` | Expansión supervisada: agrega a cada ficha, solo para la búsqueda, preguntas de desarrollo. |
| `rag/chatbot.py` | Recuperador combinado, plantillas de prompt y conexión con los modelos de lenguaje. |
| `rag/calculo.py` | Ejecuta en un proceso aparte el código Python que escribe el modelo y compara el resultado con las alternativas. |
| `rag/tutor.py` | Tutor completo: buscar, resolver cinco veces, votar, decidir y redactar la guía. Contiene la configuración vigente (`ConfigTutor`). |
| `rag/foto.py` | Transcripción de ejercicios fotografiados, que el estudiante confirma antes de consultar. |
| `rag/simulacion.py` | Conversaciones de prueba con un estudiante simulado. |

La interfaz web está en [`app/`](../app/README.md).

**Previsto antes del piloto:** control de acceso con código por participante y almacenamiento seguro del registro de consultas.
