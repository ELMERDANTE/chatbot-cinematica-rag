"""Cálculo con Python para el tutor: el modelo plantea el problema y escribe el código; Python hace las cuentas.

Funciones:
  extraer_respuesta(texto) → letra (A–E), "ABSTENER" o None, a partir de la última línea «RESPUESTA: X»
  extraer_codigo(texto)    → código de los bloques ```python … ``` (concatenados) o None
  ejecutar_codigo(codigo)  → dict(ok, valores, error): ejecuta en un proceso aparte, aislado y con tiempo límite
  numeros_alternativa(t)   → lista de números de una alternativa («4,3 m/s» → [4.3]; «3î + 4ĵ» → [3, 4]) o None
  elegir_alternativa(valores, alternativas) → (letra o None, motivo): la alternativa que coincide con el resultado

Seguridad: el código viene de un modelo de lenguaje. Se ejecuta con el intérprete aislado (-I), en una carpeta
temporal, sin variables de entorno, con tiempo límite, y solo si importa módulos matemáticos (math, cmath,
fractions, decimal, numpy, sympy) y no usa funciones de archivos, del sistema ni introspección.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import tempfile

TIEMPO_LIMITE_S = 20
TOLERANCIA = 0.05          # error relativo máximo para aceptar una coincidencia (g = 9,8 frente a 10 da 2 %)
MODULOS_PERMITIDOS = {"math", "cmath", "fractions", "decimal", "numpy", "sympy"}
PROHIBIDO = re.compile(r"\b(open|exec|eval|compile|input|globals|locals|vars|getattr|setattr|delattr|breakpoint|"
                       r"__import__|memoryview)\s*\(|__\w+__|\bos\.|\bsys\.|\bsubprocess\b|\bsocket\b|\bshutil\b|\bpathlib\b")

# Versión de la lectura del resultado. Si cambia, las respuestas guardadas se vuelven a procesar (sin llamar a la API).
VERSION_CALCULO = 2
# v2 (tras el piloto): funciones de math disponibles sin importarlas; resultados anidados (listas, diccionarios de
# sympy.solve) y textos con número («420 m»); si no definió «resultado», se usa la última variable asignada.
_ENVOLTURA = r'''
import ast, json, math, re
_codigo = open(__RUTA__, encoding="utf-8").read()
_ns = {}
exec("import math\nfrom math import *", _ns)
exec(compile(_codigo, "<modelo>", "exec"), _ns)
_origen = "resultado"
if "resultado" not in _ns:
    _nombres = [t.id for n in ast.parse(_codigo).body if isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign))
                for t in (n.targets if isinstance(n, ast.Assign) else [n.target]) if isinstance(t, ast.Name)]
    _origen = ("ultima_variable:" + _nombres[-1]) if _nombres else None
    _r = _ns.get(_nombres[-1]) if _nombres else None
else:
    _r = _ns["resultado"]
def _num(v):
    try:
        c = complex(v)
        return c.real if abs(c.imag) < 1e-9 * max(1.0, abs(c.real)) else None
    except Exception:
        return None
def _aplanar(v, prof=0):
    if prof > 4:
        return [None]
    if isinstance(v, str):
        t = re.sub(r"(\d),(\d)", r"\1.\2", v.replace("−", "-"))
        nums = re.findall(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", t)
        return [float(x) for x in nums] if nums and not re.fullmatch(r"\s*[A-E]\s*", v) else [None]
    if isinstance(v, dict):
        return [x for w in v.values() for x in _aplanar(w, prof + 1)]
    if hasattr(v, "__iter__") and not hasattr(v, "free_symbols"):
        try:
            return [x for w in list(v) for x in _aplanar(w, prof + 1)]
        except Exception:
            pass
    return [_num(v)]
_vals = _aplanar(_r) if _origen else None
print("@@RESULTADO@@" + json.dumps({"hay": _origen is not None, "origen": _origen, "valores": _vals, "texto": str(_r)[:200]}))
'''


def extraer_respuesta(texto: str) -> str | None:
    """Última «RESPUESTA: X» del texto (X = A–E o ABSTENER)."""
    m = re.findall(r"RESPUESTA\s*(?:FINAL)?\s*[:：]\s*\**\s*\(?\s*(ABSTENER|[A-E])\b", texto or "", flags=re.I)
    return m[-1].upper() if m else None


def extraer_codigo(texto: str) -> str | None:
    bloques = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)```", texto or "", flags=re.S | re.I)
    bloques = [b for b in bloques if "resultado" in b or "=" in b]
    return "\n\n".join(bloques).strip() or None


def revisar_codigo(codigo: str) -> str | None:
    """Motivo por el que el código no se ejecuta, o None si es aceptable."""
    for m in re.finditer(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w., ]+))", codigo, flags=re.M):
        nombres = [m.group(1)] if m.group(1) else [n.strip().split(" as ")[0] for n in m.group(2).split(",")]
        for n in nombres:
            if n.split(".")[0] not in MODULOS_PERMITIDOS:
                return f"módulo no permitido: {n}"
    p = PROHIBIDO.search(codigo)
    return f"instrucción no permitida: {p.group(0)}" if p else None


def ejecutar_codigo(codigo: str | None, tiempo_limite: int = TIEMPO_LIMITE_S) -> dict:
    if not codigo:
        return dict(ok=False, valores=None, error="sin código")
    motivo = revisar_codigo(codigo)
    if motivo:
        return dict(ok=False, valores=None, error=motivo)
    with tempfile.TemporaryDirectory() as tmp:
        ruta = os.path.join(tmp, "codigo.py")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(codigo)
        envoltura = _ENVOLTURA.replace("__RUTA__", repr(ruta))
        try:
            s = subprocess.run([sys.executable, "-I", "-c", envoltura], cwd=tmp, capture_output=True, text=True,
                               timeout=tiempo_limite, env={"PATH": os.environ.get("PATH", "")})
        except subprocess.TimeoutExpired:
            return dict(ok=False, valores=None, error="tiempo agotado")
    linea = [l for l in s.stdout.splitlines() if l.startswith("@@RESULTADO@@")]
    if s.returncode != 0 or not linea:
        err = (s.stderr.strip().splitlines() or ["error"])[-1]
        return dict(ok=False, valores=None, error=err[:200])
    d = json.loads(linea[-1][len("@@RESULTADO@@"):])
    if not d["hay"]:
        return dict(ok=False, valores=None, error="no definió «resultado»", origen=None)
    vals = d["valores"]
    if not vals or any(v is None or not math.isfinite(v) for v in vals):
        return dict(ok=False, valores=None, error=f"resultado no numérico: {d['texto'][:80]}", origen=d["origen"])
    return dict(ok=True, valores=vals, error=None, origen=d["origen"])


# ---------------------------------------------------------------- alternativas numéricas

_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
_SEGURO = {"sqrt": math.sqrt}


def _evaluar(expr: str) -> float | None:
    expr = expr.strip().rstrip("+-*/").strip()
    if not re.search(r"\d", expr):
        return None
    for e in (expr, expr.strip("()")):                   # «(2; −2; 4)» deja paréntesis sueltos
        try:
            v = eval(e, {"__builtins__": {}}, _SEGURO)   # solo dígitos, operadores, paréntesis y sqrt (filtrado antes)
            return float(v) if isinstance(v, (int, float)) and math.isfinite(v) else None
        except Exception:
            continue
    return None


def _normalizar(t: str) -> str:
    t = t.replace("−", "-").replace("–", "-").replace("×", "*").replace("·", "*").replace("÷", "/")
    t = re.sub(r"(\d),(\d)", r"\1.\2", t)                                   # coma decimal
    # exponentes: tras un número son potencias (10³); tras una letra son de la unidad (m/s²) y se descartan
    t = re.sub(r"([\d)])\s*([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)", lambda m: m.group(1) + "**" + m.group(2).translate(_SUP), t)
    t = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+", "", t)
    t = re.sub(r"(\d)\s(\d{3})\b", r"\1\2", t)                              # separador de miles: 27 000
    t = t.replace("π", "(3.141592653589793)").replace("√", "sqrt")
    t = re.sub(r"sqrt\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", t)
    t = re.sub(r"(\d|\))\s*(sqrt|\()", r"\1*\2", t)                          # 2π → 2*(π); 2√3 → 2*sqrt(3)
    return t


def numeros_alternativa(texto: str) -> list[float] | None:
    """Números que expresa una alternativa (ignora unidades). None si no hay ninguno."""
    if texto is None:
        return None
    t = _normalizar(str(texto))
    if re.search(r"[îĵk̂]", t):                                               # vector por componentes
        comps = re.findall(r"([+-]?\s*[\d.*/()sqrt]*?\d[\d.*/()sqrt]*)\s*([îĵ]|k̂)", t)
        vals = [_evaluar(c.replace(" ", "")) for c, _ in comps]
        return vals if vals and all(v is not None for v in vals) else None
    trozos = re.findall(r"[-+]?(?:[\d.()]|sqrt|\*\*-?|\*|/|\s)+", t)
    vals = [v for v in (_evaluar(x) for x in trozos) if v is not None]
    return vals or None


def _error(r: list[float], a: list[float]) -> float:
    num = math.sqrt(sum((x - y) ** 2 for x, y in zip(r, a)))
    return num / max(math.sqrt(sum(y * y for y in a)), 1e-9)


def elegir_alternativa(valores: list[float] | None, alternativas: dict | None) -> tuple[str | None, str]:
    """La alternativa que coincide con el resultado de Python, si es única y está dentro de la tolerancia."""
    if not valores or not alternativas:
        return None, "sin resultado o sin alternativas"
    nums = {k: numeros_alternativa(v) for k, v in alternativas.items()}
    nums = {k: v for k, v in nums.items() if v is not None}     # «N. A.», «No se puede determinar» quedan fuera
    if len(nums) < 3:
        return None, "alternativas no numéricas"
    candidatos = [valores]
    if len(valores) > 1 and all(len(v) == 1 for v in nums.values()):
        candidatos = [[v] for v in valores]               # p. ej., las dos raíces de una ecuación cuadrática
    for absoluto in (False, True):
        elegidas = set()
        for c in candidatos:
            errores = sorted((_error([abs(x) for x in c] if absoluto else c, [abs(y) for y in a] if absoluto else a), k)
                             for k, a in nums.items() if len(a) == len(c))
            if not errores or errores[0][0] > TOLERANCIA:
                continue
            if len(errores) > 1 and errores[1][0] <= TOLERANCIA and errores[1][0] < 2 * errores[0][0]:
                return None, "ambigua (dos alternativas cercanas)"
            elegidas.add(errores[0][1])
        if len(elegidas) == 1:
            return elegidas.pop(), "coincide" + (" en valor absoluto" if absoluto else "")
        if len(elegidas) > 1:
            return None, "ambigua (varios valores coinciden con distintas alternativas)"
    return None, "ninguna alternativa coincide"
