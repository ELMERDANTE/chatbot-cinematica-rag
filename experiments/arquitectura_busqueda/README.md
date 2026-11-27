# Otros algoritmos y arquitecturas para el buscador

**Proyecto:** chatbot educativo de cinemática basado en LLM + RAG (MIA-UNI)
**Autor:** Elmer Dante Rojas Zuta
**Notebook ejecutado:** [`notebooks/06_arquitectura_busqueda.ipynb`](../../notebooks/06_arquitectura_busqueda.ipynb)

## 1. Qué se compara

Referencia: BM25 optimizado del sprint anterior (raíces · k1 = 4,0 · b = 0,1 · título ×2 · ejemplos sin enunciado).

| Candidata | Tipo | Qué hace | Qué se elige con CV en desarrollo |
|---|---|---|---|
| `bm25_opt` | Referencia | BM25 optimizado | — |
| `denso` | Otro algoritmo | Embeddings de palabras en español (spaCy `es_core_news_lg`, 300 dimensiones) promediados por ficha y por consulta; similitud coseno | Ponderación (media o IDF del corpus) · ejemplos (completos o sin enunciado) |
| `hibrido` | Otra arquitectura | α·BM25 + (1 − α)·denso, con puntuaciones normalizadas por consulta | Configuración densa · α ∈ {0,5; 0,6; 0,7; 0,8; 0,9} |
| `expansion` | Otra arquitectura | BM25 sobre la ficha + las preguntas de **entrenamiento** que la tienen como respuesta esperada ([`src/rag/expansion.py`](../../src/rag/expansion.py)) | Modo: concatenar el texto o fusionar dos índices con λ ∈ {0,2; 0,35; 0,5} |

- **Código:** [`src/rag/denso.py`](../../src/rag/denso.py) y [`src/rag/expansion.py`](../../src/rag/expansion.py).
- **Uso del texto agregado:** solo sirve para buscar. Al LLM se le entrega la ficha original.
- **Embeddings contextuales:** `src/rag/denso.py` incluye un codificador opcional `st:<modelo>` (por ejemplo, `st:intfloat/multilingual-e5-small`) con `sentence-transformers`. No se ejecutó en este sprint porque el entorno de ejecución no tenía acceso a Hugging Face.

## 2. Protocolo (sin fuga)

1. **Selección con CV de 5 particiones en desarrollo:** `StratifiedGroupKFold`, por subtema y familia, con semilla 20261015. En la expansión, el índice de cada partición se construye **solo con las preguntas de las otras 4 particiones**.
2. **CV anidada:** la selección se repite dentro de cada partición externa usando solo las otras 4.
3. **Holdout de validación, una sola vez,** con bootstrap pareado (5000 remuestreos). En la expansión final se usan solo preguntas de desarrollo.
4. **Regla anti-fuga de la expansión (la del proyecto):** se excluye toda pregunta de entrenamiento cuya similitud de Jaccard con **cualquier** pregunta que no sea de entrenamiento supere 0,45. De 180 preguntas de desarrollo quedan **151**. En la CV quedan entre 116 y 120 de 144 por partición ([`expansion_preguntas_usadas_cv.csv`](resultados/expansion_preguntas_usadas_cv.csv)).
5. **Sensibilidad** del resultado al umbral del filtro: sin filtro, 0,45, 0,40 y 0,35.
6. **Verificación automática:** [`verificar_fugas.py`](verificar_fugas.py) → [`verificacion_fugas.json`](resultados/verificacion_fugas.json) con `todo_ok = true`. La evaluación final no se usó.

**Batería usada:** la **completa** (versión congelada, SHA-256 `e4da76fb…`), con 180 preguntas de desarrollo y 72 de validación respondibles, igual que en los sprints anteriores. Los registros publican el texto solo de las preguntas publicables; las 50 preguntas de libros con derechos de autor aparecen solo con su identificador.

## 3. Resultados

### 3.1 Validación cruzada en desarrollo

| Candidata | Configuración elegida | Recall@5 CV (media ± de) |
|---|---|---|
| BM25 optimizado | — | 0,568 ± 0,104 |
| Denso | IDF · ejemplos sin enunciado | 0,248 ± 0,123 |
| Híbrido | IDF · ejemplos sin enunciado · α = 0,9 | 0,565 ± 0,112 |
| Expansión | fusión de dos índices, λ = 0,35 | 0,650 ± 0,132 |

Detalle por partición: [`cv_desarrollo.csv`](resultados/cv_desarrollo.csv). En la expansión, los cuatro modos quedan entre 0,627 y 0,650.

### 3.2 CV anidada

| Partición externa | BM25 optimizado | Denso | Híbrido | Expansión (modo elegido con las otras 4) |
|---|---|---|---|---|
| 1 | 0,514 | 0,139 | 0,500 | 0,597 (fusión λ = 0,35) |
| 2 | 0,708 | 0,375 | 0,708 | 0,750 (concatenar) |
| 3 | 0,431 | 0,153 | 0,417 | 0,472 (fusión λ = 0,35) |
| 4 | 0,574 | 0,185 | 0,574 | 0,667 (fusión λ = 0,35) |
| 5 | 0,611 | 0,389 | 0,611 | 0,681 (fusión λ = 0,35) |
| **Media** | **0,568** | **0,248** | **0,562** | **0,633** |

La expansión supera a BM25 optimizado en 5 de 5 particiones; el denso y el híbrido, en ninguna.

### 3.3 Comparación final (holdout de validación, 72 preguntas)

| Candidata | Recall@5 (IC 95 %) | Δ vs BM25 opt. (IC 95 %; p) | Mejora / empeora (preguntas) | Recall@1 | Recall@10 | MRR@10 | Fallo@5 | Práctica | Teoría |
|---|---|---|---|---|---|---|---|---|---|
| BM25 optimizado | 0,581 (0,479–0,681) | — | — | 0,319 | 0,662 | 0,504 | 0,333 | 0,472 | 0,907 |
| Denso | 0,241 (0,150–0,331) | −0,340 (−0,444; −0,243; p < 0,001) | 1 / 31 | 0,083 | 0,289 | 0,185 | 0,708 | 0,176 | 0,435 |
| Híbrido | 0,574 (0,472–0,678) | −0,007 (−0,035; +0,014; p = 0,78) | 1 / 2 | 0,319 | 0,662 | 0,493 | 0,333 | 0,463 | 0,907 |
| Expansión | 0,706 (0,616–0,792) | +0,125 (+0,049; +0,208; p < 0,001) | 14 / 3 | 0,375 | 0,794 | 0,621 | 0,181 | 0,648 | 0,880 |

- **Tiempo de búsqueda:** menos de 1 ms por consulta en todas las candidatas. El costo de API es cero.
- **Archivos:** [`tabla_final.csv`](resultados/tabla_final.csv) y, por subgrupo (origen × componente), [`subgrupos_validacion.csv`](resultados/subgrupos_validacion.csv).

![Comparación en validación](resultados/comparacion_validacion.png)

![Recall@k vs k](resultados/recall_vs_k.png)

### 3.4 Sensibilidad de la expansión al filtro anti-fuga (validación)

| Umbral de Jaccard | Preguntas de entrenamiento usadas | Recall@5 | Δ vs BM25 opt. (IC 95 %) | p | Práctica |
|---|---|---|---|---|---|
| Sin filtro | 180 | 0,678 | +0,097 (+0,028; +0,174) | 0,004 | 0,611 |
| **0,45 (regla del proyecto)** | 151 | 0,706 | +0,125 (+0,049; +0,208) | < 0,001 | 0,648 |
| 0,40 | 130 | 0,692 | +0,111 (+0,042; +0,188) | < 0,001 | 0,630 |
| 0,35 | 94 | 0,595 | +0,014 (−0,069; +0,104) | 0,82 | 0,509 |

![Sensibilidad al umbral](resultados/sensibilidad_umbral.png)

## 4. Interpretación y decisión

*[Sección a redactar por el autor.]*

## 5. Reproducibilidad

```bash
pip install -r requirements.txt
pip install https://github.com/explosion/spacy-models/releases/download/es_core_news_lg-3.8.0/es_core_news_lg-3.8.0-py3-none-any.whl
python experiments/arquitectura_busqueda/ejecutar.py        # CV + CV anidada + validación + sensibilidad (≈ 10 s)
python experiments/arquitectura_busqueda/graficar.py        # comparacion_validacion.png, recall_vs_k.png, sensibilidad_umbral.png
python experiments/arquitectura_busqueda/verificar_fugas.py # verificacion_fugas.json
jupyter nbconvert --to notebook --execute notebooks/06_arquitectura_busqueda.ipynb
```

| Qué | Dónde |
|---|---|
| CV en desarrollo (29 configuraciones) | `resultados/cv_desarrollo.csv` |
| CV anidada | `resultados/cv_anidada.csv` |
| Comparación final | `resultados/tabla_final.csv` |
| Sensibilidad del filtro | `resultados/sensibilidad_umbral.csv` |
| Registro de cada ejecución en validación | `runs/ab-<candidata>-<hash>/` (`config.yaml`, `log.jsonl`, `metricas.json`) |
| Resumen (incluye los ids de las preguntas usadas en la expansión) | `resultados/resumen.json` |
