# prompts/

Plantillas versionadas del prompt pedagógico.

- `tutor_v0.1.txt`: plantilla inicial del tutor socrático con RAG.
- `tutor_v0.2.txt`: igual a v0.1 más la regla 5 y el campo `alternativa` (letra elegida, uso interno), que permite calificar automáticamente las preguntas de alternativas. El mensaje al estudiante no cambia.
- `tutor_v0.2_sin_rag.txt`: línea base sin RAG de v0.2 (sin el bloque CONTEXTO, sin la regla 1 y con la regla de abstención sin mencionar el contexto).
- `tutor_v0.3.txt` y `tutor_v0.3_sin_rag.txt`: corrigen una falla observada con v0.2 en validación: con RAG, el modelo aplicaba la regla «no des el valor final» también a su solución interna, se detenía antes de calcular y elegía la alternativa sin resolver. v0.3 aclara que esa regla es solo para el mensaje al estudiante y exige la solución interna completa. El cambio es idéntico en ambas condiciones.

## Reglas

- Cada cambio genera una nueva versión (`tutor_v0.2.txt`, …); no se sobrescriben versiones anteriores.
- La plantilla se congela antes de la evaluación final.
- La línea base sin RAG usa la misma plantilla, sin el bloque CONTEXTO y sin la regla 1.
