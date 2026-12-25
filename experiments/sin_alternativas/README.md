# Preguntas sin alternativas (día 2 del tutor)

Notebook (Google Colab): [`notebooks/12_sin_alternativas.ipynb`](../../notebooks/12_sin_alternativas.ipynb).

## Pregunta

¿Resuelve bien el tutor cuando el estudiante no escribe alternativas?

## Diseño

- **Preguntas:** las 119 de práctica de la partición de desarrollo cuya clave es un solo número (sin vectores ni varios valores) y que tienen al menos 3 alternativas numéricas. Se les quitan las alternativas y se agrega la unidad pedida, tomada del texto de la clave («(Da el resultado en m/s.)»).
- **Tutor:** el de `src/rag/tutor.py` con su configuración (`ConfigTutor`): Gemma 3 12B con proveedor fijo, 3 fichas, 5 soluciones con temperatura 0,7 y umbral de 4 votos. Sin alternativas usa el prompt `resolver_abierto_v0.1` y vota sobre el valor: dos soluciones coinciden si sus resultados difieren menos de 2 %. El valor de cada solución es el de Python; si no hay código válido, el de su línea «RESULTADO: …».
- **Buscador:** el mismo por pliegue de los sprints 09 y 10 (expansión sin las preguntas del pliegue).
- **Calificación:** el valor votado es correcto si difiere de la clave en 2 % o menos.
- **Comparación pareada** con el modo con alternativas en las mismas preguntas: el brazo `voto_py` de Gemma 3 12B del sprint 10 (mismos contextos, temperatura y número de soluciones). McNemar exacto e intervalo bootstrap.
- Validación y evaluación final no se usan. Verificación de cero fugas: `verificar_fugas.py`.

## Resultados

Pendientes de la ejecución en Colab.
