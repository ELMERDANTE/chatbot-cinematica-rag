"""Día 2: ¿resuelve bien el tutor cuando la consulta NO trae alternativas?

Los estudiantes no siempre escribirán las opciones. Sin alternativas, el tutor vota sobre el VALOR calculado
(src/rag/tutor.py: resolver_abierto_v0.1, votar_valores) en lugar de sobre la letra. Este experimento lo mide.

Diseño (solo partición de DESARROLLO; validación y evaluación final no se usan):
  - preguntas: las de práctica cuya clave es un solo número (sin vectores ni varios valores) y que tienen al menos
    3 alternativas numéricas: 119 de 135. Se les quitan las alternativas y se agrega la unidad pedida, tomada
    del texto de la clave («(Da el resultado en m/s.)»), como haría un estudiante que pregunta por una magnitud.
  - mismo buscador por pliegue que los sprints 09 y 10 (expansión sin las preguntas del pliegue), k = 3.
  - el tutor tal cual (ConfigTutor): Gemma 3 12B, 5 soluciones con temperatura 0,7, umbral de 4 votos.
  - calificación: el valor ganador es correcto si difiere de la clave en 2 % o menos.
  - comparación pareada con el modo CON alternativas en las mismas preguntas: el brazo voto_py de Gemma 3 12B
    del sprint 10 (mismos contextos, misma temperatura y mismo número de soluciones).

Uso:
  python experiments/sin_alternativas/ejecutar.py --simulado
  python experiments/sin_alternativas/ejecutar.py --piloto 10
  python experiments/sin_alternativas/ejecutar.py
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

RAIZ = Path(__file__).resolve().parents[2]
DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))
from rag.calculo import numeros_alternativa  # noqa: E402
from rag.chatbot import ClienteLLM, ClienteSimulado, Plantilla, armar_contexto  # noqa: E402
from rag.metricas import diferencia_pareada, ic_bootstrap  # noqa: E402
from rag.tutor import ConfigTutor, resolver_una, votar_valores  # noqa: E402

_spec = importlib.util.spec_from_file_location("modelos_pequenos_ejecutar", RAIZ / "experiments/modelos_pequenos/ejecutar.py")
mp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mp)

VERSION = "v0.1"
TOLERANCIA_CALIFICACION = 0.02
MODELOS = {"gemma-12b": "google/gemma-3-12b-it", "llama-70b": "meta-llama/llama-3.3-70b-instruct"}
PROVEEDOR = {"gemma-12b": ["deepinfra"], "llama-70b": None}
HILOS = 6


def unidad(texto_clave: str) -> str:
    """Unidad de la clave: lo que queda tras el número («4,3 m/s» → «m/s»; «37°» → «grados»)."""
    u = re.sub(r"^[\s\d.,−\-+×·⁰¹²³⁴⁵⁶⁷⁸⁹π√/()]+", "", str(texto_clave)).strip()
    return "grados" if u == "°" else u


def elegibles(dev: pd.DataFrame) -> pd.DataFrame:
    filas = []
    for r in dev[dev.respondible & (dev.componente == "practica")].itertuples():
        alts = r.alternativas if isinstance(r.alternativas, dict) else {}
        nums = {k: numeros_alternativa(v) for k, v in alts.items()}
        clave = nums.get(r.clave)
        if not clave or len(clave) != 1 or re.search(r"[îĵ]", str(alts[r.clave])):
            continue
        if sum(v is not None for v in nums.values()) < 3:
            continue
        u = unidad(alts[r.clave])
        consulta = r.enunciado.strip() + (f" (Da el resultado en {u}.)" if u else "")
        filas.append(dict(id=r.id, subtema=r.subtema, consulta=consulta, valor_clave=clave[0], unidad=u))
    return pd.DataFrame(filas)


def correcto(valores, clave: float) -> bool:
    if not valores or valores == "ABSTENER" or len(valores) != 1:
        return False
    return abs(valores[0] - clave) <= TOLERANCIA_CALIFICACION * max(abs(clave), 1e-9)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--simulado", action="store_true")
    ap.add_argument("--piloto", type=int, default=0)
    ap.add_argument("--modelos", nargs="+", default=["gemma-12b"], choices=list(MODELOS))
    ap.add_argument("--hilos", type=int, default=HILOS)
    args = ap.parse_args()
    cfg = ConfigTutor()
    suf = "_simulado" if args.simulado else ""
    etapa = "piloto" if args.piloto else "desarrollo"
    R, PRIV, RUNS = (DIR / f"resultados{suf}" / VERSION, DIR / f"privado{suf}" / VERSION,
                     DIR / f"runs{suf}" / VERSION / (etapa if etapa != "desarrollo" else ""))
    for d in (R, PRIV, RUNS):
        d.mkdir(parents=True, exist_ok=True)

    bat, publicable, fuente = mp.cargar_bateria()
    dev = bat[bat.particion == "desarrollo"].reset_index(drop=True)
    pliegue = mp.particiones(dev)
    preg = elegibles(dev)
    if args.piloto:
        preg = pd.concat([g.head(max(1, args.piloto // 5)) for _, g in preg.groupby("subtema")]).reset_index(drop=True)
    top, expansion = mp.contextos_por_pregunta(bat, dev, pliegue, args.simulado)
    plantilla = Plantilla(RAIZ / "prompts" / f"{cfg.prompt_resolver_abierto}.txt")
    cliente = ClienteSimulado() if args.simulado else ClienteLLM(max_tokens=cfg.max_tokens_resolver)

    cache_ruta = PRIV / f"respuestas_{etapa}.jsonl"
    cache, lock = {}, threading.Lock()
    if cache_ruta.exists():
        for l in open(cache_ruta, encoding="utf-8"):
            x = json.loads(l)
            cache[x["modelo"], x["muestra"], x["consulta_id"]] = x
    tareas = [(m, i, r) for r in preg.itertuples() for m in args.modelos for i in range(cfg.muestras)
              if (m, i, r.id) not in cache]
    print(f"Prompt {cfg.prompt_resolver_abierto} · batería {fuente} · etapa {etapa} · {len(preg)} preguntas sin alternativas · "
          f"modelos {args.modelos} · {cfg.muestras} soluciones · en caché {len(cache)} · por pedir {len(tareas)}")

    def una(m, i, r):
        fichas = [f for f, _ in top[r.id][:cfg.k]]
        sistema, usuario = plantilla.llenar(r.consulta, armar_contexto(fichas))
        extra = {"repetition_penalty": cfg.penalizacion}
        if PROVEEDOR[m]:
            extra["provider"] = {"order": PROVEEDOR[m], "allow_fallbacks": False}
        g = cliente.generar(MODELOS[m], sistema, usuario, extra_body=extra, json_=False, temperatura=cfg.temperatura,
                            semilla=cfg.semilla + 1 + i, max_tokens=cfg.max_tokens_resolver)
        g["texto"] = g["texto"].encode("utf-8", "replace").decode("utf-8")
        x = dict(modelo=m, muestra=i, consulta_id=r.id, pliegue=pliegue[r.id], **g, **resolver_una(g["texto"], None),
                 contexto_final=[f["id"] for f in fichas],
                 prompt_hash=hashlib.sha256((sistema + "\n" + usuario).encode()).hexdigest()[:12])
        with lock:
            with open(cache_ruta, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(x, ensure_ascii=False).encode("utf-8", "replace").decode("utf-8") + "\n")
            cache[m, i, r.id] = x

    with ThreadPoolExecutor(max_workers=args.hilos) as ex:
        fut = [ex.submit(una, *t) for t in tareas]
        for k, f in enumerate(as_completed(fut), 1):
            f.result()
            if k % 100 == 0 or k == len(fut):
                print(f"  {k}/{len(fut)}")

    # calificar
    filas = []
    for r in preg.itertuples():
        for m in args.modelos:
            sols = [cache[m, i, r.id] for i in range(cfg.muestras)]
            gana, votos, grupos = votar_valores(sols, cfg.tolerancia_valor)
            responde = gana not in (None, "ABSTENER") and votos >= cfg.umbral_votos
            filas.append(dict(consulta_id=r.id, modelo=m, subtema=r.subtema, pliegue=pliegue[r.id], unidad=r.unidad,
                              valor_clave=r.valor_clave, valor_votado=None if gana in (None, "ABSTENER") else list(gana),
                              abstiene=gana == "ABSTENER", votos=votos,
                              correcta=int(correcto(gana, r.valor_clave)),
                              decision="responder" if responde else ("abstener" if gana == "ABSTENER" and votos >= cfg.umbral_votos else "derivar"),
                              con_python=sum(s["fuente_final"] == "python" for s in sols),
                              sin_valor=sum(not s["valores"] and s["letra_modelo"] != "ABSTENER" for s in sols),
                              truncadas=sum(s.get("fin") == "length" for s in sols),
                              latencia_ms=max(s["latencia_ms"] for s in sols), costo_usd=sum(s["costo_usd"] for s in sols)))
    pc = pd.DataFrame(filas)
    pc.to_csv(R / f"por_consulta_{etapa}.csv", index=False)

    T = []
    for m, g in pc.groupby("modelo"):
        lo, hi = ic_bootstrap(g.correcta)
        resp = g[g.decision == "responder"]
        T.append(dict(modelo=m, n=len(g), exactitud_sin_umbral=g.correcta.mean(), ic95=f"[{lo:.3f}; {hi:.3f}]",
                      cobertura_umbral_4=len(resp) / len(g), exactitud_respondidas=resp.correcta.mean() if len(resp) else np.nan,
                      errores_por_100=100 * ((g.decision == "responder") & (g.correcta == 0)).mean(),
                      derivadas=(g.decision == "derivar").mean(), abstenciones=(g.decision == "abstener").mean(),
                      soluciones_con_python=g.con_python.sum() / (len(g) * cfg.muestras),
                      soluciones_sin_valor=g.sin_valor.sum() / (len(g) * cfg.muestras), truncadas=int(g.truncadas.sum()),
                      latencia_p50_s=g.latencia_ms.median() / 1000, costo_por_1000_consultas_usd=1000 * g.costo_usd.mean()))
    tabla = pd.DataFrame(T)
    tabla.round(4).to_csv(R / f"tabla_{etapa}.csv", index=False)
    pd.set_option("display.width", 250)
    print("\nSin alternativas (tutor completo):")
    print(tabla.round(3).to_string(index=False))
    print(f"\nCosto de esta etapa: US$ {pc.costo_usd.sum():.4f}")

    comp = comparar(pc)
    if comp is not None:
        comp.round(4).to_csv(R / f"comparacion_con_alternativas_{etapa}.csv", index=False)
        print("\nMismas preguntas, con alternativas (sprint 10, voto_py) frente a sin alternativas (este experimento):")
        print(comp.round(3).to_string(index=False))

    commit = subprocess.run(["git", "-C", str(RAIZ), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    fecha = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).isoformat(timespec="seconds")
    escribir_registros(cache, preg, publicable, RUNS, commit, fecha, fuente, args, cfg)
    if etapa == "desarrollo":
        json.dump(dict(fecha=fecha, commit=commit, version=VERSION, bateria=fuente, modelos=args.modelos, k=cfg.k,
                       muestras=cfg.muestras, temperatura=cfg.temperatura, umbral_votos=cfg.umbral_votos,
                       tolerancia_calificacion=TOLERANCIA_CALIFICACION, n_preguntas=len(preg),
                       pliegues={str(f): [q for q, p in pliegue.items() if p == f] for f in range(mp.PLIEGUES)},
                       expansion_por_pliegue={str(f): v for f, v in expansion.items()},
                       validacion_usada=False, evaluacion_final_usada=False,
                       version_scikit_learn=__import__("sklearn").__version__),
                  open(R / "resumen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def comparar(pc: pd.DataFrame) -> pd.DataFrame | None:
    """Gemma 3 12B: modo con alternativas (sprint 10, voto_py) frente a sin alternativas, mismas preguntas."""
    ruta = RAIZ / "experiments/razonamiento/resultados/v0.1/por_consulta_desarrollo.csv"
    if not ruta.exists() or "gemma-12b" not in set(pc.modelo):
        return None
    a = pd.read_csv(ruta)
    a = a[(a.modelo == "gemma-12b") & (a.brazo == "voto_py")].set_index("consulta_id")
    b = pc[pc.modelo == "gemma-12b"].set_index("consulta_id")
    ids = sorted(set(a.index) & set(b.index))
    if not ids:
        return None
    a, b = a.loc[ids], b.loc[ids]
    con, sin = a.correcta.to_numpy(float), b.correcta.to_numpy(float)
    d, mc = diferencia_pareada(con, sin), mp.mcnemar_exacto(sin, con)
    resp_a = (a.decision == "responder") & (a.confianza >= 0.8) if "confianza" in a else pd.Series(np.nan, index=ids)
    resp_b = b.decision == "responder"
    return pd.DataFrame([
        dict(modo="con alternativas", n=len(ids), exactitud_sin_umbral=con.mean(), cobertura_umbral_4=resp_a.mean(),
             exactitud_respondidas=a[resp_a].correcta.mean(), errores_por_100=100 * (resp_a & (a.correcta == 0)).mean()),
        dict(modo="sin alternativas", n=len(ids), exactitud_sin_umbral=sin.mean(), cobertura_umbral_4=resp_b.mean(),
             exactitud_respondidas=b[resp_b].correcta.mean(), errores_por_100=100 * (resp_b & (b.correcta == 0)).mean(),
             diferencia=d["diferencia"], ic95=f"[{d['ic95'][0]:+.3f}; {d['ic95'][1]:+.3f}]",
             solo_sin_acierta=mc["solo_a"], solo_con_acierta=mc["solo_b"], p_mcnemar=mc["p_mcnemar"])])


def escribir_registros(cache, preg, publicable, RUNS, commit, fecha, fuente, args, cfg):
    """config.yaml + log.jsonl por modelo (sin textos protegidos)."""
    P = preg.set_index("id")
    for m in args.modelos:
        xs = sorted((x for (mm, i, q), x in cache.items() if mm == m and q in P.index), key=lambda x: (x["consulta_id"], x["muestra"]))
        conf = dict(experimento="sin_alternativas", modelo=MODELOS[m], proveedor=PROVEEDOR[m], prompt=cfg.prompt_resolver_abierto,
                    k=cfg.k, muestras=cfg.muestras, temperatura=cfg.temperatura, umbral_votos=cfg.umbral_votos,
                    tolerancia_valor=cfg.tolerancia_valor, repetition_penalty=cfg.penalizacion, max_tokens=cfg.max_tokens_resolver,
                    particion="desarrollo", bateria_fuente=fuente, modo="simulado" if args.simulado else "api")
        texto = yaml.safe_dump(conf, allow_unicode=True, sort_keys=False)
        h = hashlib.sha256(texto.encode()).hexdigest()[:12]
        carpeta = RUNS / f"sinalt-{m}-{h}"
        carpeta.mkdir(parents=True, exist_ok=True)
        (carpeta / "config.yaml").write_text(texto, encoding="utf-8")
        with open(carpeta / "log.jsonl", "w", encoding="utf-8") as log:
            for x in xs:
                q, ok = x["consulta_id"], publicable.get(x["consulta_id"], False)
                log.write(json.dumps(dict(
                    run_id=carpeta.name, config_hash=h, commit=commit, fecha=fecha, consulta_id=q, pliegue=x["pliegue"],
                    muestra=x["muestra"], consulta_texto=P.loc[q, "consulta"] if ok else None,
                    contexto_final=x["contexto_final"], prompt_final_hash=x["prompt_hash"],
                    respuesta_texto=x["texto"] if ok else "(no publicable)", valores=x["valores"],
                    fuente_valor=x["fuente_final"], tokens_entrada=x["tokens_entrada"], tokens_salida=x["tokens_salida"],
                    latencia_ms=x["latencia_ms"], costo_usd=round(x["costo_usd"], 8), proveedor=x.get("proveedor")),
                    ensure_ascii=False).encode("utf-8", "replace").decode("utf-8") + "\n")


if __name__ == "__main__":
    main()
