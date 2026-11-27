"""Búsqueda densa con embeddings (comparación por significado y no por palabras exactas).

Codificador disponible sin conexión a Hugging Face:
  - «spacy_es_lg»: vectores de palabras en español de spaCy (es_core_news_lg, 300 dimensiones,
    500 000 palabras). El vector de un texto es el promedio de los vectores de sus palabras, ponderado
    o no por el IDF del corpus. Son embeddings ESTÁTICOS: cada palabra tiene un solo vector, sin contexto.

Codificador opcional (requiere `sentence-transformers` y acceso a Hugging Face, p. ej. en Google Colab):
  - «st:<modelo>», por ejemplo «st:intfloat/multilingual-e5-small»: embeddings CONTEXTUALES de frase.

Regla anti-fuga: el IDF de la ponderación se calcula SOLO con el corpus; los vectores de palabras son
preentrenados por terceros y nunca ven las preguntas de la batería.

Instalación del modelo de spaCy (se descarga de GitHub):
  pip install https://github.com/explosion/spacy-models/releases/download/es_core_news_lg-3.8.0/es_core_news_lg-3.8.0-py3-none-any.whl
"""
from __future__ import annotations

import math
import re
from collections import Counter
from functools import lru_cache

import numpy as np

from .preprocesamiento import PALABRAS_VACIAS, normalizar

_PALABRA = re.compile(r"[a-záéíóúñü]+")


def palabras(texto: str) -> list[str]:
    """Palabras en minúscula (con tildes, porque así están los vectores) sin palabras vacías."""
    return [p for p in _PALABRA.findall((texto or "").lower()) if normalizar(p) not in PALABRAS_VACIAS]


@lru_cache(maxsize=1)
def _spacy():
    import spacy
    return spacy.load("es_core_news_lg", exclude=["parser", "ner", "tagger", "morphologizer",
                                                  "attribute_ruler", "lemmatizer", "senter"])


class CodificadorEstatico:
    """Promedio (opcionalmente ponderado por IDF) de vectores de palabras de spaCy."""

    def __init__(self, ponderacion: str = "idf"):
        assert ponderacion in ("media", "idf")
        self.ponderacion = ponderacion
        self.nlp = _spacy()

    def ajustar(self, textos_corpus: list[str]) -> "CodificadorEstatico":
        docs = [set(palabras(t)) for t in textos_corpus]
        self.n = len(docs)
        self.df = Counter(p for d in docs for p in d)
        return self

    def _peso(self, p: str) -> float:
        if self.ponderacion == "media":
            return 1.0
        return math.log((self.n + 1) / (self.df.get(p, 0) + 1)) + 1.0

    def codificar(self, textos: list[str]) -> np.ndarray:
        salida = np.zeros((len(textos), self.nlp.vocab.vectors.shape[1]), dtype=np.float32)
        for i, t in enumerate(textos):
            vs, ws = [], []
            for p in palabras(t):
                lex = self.nlp.vocab[p]
                if lex.has_vector:
                    vs.append(lex.vector); ws.append(self._peso(p))
            if vs:
                v = np.average(np.asarray(vs), axis=0, weights=ws)
                salida[i] = v / (np.linalg.norm(v) + 1e-9)
        return salida


class CodificadorFrases:
    """Embeddings contextuales con sentence-transformers (opcional; necesita Hugging Face)."""

    def __init__(self, modelo: str):
        from sentence_transformers import SentenceTransformer
        self.modelo = modelo
        self.m = SentenceTransformer(modelo)
        self.e5 = "e5" in modelo

    def ajustar(self, textos_corpus: list[str]) -> "CodificadorFrases":
        return self

    def codificar(self, textos: list[str], consulta: bool = False) -> np.ndarray:
        if self.e5:
            textos = [("query: " if consulta else "passage: ") + t for t in textos]
        return self.m.encode(textos, normalize_embeddings=True, show_progress_bar=False)


def codificador(nombre: str, ponderacion: str = "idf"):
    if nombre == "spacy_es_lg":
        return CodificadorEstatico(ponderacion)
    if nombre.startswith("st:"):
        return CodificadorFrases(nombre[3:])
    raise ValueError(nombre)


class BuscadorDenso:
    """Similitud coseno entre el embedding de la consulta y el de cada ficha."""

    def __init__(self, cod):
        self.cod = cod

    def ajustar(self, ids: list[str], textos: list[str]) -> "BuscadorDenso":
        self.ids = list(ids)
        self.cod.ajustar(textos)
        self.docs = self.cod.codificar(textos)
        return self

    def puntuar(self, consulta: str) -> np.ndarray:
        if isinstance(self.cod, CodificadorFrases):
            q = self.cod.codificar([consulta], consulta=True)[0]
        else:
            q = self.cod.codificar([consulta])[0]
        return self.docs @ q
