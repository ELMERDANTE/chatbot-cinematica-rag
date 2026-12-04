# Sprint final: chatbot completo con Llama (con RAG frente a sin RAG)

Notebook (Google Colab): [`notebooks/08_chatbot_llama.ipynb`](../../notebooks/08_chatbot_llama.ipynb) · código del chatbot: [`src/rag/chatbot.py`](../../src/rag/chatbot.py).

## Flujo del chatbot

```
consulta del estudiante
  → buscador adoptado: 0,7·minmax(BM25 + expansión supervisada) + 0,3·minmax(multilingual-e5-small)
  → 5 fichas originales como CONTEXTO
  → plantilla prompts/tutor_v0.2.txt (tutor socrático, respuesta en JSON)
  → Llama (API compatible con OpenAI, vía OpenRouter)
  → mensaje al estudiante + fuentes citadas
```

La condición sin RAG usa el mismo modelo y la plantilla `prompts/tutor_v0.2_sin_rag.txt` (sin el bloque CONTEXTO ni la regla 1). La versión 0.2 solo agrega, respecto de la 0.1, el campo interno `alternativa` para calificar automáticamente.

## Diseño

| Factor | Niveles |
|---|---|
| Condición | con RAG / sin RAG |
| Modelo | `meta-llama/llama-3.3-70b-instruct` (principal) / `meta-llama/llama-3.1-8b-instruct` (barato) |
| Preguntas | partición de validación: 72 respondibles de alternativas + 8 fuera de alcance (mismas en las 4 celdas) |

Temperatura 0, máximo 2000 tokens de salida (en el piloto, 900 cortó 3 de 24 respuestas), salida en JSON. La evaluación final no se usa. Las preguntas de desarrollo no sirven para medir aquí porque están dentro del índice (expansión supervisada).

## Medidas

| Medida | Definición |
|---|---|
| Exactitud | alternativa interna = clave, sobre las 72 respondibles (abstenerse cuenta como no correcta) |
| Abstención correcta | se abstiene en una de las 8 preguntas fuera de alcance |
| Abstención indebida | se abstiene en una pregunta respondible |
| Formato | JSON válido con los campos de la plantilla |
| Fuentes válidas | todas las fuentes citadas estaban en el contexto entregado (solo con RAG) |
| Operación | tokens de entrada y salida, latencia p50 y p95, costo por consulta y por 1000 consultas |

Comparaciones pareadas sobre las mismas preguntas: diferencia de exactitud con IC 95 % bootstrap y prueba exacta de McNemar (con RAG − sin RAG en cada modelo; 70B − 8B en cada condición). La rúbrica experta (afirmaciones no sustentadas y calidad socrática) se aplica a ciegas con `privado/hoja_revision_ciega.csv`: 30 preguntas del modelo principal, cada una con sus dos respuestas en orden al azar; la correspondencia está en `privado/clave_revision.csv`.

## Archivos

| Archivo | Contenido |
|---|---|
| `ejecutar.py` | corrida principal, piloto (`--piloto n`), cuestionario del docente (`--docente archivo.csv`) y prueba sin API (`--simulado`) |
| `graficar.py` | `exactitud_rag.png`, `costo_vs_exactitud.png` |
| `verificar_fugas.py` | solo validación, evaluación final intacta, sin textos protegidos fuera de `privado/`, expansión filtrada y sin claves de API |
| `resultados/` | `tabla_principal.csv`, `comparaciones.csv`, `exactitud_segun_recuperacion.csv`, `por_consulta_*.csv`, `resumen.json`, `verificacion_fugas.json` |
| `runs/` | `config.yaml` y `log.jsonl` por modelo y condición (esquema de `evaluation/log_schema.json`; sin textos protegidos) |
| `privado/` | respuestas completas y hojas de revisión. **No se sube a GitHub** |

## Resultados

Pendientes de la ejecución en Colab.

## Interpretación

(Redacción del autor.)
