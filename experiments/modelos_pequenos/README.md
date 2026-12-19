# Sprint: modelos pequeños y dosis de contexto

Notebook (Google Colab, con GPU T4): [`notebooks/09_modelos_pequenos.ipynb`](../../notebooks/09_modelos_pequenos.ipynb).

## Pregunta

¿Con qué modelo pequeño —que pueda ejecutarse en un equipo propio de la academia— y con cuántas fichas el RAG mejora la exactitud del tutor?

## Motivación

En el sprint anterior ([`chatbot_llama`](../chatbot_llama/README.md)) el RAG no mejoró la exactitud de Llama 3.3 70B, que ya domina la cinemática preuniversitaria, pero sí la del modelo de 8B en teoría, y el 8B acertó más cuando el buscador trajo la ficha relevante. Hevia, Arredondo y Kumar (2025) observaron además que, en modelos pequeños, el exceso de contexto perjudica: con un solo fragmento muy relevante el RAG ayudó; con dos, la exactitud cayó. Un modelo pequeño ejecutable localmente tiene costo cero por consulta, mantiene los datos de los estudiantes dentro de la academia y no depende de la conectividad.

## Diseño

| Factor | Niveles |
|---|---|
| Modelo | Llama 3.1 8B, Llama 3.2 3B, Gemma 3 12B y Gemma 3 4B, vía OpenRouter (Qwen3 8B estaba previsto, pero OpenRouter lo retiró antes de la corrida) |
| Contexto | Sin RAG; con RAG y k = 1, 2, 3 o 5 fichas (las k primeras del mismo ranking) |
| Plantilla | `tutor_v0.4`: v0.3 más una regla de brevedad (ver abajo) |
| Preguntas | Las 200 de desarrollo: 180 respondibles y 20 fuera de alcance |

- **Sin fuga:** las preguntas se dividen en 5 pliegues (StratifiedGroupKFold por subtema y familia). Las preguntas de cada pliegue se responden con un buscador cuyo índice de expansión se construyó sin ellas (filtro de Jaccard ≤ 0,45 frente a todo lo que no es entrenamiento).
- **Elección honesta de k:** para cada modelo, k se elige por validación cruzada anidada (en cada pliegue, el k con mayor exactitud en los otros cuatro). La comparación «RAG con k elegido frente a sin RAG» no está inflada por haber elegido el mejor k sobre los mismos datos.
- **Validación y evaluación final no se usan.** La confirmación de lo que se concluya aquí se hará una sola vez en la evaluación final.
- **Prueba en equipo propio:** el modelo elegido se ejecuta con Ollama dentro de Colab, cuantizado a 4 bits, con GPU (T4) y solo con CPU, para medir latencia y velocidad de lectura y de escritura. Se usa la API nativa de Ollama con los mismos parámetros que por OpenRouter (ver «Ajustes durante la ejecución»).

### Por qué la plantilla v0.4

El primer piloto (10 preguntas de desarrollo, plantilla v0.3) mostró que muchas respuestas de los modelos pequeños se cortaban al llegar a los 2000 tokens: razonamientos que se alargaban, se corregían una y otra vez sin encontrar la alternativa («sigo sin encontrar la respuesta correcta») o se repetían en bucle; Llama 3B además devolvía la solución interna como un objeto JSON anidado. Una respuesta cortada cuenta como error y habría convertido la comparación en una medida de quién se corta más. La v0.4 agrega una sola regla, idéntica con y sin RAG: solución interna breve (un único texto de hasta 150 palabras), sin repetir pasos, y una sola revisión si el resultado no coincide con las alternativas. El segundo piloto (v0.4) redujo los cortes en Gemma, pero Llama 3B y Gemma 4B seguían cortándose en cerca de la mitad de las respuestas en algunas configuraciones, típicamente en bucles propios de la decodificación voraz (temperatura 0). Por eso se agregó, también igual en todas las configuraciones, una penalización leve a la repetición (`repetition_penalty` = 1,1) y un límite de salida de 1200 tokens: una solución interna de hasta 150 palabras cabe con holgura, y una respuesta que no termina en 1200 tokens no habría terminado en 2000. El ajuste se hizo solo con preguntas de desarrollo. Los pilotos anteriores se conservan.

### Ajustes durante la ejecución

- **Caracteres inválidos:** en la corrida principal, un modelo escribió en su JSON un escape inválido (`\uddac`, un sustituto suelto de UTF-16) y el programa se detuvo al guardar la respuesta. Ahora esos caracteres se reemplazan por «?» al interpretar la respuesta y al guardarla (`src/rag/chatbot.py`, `interpretar`). No cambia ninguna alternativa ni ninguna calificación; la corrida se retomó desde la caché.
- **Prueba local con los mismos parámetros:** en la primera prueba con Ollama, por la vía compatible con OpenAI, las respuestas salieron más largas que por la API (503 tokens en promedio frente a 328) y con menos formato correcto (0,80 frente a 0,965). Esa vía no transmite la penalización por repetición ni el tamaño de la ventana de contexto. La prueba usa ahora la API nativa de Ollama (`ClienteOllama`), con penalización 1,1, hasta 1200 tokens de salida y ventana de 8192 tokens; sus respuestas se guardan aparte (`respuestas_local_nativo_*`).
- **Instalación de Ollama en Colab:** el instalador requiere `zstd`, que se instala antes.

## Medidas

Exactitud total, en teoría y en práctica (con IC 95 % bootstrap); abstención correcta (20 preguntas fuera de alcance) e indebida; formato; respuestas truncadas; fuentes válidas; tokens, latencia y costo. Comparaciones pareadas frente a sin RAG: diferencia con IC 95 % bootstrap y McNemar exacto. Exactitud según si la ficha relevante estaba en el contexto.

## Archivos

| Archivo | Contenido |
|---|---|
| `ejecutar.py` | `--verificar` (modelos disponibles), `--piloto n`, corrida principal, `--local <modelo Ollama>` (equipo propio), `--simulado` |
| `graficar.py` | `exactitud_vs_fichas.png`, `teoria_practica_vs_fichas.png` |
| `verificar_fugas.py` | solo desarrollo; expansión de cada pliegue sin sus preguntas, solo desarrollo y con Jaccard ≤ 0,45; familias en un solo pliegue; sin textos protegidos ni claves |
| `resultados/v0.4/` | `tabla_configuraciones_*.csv`, `comparaciones.csv`, `k_elegido_por_pliegue.csv`, `exactitud_segun_recuperacion.csv`, `local_*.csv`, `resumen.json`, `verificacion_fugas.json` |
| `runs/v0.4/` | `config.yaml` y `log.jsonl` por modelo y contexto (sin textos protegidos) |
| `privado/` | respuestas completas. **No se sube a GitHub** |

## Resultados

Desarrollo, 180 preguntas respondibles; costo total 0,46 dólares; verificación de cero leakage: `todo_ok: true`.

| Modelo | Sin RAG | RAG (k elegido por VC anidada) | Diferencia | IC 95 % | p (McNemar) | k elegido en los 5 pliegues |
|---|---|---|---|---|---|---|
| Gemma 3 4B | 0,428 | 0,556 | +0,128 | [+0,044; +0,211] | 0,004 | 3, 3, 3, 3, 3 |
| Gemma 3 12B | 0,739 | 0,767 | +0,028 | [−0,028; +0,083] | 0,442 | 3, 3, 3, 3, 3 |
| Llama 3.1 8B | 0,517 | 0,528 | +0,011 | [−0,078; +0,094] | 0,899 | 1, 5, 1, 1, 2 |
| Llama 3.2 3B | 0,328 | 0,328 | 0,000 | [−0,089; +0,083] | 1,000 | 3, 3, 1, 1, 1 |

![Exactitud según el número de fichas](resultados/v0.4/exactitud_vs_fichas.png)

![Teoría y práctica según el número de fichas](resultados/v0.4/teoria_practica_vs_fichas.png)

Prueba en equipo propio (Gemma 3 4B, k = 3, Ollama, API nativa con los mismos parámetros):

| Equipo | n | Latencia p50 | Latencia p95 | Lectura (tokens/s) | Escritura (tokens/s) | Formato correcto |
|---|---|---|---|---|---|---|
| GPU T4 | 30 | 6,9 s | 26,3 s | 1669 | 48 | 0,90 |
| Solo CPU (2 núcleos) | 10 | 193 s | 235 s | 10 | 2,4 | 1,00 |

Tablas completas en `resultados/v0.4/` (`tabla_configuraciones_desarrollo.csv`, `comparaciones.csv`, `k_elegido_por_pliegue.csv`, `exactitud_segun_recuperacion.csv`, `local_*.csv`).

