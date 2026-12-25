# data/corpus/

Base de conocimiento del sistema RAG — **versión v5.1 (136 fichas)**.

| Archivo | Contenido |
|---|---|
| `processed/corpus_v5_1.jsonl` | Una ficha por línea: `id`, `tipo` (teoría / procedimiento / ejemplo), `nivel`, `titulo`, contenido, `ecuaciones`, `condiciones`, `errores_frecuentes`, `fuente` (libro, capítulo y páginas) e `index_text` (texto que se indexa). |
| `processed/corpus_v5_1_lectura.md` | La misma información en formato de lectura. |
| `variantes/expansion_agora.jsonl` | Variante de datos D2: para 48 fichas, hasta 5 problemas reales de Ágora de la reserva (no están en la batería), con su fuente y su similitud máxima con la batería. Solo se usa para indexar. |
| `variantes/expansion_agora_resumen.json` | Conteos de la expansión: 106 problemas en la reserva, 32 descartados por parecido, 74 aceptados. |
| `manifest.json` | Inventario con el hash SHA-256 de cada ficha y del archivo completo. |

| Subtema | Teoría | Procedimiento | Ejemplo | Total |
|---|---|---|---|---|
| MRU | 15 | 8 | 7 | 30 |
| MRUV | 16 | 7 | 8 | 31 |
| MVCL | 14 | 4 | 7 | 25 |
| MPCL | 15 | 6 | 7 | 28 |
| MCU | 12 | 4 | 6 | 22 |

## Origen y derechos

- **Elaboración:** las fichas son **síntesis elaboradas con asistencia de IA y revisadas por el autor**, a partir de *Física esencial* (Lumbreras Editores) y *Física: principios con aplicaciones* (Giancoli, 6.ª ed.). Citan los libros con capítulo y páginas en el campo `fuente`.
- **Ejemplos resueltos (35):** provienen de problemas resueltos de esos libros; cada ficha indica el libro y el capítulo en `fuente`.
- **Fichas nuevas en la v5.1:** se agregaron 3 fichas para cubrir vacíos detectados en el material de la academia.

## Regla de segmentación

Una ficha = una **unidad semántica completa** (55–146 palabras): una definición, una fórmula con el significado de sus variables, un procedimiento o un ejemplo con su solución. Nunca se separa una fórmula de su significado ni un problema de su solución. Cada ficha se indexa como un fragmento, sin volver a partirla.

## Validación

- **Estado:** todas las fichas tienen `estado_validacion = pendiente`.
- **Validación prevista:** el corpus se valida por juicio de expertos independientes del investigador (exactitud, claridad, pertinencia y nivel) antes de congelarse.
