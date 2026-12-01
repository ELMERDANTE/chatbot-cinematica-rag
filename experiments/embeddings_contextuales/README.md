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

**Ejecución:** Google Colab, con la batería completa (180 preguntas de desarrollo y 72 de validación respondibles). Verificación de fugas: [`verificacion_fugas.json`](resultados/verificacion_fugas.json) con `todo_ok = true`.

### 3.1 Validación cruzada en desarrollo

| Candidata | Configuración elegida | Recall@5 CV (media ± de) |
|---|---|---|
| BM25 optimizado | — | 0,568 ± 0,047 |
| BM25 + expansión | concatenar · Jaccard ≤ 0,45 | 0,603 ± 0,032 |
| Embeddings contextuales | e5-small · ejemplos sin enunciado | 0,506 ± 0,114 |
| Híbrido BM25 + e5 | e5-small · ejemplos sin enunciado · α = 0,5 | 0,603 ± 0,058 |
| Expansión + e5 | e5-small · ejemplos completos · α = 0,7 | 0,676 ± 0,081 |

**Comparación de modelos de embeddings** (solo embeddings, ejemplos sin enunciado): e5-small 0,506 · e5-base 0,486 · MiniLM-L12 0,390. Detalle: [`cv_desarrollo.csv`](resultados/cv_desarrollo.csv).

### 3.2 CV anidada

| Partición externa | BM25 optimizado | Expansión | e5 solo | Híbrido BM25 + e5 | Expansión + e5 |
|---|---|---|---|---|---|
| 1 | 0,644 | 0,574 | 0,546 | 0,644 | 0,657 |
| 2 | 0,543 | 0,619 | 0,676 | 0,662 | 0,805 |
| 3 | 0,583 | 0,611 | 0,500 | 0,625 | 0,667 |
| 4 | 0,543 | 0,643 | 0,386 | 0,543 | 0,671 |
| 5 | 0,526 | 0,566 | 0,421 | 0,540 | 0,579 |
| **Media** | **0,568** | **0,603** | **0,506** | **0,603** | **0,676** |

En las 5 particiones se eligió e5-small. Expansión + e5 supera a la expansión sola en 5 de 5 particiones.

### 3.3 Comparación final (holdout de validación, 72 preguntas)

| Candidata | Recall@5 (IC 95 %) | Δ vs BM25 opt. (IC 95 %; p) | Δ vs expansión (IC 95 %; p) | Recall@1 | Recall@10 | MRR@10 | Fallo@5 | Práctica | Teoría |
|---|---|---|---|---|---|---|---|---|---|
| BM25 optimizado | 0,581 (0,479–0,681) | — | — | 0,319 | 0,662 | 0,504 | 0,333 | 0,47 | 0,91 |
| BM25 + expansión | 0,727 (0,634–0,808) | +0,146 (+0,042; +0,250; p = 0,007) | — | 0,458 | 0,822 | 0,668 | 0,153 | 0,67 | 0,91 |
| e5 solo | 0,440 (0,340–0,544) | −0,141 (−0,236; −0,049; p = 0,003) | — | 0,178 | 0,613 | 0,347 | 0,458 | 0,31 | 0,84 |
| Híbrido BM25 + e5 | 0,581 (0,481–0,681) | 0,000 (−0,049; +0,049; p = 1,00) | — | 0,347 | 0,718 | 0,512 | 0,319 | 0,47 | 0,91 |
| **Expansión + e5** | **0,755 (0,667–0,833)** | **+0,174 (+0,076; +0,278; p < 0,001)** | +0,028 (0,000; +0,069; p = 0,27) | 0,444 | 0,843 | 0,674 | 0,125 | 0,70 | 0,91 |

Pregunta por pregunta frente a la expansión sola, expansión + e5 mejora 2 y no empeora ninguna. Tabla completa: [`tabla_final.md`](resultados/tabla_final.md) y [`tabla_final.csv`](resultados/tabla_final.csv).

![Comparación en validación](resultados/comparacion_validacion.png)

![Recall@k vs k](resultados/recall_vs_k.png)

### 3.4 Notas técnicas

- **Modo de la expansión.** En este experimento la expansión se usa en modo *concatenar* (las preguntas pegadas se añaden al texto de la ficha). En el sprint anterior, la CV eligió el modo *fusión* con λ = 0,35, que dio 0,706 en validación. En la CV de ese sprint los modos rindieron de forma similar (0,627–0,650); la configuración no se cambia según el resultado de validación.
- **Particiones de la CV.** En Colab, las particiones de `StratifiedGroupKFold` resultaron distintas a las del sprint anterior, probablemente por la versión de scikit-learn. Las medias de BM25 coinciden (0,568), pero los valores por partición no son comparables entre sprints. Se fijará la versión de la librería en `requirements.txt`.

## 4. Interpretación y decisión

**Embeddings contextuales.** Los embeddings contextuales son vectores generados por un modelo que identifica no solamente las palabras, sino también el contexto, es decir, el significado de la frase. El modelo utilizado con los embeddings contextuales obtuvo mejores resultados que el modelo con embeddings estáticos: 0,440 frente a 0,241. El modelo usado es e5 multilingüe, que fue entrenado con muchos pares de preguntas y respuestas en varios idiomas.

**Frente a BM25.** Con respecto a los resultados frente al BM25, el e5 sigue siendo inferior, ya que con e5 obtuvimos un resultado de 0,440 y con BM25, de 0,581. La razón es que las preguntas de física tienen palabras clave, como caída libre, MRU, MRUV o aceleración, y BM25 las aprovecha porque busca coincidencias exactas, lo cual le da ventaja. Además, como todas las fichas son de cinemática, su significado se parece mucho entre sí, y a e5 le cuesta distinguirlas, ya que es un modelo general, no especializado en un área específica como la cinemática o la física.

**Híbrido BM25 + e5.** Se esperaba que e5 complementara al BM25 al combinarse; sin embargo, no lo hizo: el híbrido obtuvo 0,581, igual que BM25 solo. Esto se debe a que, en teoría, BM25 ya es muy alto (0,91), y en práctica, e5 solo es inferior a BM25 (0,31 frente a 0,47), por lo que no aporta. Por ello, el híbrido se descarta.

**Expansión + e5.** La combinación une el BM25 con expansión y el embedding contextual (e5-small), con un peso de 70 % y 30 %, respectivamente. La expansión es la que soluciona el tema del vocabulario, ya que hay diferentes formas de representar algo; el embedding contextual complementa, porque compara significados y rescata algunos casos en los que la pregunta no comparte palabras ni con la ficha ni con las preguntas pegadas. Frente al BM25, mejora significativamente: de 0,581 a 0,755 (+17,4 puntos; p < 0,001), con 0,70 en práctica y un fallo de solo 12,5 %. Frente a la expansión sola, el embedding como tal no ayuda mucho (+2,8 puntos, no significativo; p = 0,27), pero tampoco empeora nada: mejora 2 preguntas y no empeora ninguna. Además, en la validación cruzada anidada la combinación obtiene 0,676 frente a 0,603 y gana en las 5 de 5 particiones. Por ello nos quedamos, de manera provisional, con este modelo, ya que suma poco pero de forma consistente y no empeora nada; se confirmará en el experimento con Llama.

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
