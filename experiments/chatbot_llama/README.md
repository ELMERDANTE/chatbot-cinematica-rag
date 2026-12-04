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

La condición sin RAG usa el mismo modelo y la plantilla `_sin_rag` de la misma versión (sin el bloque CONTEXTO ni la regla 1). La versión vigente es v0.3 (`prompts/tutor_v0.3.txt`).

### Versiones de la plantilla

| Versión | Cambio | Motivo |
|---|---|---|
| v0.2 | agrega el campo interno `alternativa` a v0.1 | calificar automáticamente |
| v0.3 | la regla «no des el valor final» se aplica solo al mensaje al estudiante; la solución interna debe ser completa | en la primera corrida de validación (v0.2), con RAG el modelo detenía su solución interna antes de calcular y elegía la alternativa sin resolver |

Cada versión guarda sus resultados en su propia carpeta (`resultados/v0.2/`, `resultados/v0.3/`, …); ninguna corrida se borra. El cambio de v0.2 a v0.3 se comprobó primero en 30 preguntas de desarrollo (excluidas del índice de expansión), no en validación.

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

Comparaciones pareadas sobre las mismas preguntas: diferencia de exactitud con IC 95 % bootstrap y prueba exacta de McNemar (con RAG − sin RAG en cada modelo; 70B − 8B en cada condición). La rúbrica experta (afirmaciones no sustentadas y calidad socrática) se aplica a ciegas con `privado/<versión>/hoja_revision_ciega.csv`: 30 preguntas del modelo principal, cada una con sus dos respuestas en orden al azar; la correspondencia está en `privado/<versión>/clave_revision.csv`.

## Archivos

| Archivo | Contenido |
|---|---|
| `ejecutar.py` | corrida principal, piloto (`--piloto n`), cuestionario del docente (`--docente archivo.csv`) y prueba sin API (`--simulado`) |
| `graficar.py` | `exactitud_rag.png`, `costo_vs_exactitud.png` |
| `verificar_fugas.py` | solo validación, evaluación final intacta, sin textos protegidos fuera de `privado/`, expansión filtrada y sin claves de API |
| `resultados/<versión>/` | `tabla_principal.csv`, `comparaciones.csv`, `exactitud_segun_recuperacion.csv`, `por_consulta_*.csv`, `resumen.json`, `verificacion_fugas.json` |
| `runs/<versión>/` | `config.yaml` y `log.jsonl` por modelo y condición (esquema de `evaluation/log_schema.json`; sin textos protegidos) |
| `privado/` | respuestas completas y hojas de revisión, por versión. **No se sube a GitHub** |

## Resultados

### Historia de las corridas

| Corrida | Datos | Llama 70B con RAG | Llama 70B sin RAG | Hallazgo |
|---|---|---|---|---|
| 1 · plantilla v0.2, lector original | validación (72) | 0,667 | 0,792 | con RAG el modelo detenía la solución interna antes de calcular; el lector perdía las respuestas con valores entre corchetes (`["B"]`) |
| 1 recalificada · v0.2, lector corregido (sin nuevas llamadas) | validación (72) | 0,708 | 0,792 | el lector explica 3 de las 9 preguntas de diferencia; el resto, la plantilla |
| Comprobación v0.2 frente a v0.3, lector corregido | desarrollo (30, excluidas del índice) | 0,800 → 0,867 | 0,867 → 0,867 | la brecha desaparece con v0.3 |
| 2 · plantilla v0.3, lector corregido (**vigente**) | validación (72) | **0,847** | **0,875** | ver tablas siguientes |

Cada versión de la plantilla tiene su carpeta en `resultados/`, `runs/` y `runs_piloto/` (esta última, por tamaño del piloto). La corrida 1 está en `resultados/v0.2/` tal como se calificó entonces; su recalificación con el lector corregido, en `resultados/v0.2/recalificacion_lector_corregido_*.csv`. La recalificación lee las respuestas guardadas: no vuelve a consultar al modelo.

### Corrida 2 (v0.3): validación, 72 respondibles + 8 fuera de alcance

| Modelo | Condición | Exactitud [IC 95 %] | Teoría (18) | Práctica (54) | Abstención correcta (8) | Formato estricto | Fuentes válidas | Latencia p50 / p95 (s) | US$ por 1000 consultas |
|---|---|---|---|---|---|---|---|---|---|
| Llama 3.3 70B | con RAG | 0,847 [0,764; 0,931] | 1,000 | 0,796 | 7 de 8 | 0,962 | 1,000 | 3,9 / 15,3 | 1,09 |
| Llama 3.3 70B | sin RAG | 0,875 [0,806; 0,944] | 1,000 | 0,833 | 2 de 8 | 0,888 | — | 4,2 / 22,0 | 0,52 |
| Llama 3.1 8B | con RAG | 0,542 [0,431; 0,653] | 0,889 | 0,426 | 3 de 8 | 0,900 | 1,000 | 0,6 / 29,0 | 0,09 |
| Llama 3.1 8B | sin RAG | 0,542 [0,431; 0,667] | 0,667 | 0,500 | 2 de 8 | 0,900 | — | 0,8 / 19,8 | 0,06 |

Abstención indebida (abstenerse en una pregunta respondible): 0 en las cuatro celdas.

| Comparación pareada (72 preguntas) | Diferencia [IC 95 %] | Solo B acierta / solo A acierta | p McNemar |
|---|---|---|---|
| 70B: con RAG − sin RAG | −0,028 [−0,111; +0,042] | 3 / 5 | 0,727 |
| 8B: con RAG − sin RAG | 0,000 [−0,125; +0,125] | 11 / 11 | 1,000 |
| con RAG: 70B − 8B | +0,306 [+0,194; +0,417] | 22 / 0 | < 0,001 |
| sin RAG: 70B − 8B | +0,333 [+0,208; +0,458] | 27 / 3 | < 0,001 |

| Con RAG: exactitud según la recuperación | Recuperó ficha relevante (60) | No recuperó (12) |
|---|---|---|
| Llama 3.3 70B | 0,850 | 0,833 |
| Llama 3.1 8B | 0,583 | 0,333 |

Costo total de la corrida 2: US$ 0,14. Verificación de fugas: `todo_ok: true`. Figuras: `resultados/v0.3/exactitud_rag.png`, `resultados/v0.3/costo_vs_exactitud.png`.

Pendiente: rúbrica experta a ciegas (`privado/v0.3/hoja_revision_ciega.csv`: 30 preguntas × 2 respuestas del 70B). El revisor ve solo el mensaje al estudiante, sin los identificadores de fichas; la clave marca con `menciona_fuente` las respuestas que aun así aluden al material (3 de 30 con RAG), para repetir el análisis sin ellas.

## Interpretación

(Redacción del autor.)
