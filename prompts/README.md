# prompts/

Plantillas versionadas del prompt pedagógico.

- `tutor_v0.1.txt`: plantilla inicial del tutor socrático con RAG.
- `tutor_v0.2.txt`: igual a v0.1 más la regla 5 y el campo `alternativa` (letra elegida, uso interno), que permite calificar automáticamente las preguntas de alternativas. El mensaje al estudiante no cambia.
- `tutor_v0.2_sin_rag.txt`: línea base sin RAG de v0.2 (sin el bloque CONTEXTO, sin la regla 1 y con la regla de abstención sin mencionar el contexto).

## Reglas

- Cada cambio genera una nueva versión (`tutor_v0.2.txt`, …); no se sobrescriben versiones anteriores.
- La plantilla se congela antes de la evaluación final.
- La línea base sin RAG usa la misma plantilla, sin el bloque CONTEXTO y sin la regla 1.
