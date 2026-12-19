# Razonamiento: resolver aparte, calcular con Python y votar

Notebook (Google Colab): [`notebooks/10_razonamiento.ipynb`](../../notebooks/10_razonamiento.ipynb).

## Pregunta

¿Sube la exactitud del tutor, sobre todo en los problemas de cálculo, si el modelo resuelve en una llamada aparte, si las cuentas las hace Python y si se votan varias soluciones?

## Motivación

En el sprint de [modelos pequeños](../modelos_pequenos/README.md), el RAG mejoró la exactitud en las preguntas de teoría en los cuatro modelos, pero casi nada en las de práctica: la ficha aporta el concepto, pero no resuelve el cálculo. Además, el tutor v0.4 pide en una sola respuesta que el modelo resuelva, sea breve, responda en JSON y no revele el valor final, demasiadas restricciones a la vez para un modelo pequeño. Tres técnicas conocidas atacan esas dos causas:

- **Separar resolver de enseñar:** la solución se obtiene en una llamada sin formato ni reglas pedagógicas; el mensaje al estudiante se redacta después, a partir de ella.
- **Programa en lugar de aritmética** (*program-aided reasoning*; Gao et al., 2023, PAL; Chen et al., 2023, *Program of Thoughts*): el modelo plantea y escribe el cálculo en Python, y lo ejecuta el intérprete.
- **Autoconsistencia** (Wang et al., 2023): se muestrean varias soluciones y se vota. El acuerdo entre ellas sirve además como medida de confianza para que el tutor derive al docente cuando duda.

## Diseño

| Factor | Niveles |
|---|---|
| Modelo | Gemma 3 4B, Gemma 3 12B, Llama 3.1 8B y Llama 3.3 70B (OpenRouter) |
| Brazo | `base` (tutor v0.4, la referencia), `resolver`, `resolver_py`, `voto_py` |
| Contexto | RAG con k = 3 fichas para todos: el k que la validación cruzada anidada eligió en los 5 pliegues para Gemma 4B y 12B en el sprint anterior |
| Preguntas | Las 200 de desarrollo (180 respondibles y 20 fuera de alcance), en los mismos 5 pliegues |

| Brazo | Qué hace | Prompt |
|---|---|---|
| `base` | Una llamada que resuelve y redacta en JSON | `tutor_v0.4` |
| `resolver` | Una llamada solo para resolver, en texto libre; última línea «RESPUESTA: X» | `resolver_libre_v0.1` |
| `resolver_py` | Igual, pero los cálculos van en un bloque de Python que guarda el valor en `resultado`. Python lo ejecuta y el valor se compara con los números de las alternativas: si coincide con una sola (error relativo ≤ 5 %, sin otra alternativa igual de cercana), esa es la respuesta; si no, queda la letra que escribió el modelo | `resolver_py_v0.1` |
| `voto_py` | 5 soluciones de `resolver_py` con temperatura 0,7 y semillas distintas; gana la alternativa más votada (en empate, la de `resolver_py`). La proporción de votos es la confianza | `resolver_py_v0.1` |

- **Comparaciones** (pareadas, en las 180 respondibles, por modelo): cada brazo frente a `base`; efecto de Python (`resolver_py` − `resolver`); efecto del voto (`voto_py` − `resolver_py`). Diferencia con IC 95 % bootstrap, McNemar exacto y corrección de Holm sobre las 20 comparaciones.
- **Responder solo con acuerdo suficiente:** para cada umbral de confianza del voto (≥ 0, 0,4, 0,6, 0,8 y 1), cuántas preguntas respondería el tutor, con qué exactitud y cuántos errores llegarían al estudiante por cada 100 preguntas (las demás se derivan al docente).
- **Segunda etapa (`--ensenar`):** con la solución de `resolver_py`, el tutor redacta el mensaje al estudiante; no cambia la alternativa. Se prueba en 22 preguntas publicables para revisar los mensajes, si revelan la respuesta y la latencia completa. `ensenar_v0.1` escribía la fórmula cuando la respuesta era una fórmula; `ensenar_v0.2` lo prohíbe expresamente. El control automático (`revela_valor`) busca el texto de la alternativa correcta sin espacios ni signos de multiplicación y, si es numérica, su valor, salvo que ya esté en el enunciado. La calidad pedagógica la evaluará la rúbrica experta.
- **Mismos parámetros en todos los brazos:** penalización por repetición 1,1; hasta 1200 tokens en `base` y 1500 en los resolvedores (el código ocupa más).
- **Sin fuga:** mismo buscador por pliegue que el sprint anterior (índice de expansión sin las preguntas del pliegue). Validación y evaluación final no se usan.
- **Respuestas reutilizadas:** las del brazo `base` de los modelos pequeños son exactamente las del sprint anterior con k = 3 (mismo prompt, verificado por su hash); si están en la misma máquina de Colab se reutilizan y no se pagan de nuevo. El registro marca cuáles se reutilizaron.

### Seguridad del código

El código lo escribe un modelo de lenguaje. Se ejecuta en un proceso aparte con el intérprete aislado, en una carpeta temporal, sin variables de entorno y con un límite de 20 segundos, y solo si importa módulos matemáticos (math, cmath, fractions, decimal, numpy, sympy) y no usa funciones de archivos, del sistema ni de introspección (`src/rag/calculo.py`).

## Medidas

Exactitud total, en teoría y en práctica (IC 95 % bootstrap); abstención correcta e indebida; preguntas sin respuesta; respuestas truncadas; proporción en que decidió Python; tokens, latencia (en `voto_py`, la mayor de las 5 llamadas, que pueden pedirse a la vez) y costo. Diagnóstico de Python: cuántas veces hubo código, se ejecutó, coincidió con una alternativa, y quién acertó cuando Python y el modelo discreparon.

## Archivos

| Archivo | Contenido |
|---|---|
| `ejecutar.py` | `--verificar`, `--piloto n`, corrida principal, `--ensenar <modelo> --n 22`, `--simulado` |
| `graficar.py` | `exactitud_por_brazo.png`, `teoria_practica_por_brazo.png`, `cobertura_vs_exactitud.png` |
| `verificar_fugas.py` | misma verificación que el sprint anterior: solo desarrollo; expansión de cada pliegue sin sus preguntas; familias en un solo pliegue; sin textos protegidos ni claves |
| `resultados/v0.1/` | `tabla_brazos_*.csv`, `comparaciones.csv`, `diagnostico_python_*.csv`, `cobertura_segun_confianza.csv`, `ensenar_<versión>_<modelo>.csv`, `por_consulta_*.csv`, `resumen.json`, `verificacion_fugas.json` |
| `runs/v0.1/` | `config.yaml` y `log.jsonl` por modelo y llamada (sin textos protegidos) |
| `privado/` | respuestas completas. **No se sube a GitHub** |

Código compartido: `src/rag/calculo.py` (extracción y ejecución del código, lectura de los números de las alternativas) y `src/rag/chatbot.py` (llamadas en texto libre, con temperatura y semilla por llamada).

## Resultados

Desarrollo, 180 preguntas respondibles, k = 3; costo total 1,87 dólares; verificación de cero leakage: `todo_ok: true`.

| Modelo | base | resolver | resolver_py | voto_py | voto_py − base (IC 95 %) | p de Holm |
|---|---|---|---|---|---|---|
| Gemma 3 12B | 0,706 | 0,800 | 0,817 | 0,839 | +0,133 [+0,072; +0,200] | 0,002 |
| Llama 3.3 70B | 0,794 | 0,800 | 0,856 | 0,861 | +0,067 [+0,011; +0,122] | 0,536 |
| Llama 3.1 8B | 0,544 | 0,506 | 0,528 | 0,689 | +0,144 [+0,072; +0,222] | 0,006 |
| Gemma 3 4B | 0,550 | 0,589 | 0,522 | 0,556 | +0,006 [−0,072; +0,083] | 1,000 |

![Exactitud por modelo y brazo](resultados/v0.1/exactitud_por_brazo.png)

![Teoría y práctica por brazo](resultados/v0.1/teoria_practica_por_brazo.png)

- Cuando Python y el modelo eligieron distinta alternativa (brazo `resolver_py`, cuatro modelos), Python acertó en 100 de 112 casos (`diagnostico_python_desarrollo.csv`).
- Gemma 3 12B con voto y al menos 4 de 5 votos de acuerdo: responde el 81 % de las preguntas, con exactitud 0,918 (6,7 errores por cada 100 preguntas frente a 16,1 sin umbral); no responde el 90 % de las preguntas fuera de alcance (`cobertura_segun_confianza.csv`).
- Respuestas base de Gemma 3 12B sin alternativa: 34 de 191 con DeepInfra y 8 de 9 con NextBit (en el sprint anterior, con la misma configuración: 31 de 199 y 1 de 1).
- Segunda etapa con Gemma 3 12B (22 preguntas publicables): mensajes que revelan la respuesta, 2 con `ensenar_v0.1` y 1 con `ensenar_v0.2`; fuentes válidas 100 %; latencia total (resolver + enseñar) p50 6,0 s y p95 9,1 s con v0.2.

![Cobertura y exactitud según el acuerdo del voto](resultados/v0.1/cobertura_vs_exactitud.png)

## Referencias

- Chen, W., Ma, X., Wang, X. y Cohen, W. W. (2023). Program of thoughts prompting: Disentangling computation from reasoning for numerical reasoning tasks. *Transactions on Machine Learning Research*.
- Gao, L., Madaan, A., Zhou, S., Alon, U., Liu, P., Yang, Y., Callan, J. y Neubig, G. (2023). PAL: Program-aided language models. *Proceedings of ICML 2023*.
- Wang, X., Wei, J., Schuurmans, D., Le, Q., Chi, E., Narang, S., Chowdhery, A. y Zhou, D. (2023). Self-consistency improves chain of thought reasoning in language models. *Proceedings of ICLR 2023*.
