"""Tutor de cinemática: el sistema completo que responde a un estudiante (versión candidata a v1.0).

Une en una sola función lo que se evaluó por separado en los sprints 09 y 10:

  1. Buscar      las k fichas del curso más relevantes (BM25 + e5, con expansión de preguntas de desarrollo).
  2. Resolver    n soluciones en paralelo (temperatura 0,7); en cada una el modelo plantea el problema y escribe
                 el cálculo en Python, que se ejecuta aislado (src/rag/calculo.py).
  3. Votar       gana la alternativa (o el valor, si la consulta no trae alternativas) con más soluciones de acuerdo.
  4. Decidir     abstenerse si la consulta no es del tema; derivar al docente si el acuerdo es menor que el umbral;
                 responder en otro caso.
  5. Enseñar     una segunda llamada redacta la guía para el estudiante a partir de la solución ganadora
                 (pasos, fuentes y una pregunta orientadora, sin dar la respuesta).
  6. Registrar   todo lo anterior en una línea JSON por consulta (para la evaluación y el piloto).

Uso:
    from rag.tutor import Tutor
    tutor = Tutor.construir()                       # o Tutor.construir(simulado=True) para probar sin API
    r = tutor.responder("Un auto parte del reposo ...", alternativas={"A": "10 m", ...})
    print(r["mensaje"])

La configuración se fija en ConfigTutor y se guarda con cada registro (hash), para saber qué versión respondió.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from pathlib import Path

import pandas as pd

from rag.calculo import elegir_alternativa, ejecutar_codigo, extraer_codigo, extraer_respuesta, numeros_alternativa
from rag.chatbot import (ALPHA, DENSO_CFG, ClienteLLM, ClienteSimulado, CodificadorE5, CodificadorPrueba, Plantilla,
                         Recuperador, armar_contexto, formatear_consulta)
from rag.expansion import filtrar
from rag.foto import leer_json

RAIZ = Path(__file__).resolve().parents[2]
VERSION_TUTOR = "1.0-candidata.3"   # .2: mensaje v0.3 con control y reintento; magnitudes positivas; prototipo web

MENSAJE_DERIVAR = ("Esta pregunta conviene revisarla con tu profesor: no tengo suficiente seguridad en la solución y "
                   "prefiero no darte una guía que podría confundirte. Llévala a la próxima clase o consúltala con tu docente.")
MENSAJE_ABSTENER = ("Solo puedo ayudarte con cinemática (MRU, MRUV, caída libre, tiro parabólico y movimiento circular) "
                    "usando el material del curso. Esta consulta no corresponde a esos temas; consúltala con tu profesor.")
# Se usa si, tras un reintento, el mensaje del modelo sigue escribiendo la respuesta (o llega vacío).
MENSAJE_GUIA_GENERAL = ("Vamos por partes:\n1. Anota los datos con sus unidades y lo que te piden hallar.\n"
                        "2. Identifica el tipo de movimiento: ¿la velocidad es constante o cambia?, ¿el movimiento es recto o circular?\n"
                        "3. Elige la ecuación que relaciona tus datos con la incógnita y sustituye con las unidades correctas.\n"
                        "4. Revisa si el resultado tiene sentido.\n\n¿Qué datos tienes y qué magnitud te piden hallar?")


@dataclass
class ConfigTutor:
    """Configuración del tutor. Los valores por defecto son los elegidos en los sprints 09 y 10 (ver docs/bitacora_decisiones.md)."""
    modelo: str = "google/gemma-3-12b-it"
    proveedor: list = field(default_factory=lambda: ["deepinfra"])   # proveedor fijo en OpenRouter, sin cambio automático
    modelo_respaldo: str = "meta-llama/llama-3.3-70b-instruct"        # si el principal falla
    proveedor_respaldo: list | None = None                            # None: el enrutamiento normal de OpenRouter
    k: int = 3                         # fichas (elegido en los 5 pliegues para Gemma en el sprint 09)
    muestras: int = 5                  # soluciones por consulta
    temperatura: float = 0.7           # variación entre soluciones
    umbral_votos: int = 4              # mínimo de soluciones de acuerdo para responder; si no, se deriva al docente
    tolerancia_valor: float = 0.02     # sin alternativas: dos valores «coinciden» si difieren menos de 2 %
    penalizacion: float = 1.1          # repetition_penalty
    max_tokens_resolver: int = 1500
    max_tokens_mensaje: int = 600
    prompt_resolver: str = "resolver_py_v0.1"
    prompt_resolver_abierto: str = "resolver_abierto_v0.1"   # consultas sin alternativas
    prompt_mensaje: str = "ensenar_v0.3"
    prompt_seguimiento: str = "seguimiento_v0.1"   # turnos siguientes de la conversación
    max_tokens_seguimiento: int = 500
    reintentos_mensaje: int = 1        # nuevas redacciones si el mensaje escribe la respuesta
    magnitudes_positivas: bool = True  # sin alternativas: ignora el signo si se pide una distancia, un tiempo o una rapidez
    semilla: int = 20261015

    def hash(self) -> str:
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True).encode()).hexdigest()[:12]


# ---------------------------------------------------------------- piezas

def construir_recuperador(simulado: bool = False, umbral_jaccard: float = 0.45) -> Recuperador:
    """Buscador del tutor: fichas del corpus + expansión con las preguntas respondibles de DESARROLLO (las mismas del
    chatbot del sprint 08), descartando las que se parecen demasiado (Jaccard > 0,45) a preguntas de validación o de
    la evaluación final. Usa la batería completa si está en data/bateria/privado/; si no, la pública."""
    privada = RAIZ / "data/bateria/privado/bateria_v4_completa.jsonl"
    ruta = privada if privada.exists() else RAIZ / "data/bateria/bateria_v4_publica.jsonl"
    bat = pd.DataFrame([json.loads(l) for l in open(ruta, encoding="utf-8")])
    bat = bat[bat.enunciado.fillna("").ne("")]
    entren = bat[(bat.particion == "desarrollo") & bat.respondible]
    usar, _ = filtrar(entren, bat[~bat.id.isin(entren.id)], umbral_jaccard)
    corpus = [json.loads(l) for l in open(RAIZ / "data/corpus/processed/corpus_v5_1.jsonl", encoding="utf-8")]
    cod = CodificadorPrueba() if simulado else CodificadorE5(DENSO_CFG["modelo"])
    rec = Recuperador(corpus, usar, cod, ALPHA)
    rec.bateria_usada = "completa" if ruta == privada else "pública"
    return rec


def resolver_una(texto: str, alternativas: dict | None) -> dict:
    """Letra del modelo, ejecución del código y letra final (la de Python si coincide con una sola alternativa)."""
    """Sin alternativas, el valor que vota es el de Python; si no hay código válido, el de la línea «RESULTADO: …»."""
    letra_modelo = extraer_respuesta(texto)
    out = dict(letra_modelo=letra_modelo, codigo=False, py_ok=False, py_error=None, py_valores=None, letra_py=None,
               letra_final=letra_modelo, fuente_final="modelo", valores=None)
    if letra_modelo == "ABSTENER":
        return out
    codigo = extraer_codigo(texto)
    out["codigo"] = codigo is not None
    if codigo is not None:
        r = ejecutar_codigo(codigo)
        out.update(py_ok=r["ok"], py_error=r["error"], py_valores=r["valores"])
        if r["ok"] and alternativas:
            letra, _ = elegir_alternativa(r["valores"], alternativas)
            if letra:
                out.update(letra_py=letra, letra_final=letra, fuente_final="python")
        elif r["ok"]:
            out.update(valores=r["valores"], fuente_final="python")
    if not alternativas and out["valores"] is None:
        linea = re.findall(r"RESULTADO\s*[:：]\s*(.+)", texto or "", flags=re.I)
        if linea:
            out["valores"] = numeros_alternativa(linea[-1])
    return out


_CON_SENTIDO = re.compile(r"velocidad|aceleraci|desplazamiento|posici", re.I)
_PIDE = re.compile(r"¿|determin|calcul|hall|indique|encuentr|cu[aá]l|qu[eé]", re.I)


def pide_magnitud_positiva(consulta: str) -> bool:
    """¿La frase que pregunta pide una magnitud sin signo (distancia, altura, tiempo, rapidez…)? Si nombra una velocidad,
    aceleración, desplazamiento o posición, el signo puede importar y se conserva."""
    frases = [f for f in re.split(r"(?<=[.?!;])\s+", consulta or "") if _PIDE.search(f)]
    return not _CON_SENTIDO.search(frases[-1] if frases else consulta or "")


def votar_letras(soluciones: list[dict]) -> tuple[str | None, int, Counter]:
    """Alternativa más votada (en empate, la de la primera solución que la eligió). Las soluciones sin letra no votan."""
    c = Counter(s["letra_final"] for s in soluciones if s["letra_final"])
    if not c:
        return None, 0, c
    maximo = max(c.values())
    gana = next(s["letra_final"] for s in soluciones if s["letra_final"] and c[s["letra_final"]] == maximo)
    return gana, maximo, c


def coincide(s: dict, valores: tuple, tolerancia: float) -> bool:
    """¿El resultado de Python de esta solución coincide con `valores`?"""
    v = s.get("valores")
    return bool(v and len(v) == len(valores)
                and all(abs(a - b) <= tolerancia * max(abs(b), 1e-9) for a, b in zip(v, valores)))


def votar_valores(soluciones: list[dict], tolerancia: float) -> tuple[object, int, list]:
    """Sin alternativas: agrupa los resultados de Python que coinciden (error relativo ≤ tolerancia); ABSTENER es un grupo."""
    grupos = []   # [(representante, [índices])]
    for i, s in enumerate(soluciones):
        if s["letra_modelo"] == "ABSTENER":
            clave = "ABSTENER"
        elif s.get("valores"):
            clave = tuple(s["valores"])
        else:
            continue
        for g in grupos:
            if g[0] == clave or (clave != "ABSTENER" and g[0] != "ABSTENER" and len(g[0]) == len(clave) and all(
                    abs(a - b) <= tolerancia * max(abs(b), 1e-9) for a, b in zip(clave, g[0]))):
                g[1].append(i)
                break
        else:
            grupos.append((clave, [i]))
    if not grupos:
        return None, 0, []
    gana = max(grupos, key=lambda g: (len(g[1]), -g[1][0]))
    return gana[0], len(gana[1]), [(g[0], len(g[1])) for g in grupos]


# ---------------------------------------------------------------- tutor

class Tutor:
    def __init__(self, recuperador: Recuperador, cliente, config: ConfigTutor | None = None,
                 ruta_registro: str | Path | None = None):
        self.rec, self.cliente, self.cfg = recuperador, cliente, config or ConfigTutor()
        self.p_resolver = Plantilla(RAIZ / "prompts" / f"{self.cfg.prompt_resolver}.txt")
        self.p_resolver_abierto = Plantilla(RAIZ / "prompts" / f"{self.cfg.prompt_resolver_abierto}.txt")
        self.p_mensaje = Plantilla(RAIZ / "prompts" / f"{self.cfg.prompt_mensaje}.txt")
        self.p_seguimiento = Plantilla(RAIZ / "prompts" / f"{self.cfg.prompt_seguimiento}.txt")
        self.fichas_por_id = {f["id"]: f for f in self.rec.corpus}
        self.ruta_registro = Path(ruta_registro) if ruta_registro else None

    @classmethod
    def construir(cls, simulado: bool = False, config: ConfigTutor | None = None, ruta_registro=None) -> "Tutor":
        return cls(construir_recuperador(simulado), ClienteSimulado() if simulado else ClienteLLM(), config, ruta_registro)

    def _extra(self, respaldo: bool) -> dict:
        proveedor = self.cfg.proveedor_respaldo if respaldo else self.cfg.proveedor
        extra = {"repetition_penalty": self.cfg.penalizacion}
        if proveedor:
            extra["provider"] = {"order": proveedor, "allow_fallbacks": False}
        return extra

    def _generar(self, sistema, usuario, respaldo, **kw):
        modelo = self.cfg.modelo_respaldo if respaldo else self.cfg.modelo
        g = self.cliente.generar(modelo, sistema, usuario, extra_body=self._extra(respaldo), **kw)
        g["texto"] = g["texto"].encode("utf-8", "replace").decode("utf-8")
        return g

    def _resolver(self, sistema, usuario, alternativas, respaldo):
        def una(i):
            g = self._generar(sistema, usuario, respaldo, json_=False, temperatura=self.cfg.temperatura,
                              semilla=self.cfg.semilla + 1 + i, max_tokens=self.cfg.max_tokens_resolver)
            return dict(g, **resolver_una(g["texto"], alternativas))
        with ThreadPoolExecutor(max_workers=self.cfg.muestras) as ex:
            return list(ex.map(una, range(self.cfg.muestras)))

    def responder(self, consulta: str, alternativas: dict | None = None, historial: list | None = None,
                  id_consulta: str | None = None, extra_registro: dict | None = None) -> dict:
        """Responde una consulta. `historial` (turnos previos de la conversación) se incorpora más adelante.
        `extra_registro` agrega campos al registro (por ejemplo, el origen de la consulta: texto o foto)."""
        t0 = time.perf_counter()
        texto = formatear_consulta(consulta, alternativas)

        # 1. buscar
        top = self.rec.buscar(texto, self.cfg.k)
        fichas = [f for f, _ in top]
        contexto = armar_contexto(fichas)
        t_busqueda = time.perf_counter() - t0

        # 2. resolver (n soluciones en paralelo); si el modelo principal falla, todas con el de respaldo
        sistema, usuario = (self.p_resolver if alternativas else self.p_resolver_abierto).llenar(texto, contexto)
        respaldo = False
        try:
            soluciones = self._resolver(sistema, usuario, alternativas, respaldo=False)
        except Exception as e:   # noqa: BLE001 — cualquier falla del proveedor principal
            respaldo, error_principal = True, f"{type(e).__name__}: {str(e)[:150]}"
            soluciones = self._resolver(sistema, usuario, alternativas, respaldo=True)
        t_resolver = time.perf_counter() - t0 - t_busqueda
        if not alternativas and self.cfg.magnitudes_positivas and pide_magnitud_positiva(consulta):
            for s in soluciones:
                if s["valores"]:
                    s["valores"] = [abs(v) for v in s["valores"]]

        # 3. votar
        if alternativas:
            gana, votos, conteo = votar_letras(soluciones)
            detalle_votos = dict(conteo)
        else:
            gana, votos, grupos = votar_valores(soluciones, self.cfg.tolerancia_valor)
            detalle_votos = {("ABSTENER" if g == "ABSTENER" else str(list(g))): n for g, n in grupos}

        # 4. decidir
        if gana == "ABSTENER" and votos >= self.cfg.umbral_votos:
            decision = "abstener"
        elif gana is None or gana == "ABSTENER" or votos < self.cfg.umbral_votos:
            decision = "derivar"
        else:
            decision = "responder"

        # 5. enseñar
        mensaje, fuentes, revela, solucion, llamadas_msg, mensaje_general, rechazados = None, [], None, None, [], False, []
        if decision == "abstener":
            mensaje = MENSAJE_ABSTENER
        elif decision == "derivar":
            mensaje = MENSAJE_DERIVAR
        else:
            ganadora = next(s for s in soluciones if (s["letra_final"] == gana if alternativas else
                                                      coincide(s, gana, self.cfg.tolerancia_valor)))
            calc = f"Resultado calculado con Python: {ganadora['py_valores']}.\n" if ganadora["py_ok"] else ""
            final = f"Alternativa correcta: {gana}" if alternativas else f"Resultado final: {list(gana)}"
            # la letra que escribió el modelo antes de calcular puede no ser la que resultó del cálculo: se quita
            texto_sol = re.sub(r"^.*RESPUESTA\s*(?:FINAL)?\s*[:：].*$", "", ganadora["texto"], flags=re.M | re.I).strip()
            solucion = f"{texto_sol}\n\n{calc}{final}"
            s_msg, u_msg = self.p_mensaje.llenar(texto, contexto)
            u_msg = u_msg.replace("{solucion}", solucion)
            for intento in range(1 + self.cfg.reintentos_mensaje):
                aviso = ("\n\nIMPORTANTE: tu versión anterior escribía la respuesta. Redáctala de nuevo sin escribir el resultado."
                         if intento else "")
                g_msg = self._generar(s_msg, u_msg + aviso, respaldo, temperatura=0.3 * intento,
                                      semilla=self.cfg.semilla + 100 * intento, max_tokens=self.cfg.max_tokens_mensaje)
                llamadas_msg.append(g_msg)
                d = leer_json(g_msg["texto"]) or {}
                mensaje = limpiar_mensaje(d.get("mensaje_estudiante"))
                f = d.get("fuentes") or []
                fuentes = [str(x).strip("[] ") for x in (f if isinstance(f, list) else [f])]
                revela = (revela_alternativa(mensaje, str(alternativas.get(gana, "")), consulta) if alternativas
                          else revela_valor(mensaje, gana, consulta))
                if mensaje and not revela:
                    break
                rechazados.append(mensaje)
            else:
                mensaje, fuentes, mensaje_general = MENSAJE_GUIA_GENERAL, [], True
        t_total = time.perf_counter() - t0

        llamadas = soluciones + llamadas_msg
        r = dict(
            fecha=dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).isoformat(timespec="seconds"),
            version=VERSION_TUTOR, config_hash=self.cfg.hash(), id_consulta=id_consulta,
            consulta=consulta, alternativas=alternativas, decision=decision,
            alternativa=gana if alternativas and decision == "responder" else None,
            valor=list(gana) if not alternativas and decision == "responder" else None,
            votos=votos, de=self.cfg.muestras, detalle_votos=detalle_votos, mensaje=mensaje, fuentes=fuentes,
            fuentes_validas=set(fuentes) <= {f["id"] for f in fichas},
            revela_respuesta=False if mensaje_general else revela, redacciones=len(llamadas_msg), mensaje_general=mensaje_general, mensajes_rechazados=rechazados,
            fichas=[f["id"] for f in fichas], puntajes=[round(s, 4) for _, s in top],
            python_decidio=sum(s["fuente_final"] == "python" for s in soluciones),
            python_errores=[s["py_error"] for s in soluciones if s["codigo"] and not s["py_ok"]],
            modelo=self.cfg.modelo_respaldo if respaldo else self.cfg.modelo, uso_respaldo=respaldo,
            error_principal=error_principal if respaldo else None,
            proveedores=sorted({str(x.get("proveedor")) for x in llamadas}),
            cortadas=sum(x.get("fin") == "length" for x in llamadas),
            tokens_entrada=sum(x["tokens_entrada"] for x in llamadas), tokens_salida=sum(x["tokens_salida"] for x in llamadas),
            costo_usd=round(sum(x["costo_usd"] for x in llamadas), 6),
            segundos=dict(busqueda=round(t_busqueda, 2), resolver=round(t_resolver, 2),
                          mensaje=round(t_total - t_busqueda - t_resolver, 2), total=round(t_total, 2)),
            texto_consulta=texto, solucion_verificada=solucion,
            soluciones=[dict(letra=s["letra_final"], letra_modelo=s["letra_modelo"], fuente=s["fuente_final"], valores=s["valores"] or s["py_valores"], texto=s["texto"])
                        for s in soluciones], **(extra_registro or {}))
        if self.ruta_registro:
            self.ruta_registro.parent.mkdir(parents=True, exist_ok=True)
            with open(self.ruta_registro, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(r, ensure_ascii=False).encode("utf-8", "replace").decode("utf-8") + "\n")
        return r


    def seguir(self, r: dict, historial: list[dict], mensaje: str) -> dict:
        """Un turno siguiente de la conversación sobre la misma consulta.

        `r` es la respuesta del primer turno (tutor.responder); `historial`, la lista de turnos anteriores
        [{"rol": "estudiante" | "tutor", "texto": ...}]; `mensaje`, lo nuevo que escribe el estudiante.
        Si en el primer turno el tutor derivó o se abstuvo, repite ese mensaje fijo (no hay solución verificada).
        """
        t0 = time.perf_counter()
        if r["decision"] != "responder":
            return dict(mensaje=r["mensaje"], evaluacion=None, resuelto=False, fuentes=[], costo_usd=0.0,
                        segundos=0.0, revela_respuesta=None)
        contexto = armar_contexto([self.fichas_por_id[i] for i in r["fichas"] if i in self.fichas_por_id])
        texto_hist = "\n".join(f"{'Estudiante' if h['rol'] == 'estudiante' else 'Tutor'}: {h['texto']}" for h in historial)
        sistema, usuario = self.p_seguimiento.llenar(r["texto_consulta"], contexto)
        usuario = (usuario.replace("{solucion}", r["solucion_verificada"]).replace("{historial}", texto_hist)
                   .replace("{mensaje}", mensaje))
        g = self._generar(sistema, usuario, r["uso_respaldo"], max_tokens=self.cfg.max_tokens_seguimiento)
        try:
            d = json.loads(g["texto"])
        except ValueError:
            d = {"mensaje_estudiante": g["texto"]}
        texto = str(d.get("mensaje_estudiante") or "").strip()
        resuelto = bool(d.get("resuelto"))
        alts = r.get("alternativas")
        revela = (revela_respuesta(texto, str(alts.get(r["alternativa"], "")), r["consulta"] + " " + mensaje)
                  if alts and r["alternativa"] and not resuelto else None)
        return dict(mensaje=texto, evaluacion=d.get("evaluacion"), resuelto=resuelto,
                    fuentes=[str(f).strip("[] ") for f in (d.get("fuentes") or [])], revela_respuesta=revela,
                    costo_usd=round(g["costo_usd"], 6), segundos=round(time.perf_counter() - t0, 2))


# ---------------------------------------------------------------- control del mensaje

def _plano(t: str) -> str:
    t = str(t).lower().replace("−", "-").replace("×", "").replace("·", "").replace("*", "").replace("⋅", "")
    return re.sub(r"[\s`]", "", t)


def revela_respuesta(mensaje: str, clave_txt: str, enunciado: str) -> bool:
    """¿El mensaje escribe la respuesta? El texto de la alternativa (sin espacios ni signos de multiplicación) o, si es
    numérica, su valor, salvo que ya esté en el enunciado (sería un dato). Igual que en experiments/razonamiento."""
    if not clave_txt:
        return False
    if len(_plano(clave_txt)) >= 3 and _plano(clave_txt) in _plano(mensaje) and _plano(clave_txt) not in _plano(enunciado):
        return True
    clave = numeros_alternativa(clave_txt)
    if not clave:
        return False
    en_mensaje, en_enunciado = numeros_alternativa(mensaje) or [], numeros_alternativa(enunciado) or []
    cerca = lambda a, b: abs(a - b) <= 0.005 * max(abs(b), 1e-9)
    return all(any(cerca(x, c) for x in en_mensaje) and not any(cerca(y, c) for y in en_enunciado) for c in clave)


_UNIDAD = r"(?:km/h|m/s\u00b2|m/s2|m/s|cm/s|rad/s\u00b2|rad/s|rad|rpm|km|cm|mm|m|s|min|h|°|grados|metros|segundos)\b|°"


def limpiar_mensaje(mensaje) -> str:
    """Quita del mensaje los códigos de fichas ([CIN-MRU-T001]), que el estudiante no conoce."""
    t = re.sub(r"\s*[\[(]\s*CIN-[A-Z]+-[A-Z]\d+(?:\s*[,;y]\s*CIN-[A-Z]+-[A-Z]\d+)*\s*[\])]", "", str(mensaje or ""))
    return re.sub(r"\s*\bCIN-[A-Z]+-[A-Z]\d+\b", "", t).strip()


def revela_valor(mensaje: str, valores, consulta: str) -> bool:
    """Consultas sin alternativas: ¿el mensaje escribe el resultado? Cuenta un número solo si lleva unidad o sigue a «=», «es»
    o «resulta» (así un «2» de una fórmula no se confunde con la respuesta), y no si ya era un dato de la consulta."""
    num = r"(-?\d+(?:[.,]\d+)?)"
    t = str(mensaje).replace("−", "-")
    vistos = re.findall(num + r"\s*(?:" + _UNIDAD + ")", t) + re.findall(r"(?:=|≈|\bes(?: de)?|\bresulta)\s*" + num, t)
    datos = [float(x.replace(",", ".")) for x in re.findall(num, str(consulta).replace("−", "-"))]
    cerca = lambda a, b: abs(abs(a) - abs(b)) <= 0.01 * max(abs(b), 1e-9)
    return any(cerca(float(x.replace(",", ".")), v) for x in vistos for v in valores if not any(cerca(dato, v) for dato in datos))


def revela_alternativa(mensaje: str, clave_txt: str, enunciado: str) -> bool:
    """Control del tutor para consultas con alternativas. `revela_respuesta` (la medida del sprint 10) confunde la numeración de
    los pasos («3.») con una respuesta «3 s»; aquí, si la alternativa es un número, solo cuenta escrito con unidad o tras «=», «es»…"""
    valores = numeros_alternativa(clave_txt) if clave_txt else None
    solo_numero = valores and not re.search(r"[a-záéíóúñ]{4,}|=", clave_txt.lower().replace("segundos", "").replace("metros", "").replace("grados", ""))
    if solo_numero:
        return all(revela_valor(mensaje, (v,), enunciado) for v in valores)
    texto = _plano(clave_txt)
    return len(texto) >= 3 and texto in _plano(mensaje) and texto not in _plano(enunciado)


def mostrar(r: dict) -> str:
    """Resumen legible de una respuesta del tutor."""
    vot = ", ".join(f"{k}: {v}" for k, v in r["detalle_votos"].items()) or "sin votos válidos"
    elegido = r["alternativa"] or (r["valor"] if r["valor"] is not None else "—")
    return (f"Decisión: {r['decision']} · elegido: {elegido} · votos {r['votos']}/{r['de']} ({vot})\n"
            f"Fichas: {', '.join(r['fichas'])} · Python decidió en {r['python_decidio']} de {r['de']} soluciones\n"
            f"Tiempo: {r['segundos']['total']} s (búsqueda {r['segundos']['busqueda']}, resolver {r['segundos']['resolver']}, "
            f"mensaje {r['segundos']['mensaje']}) · costo US$ {r['costo_usd']:.5f} · modelo {r['modelo']}\n\n"
            f"MENSAJE AL ESTUDIANTE:\n{r['mensaje']}\n"
            + (f"\nFuentes: {', '.join(r['fuentes'])}" if r["fuentes"] else ""))
