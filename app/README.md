# app/

Interfaz web de demostración del tutor (Gradio).

| Archivo | Función |
|---|---|
| `web.py` | Página: texto o foto, girar y recortar, confirmación del texto, guía y panel técnico para el docente |

Código que usa: `src/rag/tutor.py` (respuesta) y `src/rag/foto.py` (transcripción). Se abre con `notebooks/13_prototipo_web.ipynb` en Google Colab; requiere `OPENROUTER_API_KEY` en Secrets y, para usar el mismo buscador de los sprints, la batería completa (privada).

- `modo_docente=True` muestra la solución interna: es para la exposición. Con estudiantes, `False`.
- El registro de consultas se guarda en `experiments/tutor/privado/`, excluido de GitHub. No incluye la imagen, pero Gradio deja una copia temporal de cada foto en `/tmp/gradio` hasta que se borra la sesión de Colab. Debe resolverse antes del piloto con estudiantes.
- Es una demostración: no usa las particiones de validación ni de evaluación final para medir.
