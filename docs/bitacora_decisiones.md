# Bitácora de decisiones del tutor

Registro de las decisiones de diseño del tutor: qué se decidió, cuándo, con qué evidencia y si está confirmado. Una decisión «propuesta» se vuelve «confirmada» cuando el autor la aprueba (las decisiones 4 a 11 se confirmaron el 21 de diciembre de 2026, tras revisar la demostración del cuaderno 11); una vez congelada la versión `v1.0`, no se cambia sin una nueva entrada.

| N.º | Fecha | Decisión | Evidencia | Estado |
|---|---|---|---|---|
| 1 | 2026 | Batería v4 en tres particiones: desarrollo (200), validación (80) y evaluación final (120). Todo ajuste se hace en desarrollo; la evaluación final se usa una sola vez (en 2026-12-24 se precisó: tres ejecuciones seguidas sin cambios; la primera es la oficial) | Diseño de evaluación (README, sección 7) | Confirmada |
| 2 | 2026 | Buscador: BM25 con expansión supervisada + e5-small, α = 0,7 | Sprint `embeddings-contextuales`: Recall@5 = 0,755 | Confirmada |
| 3 | 2026-12-17 | Plantilla del tutor v0.4 (v0.3 + regla de brevedad) | Sprint 09, piloto: respuestas cortadas de 63 a 21 (con penalización 1,1 y 1200 tokens) | Confirmada |
| 4 | 2026-12-17 | 3 fichas en el contexto | Sprint 09: elegido por validación cruzada anidada en los 5 pliegues para Gemma 3 4B y 12B | Confirmada el 2026-12-21 |
| 5 | 2026-12-17 | Resolver en una llamada aparte, con el cálculo en Python | Sprint 10: cuando Python y el modelo discreparon, Python acertó en 100 de 112 casos | Confirmada el 2026-12-21 |
| 6 | 2026-12-17 | Voto de 5 soluciones (temperatura 0,7) | Sprint 10: Gemma 3 12B de 0,706 a 0,839 (p de Holm = 0,002); Llama 3.1 8B de 0,544 a 0,689 (p de Holm = 0,006) | Confirmada el 2026-12-21 |
| 7 | 2026-12-17 | Responder solo con al menos 4 de 5 soluciones de acuerdo; si no, derivar al docente | Sprint 10: Gemma 3 12B responde el 81 %, con exactitud 0,918; errores que llegan al estudiante de 16,1 a 6,7 por cada 100 preguntas | Confirmada el 2026-12-21 |
| 8 | 2026-12-18 | Modelo principal: Gemma 3 12B; respaldo: Llama 3.3 70B | Sprint 10: 0,839 frente a 0,861, con un costo unas 6 veces menor (0,71 frente a 4,51 dólares por cada 1000 consultas); Gemma 3 12B puede ejecutarse en un equipo propio con tarjeta gráfica | Confirmada el 2026-12-21 |
| 9 | 2026-12-18 | Proveedor fijo para el modelo principal (DeepInfra), sin cambio automático; si falla, se usa el modelo de respaldo | Sprint 10: NextBit falló en 8 de 9 consultas de Gemma 3 12B | Confirmada el 2026-12-21 |
| 10 | 2026-12-18 | Mensaje al estudiante con `ensenar_v0.2` (no escribe la respuesta, la fórmula ni el texto de la alternativa correcta) | Sprint 10: mensajes que revelan la respuesta, 2 de 22 con v0.1 y 1 de 22 con v0.2 | Confirmada el 2026-12-21 (se revisa el día 3) |
| 11 | 2026-12-20 | Mensajes fijos para abstenerse (fuera del tema) y para derivar al docente | Seguridad pedagógica: un mensaje fijo no puede contener errores de física | Confirmada el 2026-12-21 |
| 12 | 2026-12-23 | Consultas sin alternativas: resolvedor propio y voto por valor (tolerancia 2 %) | Cuaderno 12, desarrollo, 119 preguntas: 0,630 sin alternativas frente a 0,815 con ellas; con al menos 4 de 5 votos responde el 63,9 %, con exactitud 0,882 (7,6 errores por cada 100) | Confirmada el 2026-12-25 |
| 13 | 2026-12-23 | Sin alternativas, ignorar el signo cuando se pide una distancia, un tiempo o una rapidez | Recalculado con los registros del cuaderno 12, sin nuevas llamadas: aciertos de 75 a 80 de 119; errores respondidos de 9 a 8. La regla se eligió viendo estos mismos datos, así que la mejora puede ser optimista | Confirmada el 2026-12-25 (por comprobar en la evaluación final) |
| 14 | 2026-12-23 | Mensaje `ensenar_v0.3`: habla siempre como tutor y no menciona códigos de fichas; si escribe la respuesta, se redacta otra vez y, si persiste, se envía una guía general fija | Defectos observados en el cuaderno 11 (BAT-MPCL-012 y BAT-MRUV-015) | Confirmada el 2026-12-25; probada en una demostración, sin evaluación |
| 15 | 2026-12-23 | Fotos: el modelo solo transcribe, el estudiante confirma el texto y el tutor responde al texto confirmado. La imagen no va al registro; Gradio deja una copia temporal en el servidor | Separa los errores de lectura de los de razonamiento | Confirmada el 2026-12-25; probada en una demostración, sin evaluación |
| 16 | 2026-12-23 | Demostración con una web (Gradio) abierta desde Colab, con código de acceso; WhatsApp queda para después | Plazo de la presentación | Confirmada el 2026-12-23 |
| 17 | 2026-12-23 | Fotos: girar y recortar antes de leer, prompt `transcribir_v0.2` (alternativas en columnas, tachas) y dos lecturas que se comparan | Con v0.1, una foto de costado con tres ejercicios se transcribió mezclando alternativas de dos ejercicios y sin los datos del enunciado. Con v0.2, girada y recortada, se leyó completa. Limitación: tres lecturas de una misma figura dieron tres descripciones distintas, y la comparación no revisa la figura | Confirmada el 2026-12-25; probada en una demostración, sin evaluación |
| 18 | 2026-12-23 | Control del mensaje: una alternativa numérica cuenta como revelada solo si aparece con unidad o tras «=» o «es»; se guardan los mensajes rechazados | En una prueba con respuesta «3 s» se rechazaron dos mensajes y salió la guía general; el control confundía el paso «3.» con la respuesta | Confirmada el 2026-12-25 |

## Pendiente de decidir

- Forma final de la OE1 (con el docente), antes de la evaluación final.
- Fecha exacta de la evaluación final: prevista para la primera quincena de febrero de 2027, después de congelar `v1.0`.
