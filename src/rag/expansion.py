"""Expansión supervisada de las fichas con preguntas de entrenamiento (estilo «document expansion»).

Idea: el buscador falla cuando la pregunta usa palabras distintas a las de la ficha. Las preguntas de
ENTRENAMIENTO ya anotadas (desarrollo) muestran con qué palabras preguntan los estudiantes por cada ficha.
A cada ficha se le agrega, solo para buscar, el texto de las preguntas de entrenamiento que la tienen
como respuesta esperada. Al LLM se le sigue entregando la ficha original.

Regla anti-fuga (la misma del proyecto): no se usa ninguna pregunta de entrenamiento cuya similitud de
Jaccard con CUALQUIER pregunta que no sea de entrenamiento (la parte evaluada, validación o evaluación
final) supere el umbral (0,45). Las preguntas evaluadas nunca se agregan al índice.
"""
from __future__ import annotations

import re

import numpy as np


def palabras_jaccard(texto: str | None) -> set[str]:
    """Mismo tokenizado que src/preparar_ejemplos_d2.py."""
    return set(re.findall(r"\w+", (texto or "").lower()))


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def filtrar(entrenamiento, otras, umbral: float | None) -> tuple[list, dict]:
    """Preguntas de entrenamiento utilizables y la similitud máxima de cada una con las demás.

    `entrenamiento` y `otras`: DataFrames con columnas id y enunciado.
    """
    otras_p = [palabras_jaccard(t) for t in otras.enunciado]
    jmax = {}
    for r in entrenamiento.itertuples():
        p = palabras_jaccard(r.enunciado)
        jmax[r.id] = max((jaccard(p, o) for o in otras_p), default=0.0)
    usar = [r for r in entrenamiento.itertuples() if umbral is None or jmax[r.id] <= umbral]
    return usar, jmax


def textos_expansion(ids_fichas: list[str], preguntas) -> list[str]:
    """Para cada ficha, la concatenación de los enunciados de entrenamiento que la tienen como relevante."""
    pos = {d: i for i, d in enumerate(ids_fichas)}
    salida = [[] for _ in ids_fichas]
    for r in preguntas:
        for u in r.unidades_relevantes:
            if u in pos:
                salida[pos[u]].append(r.enunciado)
    return [" ".join(s) for s in salida]


def minmax(x: np.ndarray) -> np.ndarray:
    rango = x.max() - x.min()
    return (x - x.min()) / rango if rango > 0 else np.zeros_like(x, dtype=float)
