"""Chatbot tutor completo: consulta → buscador (BM25 + expansión + e5) → plantilla del tutor → LLM (Llama).

Piezas:
  - Recuperador      : el buscador adoptado en el sprint de embeddings contextuales
                       (α·minmax(BM25 + expansión supervisada) + (1 − α)·minmax(e5-small), α = 0,7).
  - Plantilla        : lee prompts/tutor_v0.2*.txt y la separa en mensaje de sistema y de usuario.
  - ClienteLLM       : cualquier API compatible con OpenAI (OpenRouter por defecto). Registra tokens,
                       latencia y costo de cada llamada.
  - ClienteOllama    : modelo en el propio equipo (Ollama, API nativa con los mismos parámetros que la API).
  - ClienteSimulado  : respuestas falsas, para probar todo el flujo sin API ni costo.
  - Chatbot          : une las piezas; `responder(consulta, modelo, con_rag)`.

Al LLM se le entrega la ficha ORIGINAL (su index_text); la expansión con preguntas solo sirve para buscar.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi

from rag.expansion import minmax, textos_expansion
from rag.preprocesamiento import tokens_raices

# Configuración del buscador adoptado (sprints «arquitectura de búsqueda» y «embeddings contextuales»)
BM25_CFG = dict(k1=4.0, b=0.1, peso_titulo=2, ejemplos="sin_enunciado")
DENSO_CFG = dict(modelo="intfloat/multilingual-e5-small", ejemplos="completos")
ALPHA = 0.7
K_CONTEXTO = 5
# Límite de salida. En el piloto, 900 cortó 3 de 24 respuestas (razonamientos largos sin RAG y un bucle del 8B).
MAX_TOKENS = 2000


# ---------------------------------------------------------------- textos

def preparar_textos(corpus: list[dict], peso_titulo: int, ejemplos: str) -> list[str]:
    """Mismo tratamiento que experiments/optimizacion_hiperparametros (título repetido, ejemplos sin enunciado)."""
    salida = []
    for c in corpus:
        lineas = c["index_text"].split("\n")
        if ejemplos == "sin_enunciado" and c.get("tipo") == "ejemplo":
            lineas = [l for l in lineas if not l.startswith("Problema:")]
        salida.append("\n".join([lineas[0]] * peso_titulo + lineas[1:]))
    return salida


def formatear_consulta(enunciado: str, alternativas: dict | None = None) -> str:
    """Enunciado y, si las hay, alternativas «A) …» en líneas aparte (así las ve el LLM)."""
    if not alternativas:
        return enunciado
    return enunciado + "\n" + "\n".join(f"{k}) {v}" for k, v in sorted(alternativas.items()))


def armar_contexto(fichas: list[dict]) -> str:
    return "\n\n".join(f"[{f['id']}] {f['index_text']}" for f in fichas)


# ---------------------------------------------------------------- buscador

class CodificadorE5:
    """Embeddings contextuales normalizados (requiere sentence-transformers; en Colab)."""

    def __init__(self, modelo: str = DENSO_CFG["modelo"]):
        from sentence_transformers import SentenceTransformer
        self.modelo, self.m = modelo, SentenceTransformer(modelo)

    def __call__(self, textos: list[str], tipo: str) -> np.ndarray:
        if "e5" in self.modelo:
            textos = [f"{tipo}: {t}" for t in textos]
        return np.asarray(self.m.encode(list(textos), batch_size=32, normalize_embeddings=True, show_progress_bar=False))


class CodificadorPrueba:
    """Sustituto local sin Hugging Face (embeddings estáticos de spaCy); solo para pruebas del flujo."""

    def __init__(self):
        from rag.denso import CodificadorEstatico
        self.modelo, self.m, self.ajustado = "spacy-estatico (PRUEBA)", CodificadorEstatico("idf"), False

    def __call__(self, textos, tipo):
        if not self.ajustado:
            self.m.ajustar(textos); self.ajustado = True
        return self.m.codificar(textos)


class Recuperador:
    """α·minmax(BM25 sobre ficha + preguntas de entrenamiento) + (1 − α)·minmax(coseno e5)."""

    def __init__(self, corpus: list[dict], preguntas_expansion, codificador, alpha: float = ALPHA):
        self.corpus, self.ids, self.alpha, self.cod = corpus, [c["id"] for c in corpus], alpha, codificador
        base = preparar_textos(corpus, BM25_CFG["peso_titulo"], BM25_CFG["ejemplos"])
        exp = textos_expansion(self.ids, preguntas_expansion)
        textos = [b + "\n" + x for b, x in zip(base, exp)]
        self.bm25 = BM25Okapi([tokens_raices(t) or ["_vacio_"] for t in textos], k1=BM25_CFG["k1"], b=BM25_CFG["b"])
        self.D = codificador(preparar_textos(corpus, 1, DENSO_CFG["ejemplos"]), "passage")
        self.n_expansion = len(preguntas_expansion)

    def puntuar(self, consulta: str) -> np.ndarray:
        s_bm = np.asarray(self.bm25.get_scores(tokens_raices(consulta)), dtype=float)
        s_de = self.D @ self.cod([consulta], "query")[0]
        return self.alpha * minmax(s_bm) + (1 - self.alpha) * minmax(s_de)

    def buscar(self, consulta: str, k: int = K_CONTEXTO) -> list[tuple[dict, float]]:
        s = self.puntuar(consulta)
        return [(self.corpus[i], float(s[i])) for i in np.argsort(-s, kind="stable")[:k]]


# ---------------------------------------------------------------- plantilla

@dataclass
class Plantilla:
    ruta: Path
    sistema: str = field(init=False)
    usuario: str = field(init=False)
    version: str = field(init=False)

    def __post_init__(self):
        texto = Path(self.ruta).read_text(encoding="utf-8")
        sis, usu = texto.split("[USUARIO]")
        self.sistema, self.usuario = sis.replace("[SISTEMA]", "").strip(), usu.strip()
        self.version = Path(self.ruta).stem

    def llenar(self, pregunta: str, contexto: str | None = None) -> tuple[str, str]:
        u = self.usuario.replace("{pregunta}", pregunta)
        if contexto is not None:
            u = u.replace("{contexto}", contexto)
        return self.sistema, u


# ---------------------------------------------------------------- respuesta del LLM

def _entero(s: str):
    """Un modelo en bucle puede escribir un número de miles de dígitos, que Python no convierte a entero:
    se lee como infinito y el resto del JSON (la alternativa) se conserva."""
    return int(s) if len(s) < 4000 else float("inf")


def interpretar(texto: str) -> tuple[dict, bool]:
    """JSON del tutor a partir del texto del LLM (tolera ```json … ``` y texto alrededor).

    Devuelve (respuesta normalizada, formato_ok). formato_ok = False si el JSON no sigue exactamente la
    plantilla (aunque se haya podido recuperar el contenido). Si no hay JSON legible (p. ej., respuesta
    truncada), la consulta cuenta como respuesta sin alternativa: no se descarta.
    """
    ok, d = True, None
    # Llama a veces escribe el carácter de control DEL (U+007F) donde quiere el punto de multiplicación «·»
    texto = (texto or "").replace("\x7f", "·")
    limpio = re.sub(r"^```(?:json)?|```$", "", (texto or "").strip(), flags=re.M).strip()
    try:
        d = json.loads(limpio, parse_int=_entero)
    except ValueError:
        m = re.search(r"\{.*\}", limpio, flags=re.S)
        try:
            d = json.loads(m.group(0), parse_int=_entero) if m else None
        except ValueError:
            d = None
    if not isinstance(d, dict):
        return dict(decision="responder", solucion_interna="", alternativa=None, mensaje_estudiante=texto or "", fuentes=[]), False
    # Llama a veces envuelve cada valor en una lista: {"decision": ["responder"], "alternativa": ["B"], …}.
    # Es JSON válido con otra forma: se recupera el contenido y se marca formato_ok = False.
    def plano(v):
        nonlocal ok
        if isinstance(v, list):
            ok = False
            v = " ".join(str(e) for e in v if e is not None) if v else None
        return v
    for campo in ("decision", "solucion_interna", "alternativa", "mensaje_estudiante"):
        d[campo] = plano(d.get(campo))
    decision = str(d.get("decision") or "").strip().lower()
    if decision not in ("responder", "abstener"):
        ok, decision = False, "abstener" if decision.startswith("abst") else "responder"
    alt = d.get("alternativa")
    alt = str(alt).strip().upper()[:1] if alt not in (None, "", "null") else None
    if alt is not None and alt not in "ABCDE":
        alt = None
    fuentes = d.get("fuentes") or []
    if not isinstance(fuentes, list):
        ok, fuentes = False, [fuentes]
    # Un modelo puede escribir un escape JSON inválido (p. ej. "\\uddac", un sustituto suelto); se reemplaza por "?"
    limpiar = lambda t: t.encode("utf-8", "replace").decode("utf-8")
    return dict(decision=decision, solucion_interna=limpiar(str(d.get("solucion_interna") or "").replace("\x7f", "·")), alternativa=alt,
                mensaje_estudiante=limpiar(str(d.get("mensaje_estudiante") or "").replace("\x7f", "·")),
                fuentes=[limpiar(str(f).strip("[] ")) for f in fuentes]), ok


# ---------------------------------------------------------------- clientes LLM

# USD por millón de tokens (entrada, salida). Respaldo si la API no informa el costo.
# Referencia: precios publicados en OpenRouter (diciembre de 2026); se registran tal como los cobra la API.
PRECIOS = {
    "meta-llama/llama-3.3-70b-instruct": (0.10, 0.32),
    "meta-llama/llama-3.1-8b-instruct": (0.02, 0.04),
    "meta-llama/llama-3.2-3b-instruct": (0.05, 0.33),
    "google/gemma-3-12b-it": (0.05, 0.15),
    "google/gemma-3-4b-it": (0.02, 0.07),
    "qwen/qwen3-8b": (0.05, 0.40),
}


class ClienteLLM:
    """API compatible con OpenAI. La clave se lee de la variable de entorno (nunca se escribe en archivos)."""

    def __init__(self, base_url: str = "https://openrouter.ai/api/v1", variable_clave: str = "OPENROUTER_API_KEY",
                 temperatura: float = 0.0, max_tokens: int = MAX_TOKENS, reintentos: int = 4, local: bool = False):
        """local=True: servidor propio compatible con OpenAI (p. ej., Ollama en http://localhost:11434/v1); costo 0."""
        from openai import OpenAI
        clave = "local" if local else os.environ.get(variable_clave)
        if not clave:
            raise RuntimeError(f"Falta la variable de entorno {variable_clave} (en Colab: Secrets).")
        self.c = OpenAI(base_url=base_url, api_key=clave, timeout=600 if local else 120)
        self.openrouter, self.local = "openrouter" in base_url, local
        self.temperatura, self.max_tokens, self.reintentos = temperatura, max_tokens, reintentos

    def generar(self, modelo: str, sistema: str, usuario: str, extra_body: dict | None = None, json_: bool = True,
                temperatura: float | None = None, semilla: int = 20261015, max_tokens: int | None = None) -> dict:
        """json_=False: texto libre (p. ej., el resolvedor con código). temperatura/semilla: para muestrear varias soluciones."""
        extra = {"usage": {"include": True}} if self.openrouter else {}
        extra.update(extra_body or {})
        formato = {"response_format": {"type": "json_object"}} if json_ else {}
        for intento in range(self.reintentos + 1):
            try:
                t = time.perf_counter()
                r = self.c.chat.completions.create(
                    model=modelo, temperature=self.temperatura if temperatura is None else temperatura,
                    max_tokens=max_tokens or self.max_tokens, seed=semilla, extra_body=extra, **formato,
                    messages=[{"role": "system", "content": sistema}, {"role": "user", "content": usuario}])
                lat = (time.perf_counter() - t) * 1000
                break
            except Exception as e:  # límite de velocidad, caída del proveedor, tiempo agotado…
                if intento == self.reintentos:
                    raise
                espera = 2 ** intento * 3
                print(f"  aviso: {type(e).__name__}; reintento en {espera} s")
                time.sleep(espera)
        u = r.usage
        te, ts = int(u.prompt_tokens or 0), int(u.completion_tokens or 0)
        costo = 0.0 if self.local else getattr(u, "cost", None)
        if costo is None:
            pe, ps = PRECIOS.get(modelo, (float("nan"), float("nan")))
            costo = (te * pe + ts * ps) / 1e6
        extra_r = getattr(r, "model_extra", None) or {}
        return dict(texto=r.choices[0].message.content or "", tokens_entrada=te, tokens_salida=ts, latencia_ms=round(lat),
                    costo_usd=float(costo), modelo_id_devuelto=r.model, proveedor=extra_r.get("provider"),
                    fin=r.choices[0].finish_reason)


class ClienteOllama:
    """Modelo en el propio equipo con Ollama, por su API nativa (/api/chat).

    La vía compatible con OpenAI de Ollama no recibe la penalización por repetición ni el tamaño de la ventana de
    contexto (por defecto pequeña): con ella, el modelo local no se generaba con los mismos parámetros que por la API.
    Aquí se pasan explícitamente: repeat_penalty, num_ctx, num_predict, temperatura y semilla. Costo 0.
    """

    def __init__(self, base_url: str = "http://localhost:11434", max_tokens: int = MAX_TOKENS, num_ctx: int = 8192,
                 temperatura: float = 0.0):
        self.base_url, self.max_tokens, self.num_ctx, self.temperatura = base_url.rstrip("/"), max_tokens, num_ctx, temperatura

    def generar(self, modelo: str, sistema: str, usuario: str, extra_body: dict | None = None, json_: bool = True,
                temperatura: float | None = None, semilla: int = 20261015, max_tokens: int | None = None) -> dict:
        import urllib.request
        extra = extra_body or {}
        opciones = dict(temperature=self.temperatura if temperatura is None else temperatura, seed=semilla,
                        num_predict=max_tokens or self.max_tokens, num_ctx=self.num_ctx,
                        repeat_penalty=extra.get("repetition_penalty", 1.0))
        cuerpo = dict(model=modelo, stream=False, options=opciones,
                      messages=[{"role": "system", "content": sistema}, {"role": "user", "content": usuario}])
        if json_:
            cuerpo["format"] = "json"
        pedido = urllib.request.Request(self.base_url + "/api/chat", data=json.dumps(cuerpo).encode(),
                                        headers={"Content-Type": "application/json"})
        t = time.perf_counter()
        with urllib.request.urlopen(pedido, timeout=1800) as r:
            d = json.loads(r.read())
        lat = (time.perf_counter() - t) * 1000
        ns = lambda k: d.get(k, 0) / 1e9   # duraciones en nanosegundos
        return dict(texto=d["message"]["content"] or "", tokens_entrada=int(d.get("prompt_eval_count", 0)),
                    tokens_salida=int(d.get("eval_count", 0)), latencia_ms=round(lat), costo_usd=0.0,
                    modelo_id_devuelto=d.get("model", modelo), proveedor="ollama (local)", fin=d.get("done_reason"),
                    segundos_lectura=round(ns("prompt_eval_duration"), 3), segundos_escritura=round(ns("eval_duration"), 3),
                    segundos_carga=round(ns("load_duration"), 3))


class ClienteSimulado:
    """Respuestas falsas y reproducibles (sin API): solo para verificar el flujo de punta a punta."""

    def generar(self, modelo: str, sistema: str, usuario: str, extra_body: dict | None = None, json_: bool = True,
                temperatura: float | None = None, semilla: int = 20261015, max_tokens: int | None = None) -> dict:
        rnd = random.Random(hashlib.sha256((modelo + usuario + (str(semilla) if temperatura else "")).encode()).hexdigest())
        if not json_:
            return self._texto_libre(rnd, modelo, sistema, usuario)
        ids = re.findall(r"^\[([A-Z]+-[A-Z]+-[A-Z]\d+)\]", usuario, flags=re.M)
        alternativas = re.findall(r"^([A-E])\) ", usuario, flags=re.M)
        abstener = not alternativas and rnd.random() < 0.7
        d = dict(decision="abstener" if abstener else "responder", solucion_interna="(simulado)",
                 alternativa=None if abstener else rnd.choice(alternativas or [None]),
                 mensaje_estudiante="Respuesta simulada. ¿Qué datos te da el problema?", fuentes=ids[:2])
        texto = json.dumps(d, ensure_ascii=False)
        if rnd.random() < 0.05:
            texto = "```json\n" + texto + "\n```"
        te, ts = len(sistema + usuario) // 4, len(texto) // 4
        pe, ps = PRECIOS.get(modelo, (0.0, 0.0))
        return dict(texto=texto, tokens_entrada=te, tokens_salida=ts, latencia_ms=rnd.randint(400, 2500),
                    costo_usd=(te * pe + ts * ps) / 1e6, modelo_id_devuelto=modelo + " (simulado)", proveedor="simulado", fin="stop")


    @staticmethod
    def _texto_libre(rnd, modelo, sistema, usuario):
        """Resolvedor simulado: a veces escribe código cuyo resultado coincide con una alternativa."""
        alternativas = dict(re.findall(r"^([A-E])\) (.*)$", usuario, flags=re.M))
        if not alternativas:
            texto = "No corresponde a cinemática (simulado).\nRESPUESTA: " + ("ABSTENER" if rnd.random() < 0.7 else "A")
        else:
            letra = rnd.choice(sorted(alternativas))
            num = re.findall(r"\d+(?:,\d+)?", alternativas[rnd.choice(sorted(alternativas))])
            codigo = (f"```python\nimport math\nresultado = {num[0].replace(',', '.')}\n```\n"
                      if num and "Python" in sistema and rnd.random() < 0.8 else "")
            texto = f"Planteamiento (simulado).\n{codigo}RESPUESTA: {letra}"
        te, ts = len(sistema + usuario) // 4, len(texto) // 4
        pe, ps = PRECIOS.get(modelo, (0.0, 0.0))
        return dict(texto=texto, tokens_entrada=te, tokens_salida=ts, latencia_ms=rnd.randint(400, 2500),
                    costo_usd=(te * pe + ts * ps) / 1e6, modelo_id_devuelto=modelo + " (simulado)", proveedor="simulado", fin="stop")


# ---------------------------------------------------------------- chatbot

class Chatbot:
    def __init__(self, recuperador: Recuperador | None, plantilla_rag: Plantilla, plantilla_sin_rag: Plantilla, cliente,
                 k: int = K_CONTEXTO):
        self.rec, self.p_rag, self.p_sin, self.cliente, self.k = recuperador, plantilla_rag, plantilla_sin_rag, cliente, k

    def responder(self, consulta: str, modelo: str, con_rag: bool = True) -> dict:
        top, contexto = [], None
        if con_rag:
            top = self.rec.buscar(consulta, self.k)
            contexto = armar_contexto([f for f, _ in top])
        sistema, usuario = (self.p_rag if con_rag else self.p_sin).llenar(consulta, contexto)
        g = self.cliente.generar(modelo, sistema, usuario)
        resp, formato_ok = interpretar(g["texto"])
        ids_ctx = [f["id"] for f, _ in top]
        return dict(**g, respuesta=resp, formato_ok=formato_ok, topk=[(f["id"], s) for f, s in top], contexto_final=ids_ctx,
                    prompt_hash=hashlib.sha256((sistema + "\n" + usuario).encode()).hexdigest()[:12],
                    plantilla=(self.p_rag if con_rag else self.p_sin).version)


def mostrar(r: dict) -> str:
    """Texto legible de una respuesta (para el notebook)."""
    d = r["respuesta"]
    lineas = [f"decisión: {d['decision']}   alternativa interna: {d['alternativa']}",
              f"fuentes citadas: {', '.join(d['fuentes']) or '—'}   contexto: {', '.join(r['contexto_final']) or '(sin RAG)'}",
              "", d["mensaje_estudiante"], "",
              f"[{r['modelo_id_devuelto']} · {r['tokens_entrada']}+{r['tokens_salida']} tokens · "
              f"{r['latencia_ms']} ms · US$ {r['costo_usd']:.6f}]"]
    return "\n".join(lineas)
