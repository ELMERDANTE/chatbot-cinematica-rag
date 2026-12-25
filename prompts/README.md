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
- `tutor_v0.4.txt` y `tutor_v0.4_sin_rag.txt`: v0.3 más una regla de brevedad para modelos pequeños (solución interna en un único texto de hasta 150 palabras, sin repetir pasos, y una sola revisión si el resultado no coincide con las alternativas). Motivo: en el piloto del sprint de modelos pequeños, con v0.3, muchas respuestas de Llama 3B y Gemma 4B se cortaban a los 2000 tokens por razonamientos que se alargaban o se repetían. El cambio es idéntico con y sin RAG.

## Resolvedor y mensaje en dos etapas (sprint «razonamiento»)

- `resolver_libre_v0.1.txt`: solo resuelve, en texto libre, sin formato JSON ni reglas pedagógicas; termina con «RESPUESTA: X» (letra o ABSTENER).
- `resolver_py_v0.1.txt`: igual, pero los cálculos se escriben en un bloque de Python que guarda el valor en `resultado`; Python lo ejecuta y el valor se compara con las alternativas (`src/rag/calculo.py`).
- `ensenar_v0.1.txt`: a partir de la solución verificada, redacta el mensaje al estudiante en JSON (`mensaje_estudiante`, `fuentes`) con las reglas del tutor: guía por pasos, cita fuentes y no da el valor final ni la letra.
- `ensenar_v0.2.txt`: v0.1 más una regla: tampoco escribe la fórmula, la relación o el texto de la alternativa correcta cuando la respuesta es conceptual. Motivo: con v0.1, en una pregunta cuya respuesta era una fórmula, el mensaje la escribía (y el control automático no lo detectó, porque buscaba el texto exacto).

## Tutor completo (src/rag/tutor.py)

- `resolver_abierto_v0.1.txt`: el resolvedor con Python para consultas sin alternativas; termina con «RESULTADO: <valor> <unidad>» y el valor se vota entre las 5 soluciones.
- `seguimiento_v0.1.txt`: los turnos siguientes de la conversación. Evalúa el paso del estudiante contra la solución verificada, da una pista y solo confirma el resultado cuando el estudiante ya lo escribió. No menciona códigos de fichas y habla siempre como tutor.
- `estudiante_simulado_v0.1.txt`: un modelo que hace de estudiante (perfiles «aplicado» y «con errores») para probar conversaciones antes del piloto (`src/rag/simulacion.py`).
- `ensenar_v0.3.txt`: v0.2 más dos reglas: habla siempre como tutor (no en primera persona del estudiante) y no menciona documentos ni códigos de fichas. Motivo: defectos observados en el cuaderno 11.
- `transcribir_v0.1.txt`: copia el ejercicio de una fotografía sin resolverlo y señala lo que no se lee (`src/rag/foto.py`). El estudiante revisa el texto antes de consultar.
- `transcribir_v0.2.txt`: v0.1 más reglas para alternativas en varias columnas, marcas o tachas sobre las opciones y varios ejercicios en la misma foto. Motivo: en una foto real con tres ejercicios, el modelo mezcló las alternativas de dos de ellos.
