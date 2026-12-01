| Candidata | Configuración | Recall@5 (IC 95 %) | Δ vs BM25 opt. (IC 95 %; p) | Δ vs expansión (IC 95 %; p) | Recall@1 | MRR@10 | Fallo@5 | Práctica | Teoría |
|---|---|---|---|---|---|---|---|---|---|
| BM25 optimizado | `{}` | 0,581 (0,479 – 0,681) | — | — | 0,319 | 0,504 | 0,333 | 0,47 | 0,91 |
| BM25 + expansión | `{"umbral_jaccard": 0.45}` | 0,727 (0,634 – 0,808) | +0,146 (+0,042; +0,250; p = 0,007) | — | 0,458 | 0,668 | 0,153 | 0,67 | 0,91 |
| Embeddings contextuales | `{"modelo": "intfloat/multilingual-e5-small", "ejemplos": "sin_enunciado"}` | 0,440 (0,340 – 0,544) | -0,141 (-0,236; -0,049; p = 0,003) | — | 0,178 | 0,347 | 0,458 | 0,31 | 0,84 |
| Híbrido BM25 + embeddings | `{"modelo": "intfloat/multilingual-e5-small", "ejemplos": "sin_enunciado", "alpha": 0.5}` | 0,581 (0,481 – 0,681) | +0,000 (-0,049; +0,049; p = 1,000) | — | 0,347 | 0,512 | 0,319 | 0,47 | 0,91 |
| Expansión + embeddings | `{"modelo": "intfloat/multilingual-e5-small", "ejemplos": "completos", "alpha": 0.7}` | 0,755 (0,667 – 0,833) | +0,174 (+0,076; +0,278; p < 0,001) | +0,028 (+0,000; +0,069; p = 0,271) | 0,444 | 0,674 | 0,125 | 0,70 | 0,91 |
