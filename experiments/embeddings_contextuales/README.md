# Embeddings contextuales para el buscador

**Proyecto:** chatbot educativo de cinemática basado en LLM + RAG (MIA-UNI)
**Autor:** Elmer Dante Rojas Zuta
**Notebook (para Google Colab):** [`notebooks/07_embeddings_contextuales.ipynb`](../../notebooks/07_embeddings_contextuales.ipynb)
**Experimento previo:** [`experiments/arquitectura_busqueda/`](../arquitectura_busqueda/README.md), que probó embeddings estáticos (spaCy)

## 1. Qué se compara

| Candidata | Qué hace | Qué se elige con CV en desarrollo |
|---|---|---|
| `bm25_opt` | BM25 optimizado (referencia) | — |
| `expansion` | BM25 + expansión supervisada, Jaccard ≤ 0,45 (referencia del sprint anterior) | — |
| `denso_ctx` | Embeddings contextuales de frases y similitud coseno | Modelo · ejemplos (completos o sin enunciado) |
| `hibrido_ctx` | α·BM25 optimizado + (1 − α)·embeddings contextuales | Modelo · ejemplos · α ∈ {0,3; 0,5; 0,7; 0,9} |
| `expansion_ctx` | α·(BM25 + expansión) + (1 − α)·embeddings contextuales | Modelo · ejemplos · α ∈ {0,3; 0,5; 0,7; 0,9} |

**Modelos** (multilingües, de Hugging Face, con `sentence-transformers`):
- `intfloat/multilingual-e5-small`;
- `intfloat/multilingual-e5-base`;
- `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`.

Los modelos e5 se usan con los prefijos `query:` y `passage:`, como indica su documentación.

## 2. Protocolo

Es el mismo de los sprints anteriores:
- **CV en desarrollo:** 5 particiones con `StratifiedGroupKFold`, por subtema y familia, con semilla 20261015. En la expansión, el índice de cada partición se arma solo con las otras 4.
- **CV anidada.**
- **Holdout de validación:** una sola vez, con bootstrap pareado.
- **Verificación automática de fugas:** [`verificar_fugas.py`](verificar_fugas.py).

Los modelos son preentrenados por terceros: no se ajustan con las preguntas de la batería. La evaluación final no se usa.

## 3. Resultados

Se generan al ejecutar el notebook en Google Colab:
- la tabla de resultados queda en [`resultados/tabla_final.md`](resultados/tabla_final.md);
- los gráficos, en `resultados/comparacion_validacion.png` y `resultados/recall_vs_k.png`;
- el detalle, en `resultados/cv_desarrollo.csv`, `resultados/cv_anidada.csv` y `resultados/resumen.json`.

## 4. Interpretación y decisión

*[Sección a redactar por el autor.]*

## 5. Reproducibilidad

| Dónde | Cómo |
|---|---|
| **Google Colab** (recomendado) | Abrir `notebooks/07_embeddings_contextuales.ipynb` y ejecutar todas las celdas. El notebook clona la rama `embeddings-contextuales`, instala las dependencias, corre el experimento y descarga `resultados_embeddings.zip` |
| **Local** (con acceso a Hugging Face) | Ver los comandos abajo |

```bash
pip install -r requirements.txt sentence-transformers
python experiments/embeddings_contextuales/ejecutar.py
python experiments/embeddings_contextuales/graficar.py
python experiments/embeddings_contextuales/verificar_fugas.py
```

Sin acceso a Hugging Face, `python experiments/embeddings_contextuales/ejecutar.py --prueba` comprueba que el código funciona: usa vectores de spaCy y escribe en `resultados_prueba/`. Esos resultados no son los del experimento.
