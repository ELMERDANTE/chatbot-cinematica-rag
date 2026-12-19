"""Sprint «razonamiento»: ¿sube la exactitud si el modelo resuelve aparte, Python hace las cuentas y se votan 5 soluciones?

Diseño (todo en la partición de DESARROLLO; validación y evaluación final no se usan):
  - modelos : Gemma 3 4B, Gemma 3 12B, Llama 3.1 8B y Llama 3.3 70B
  - contexto: RAG con k = 3 fichas para todos (el k elegido en los 5 pliegues para Gemma en el sprint anterior),
              con el mismo buscador por pliegue (índice de expansión construido SIN las preguntas del pliegue)
  - brazos  :
      base         tutor v0.4: una sola llamada que resuelve y redacta en JSON (la referencia)
      resolver     una llamada solo para resolver, en texto libre, sin formato JSON ni reglas pedagógicas
      resolver_py  igual, pero el modelo escribe el cálculo en Python; Python lo ejecuta y el resultado se compara
                   con las alternativas (si no coincide con ninguna, queda la letra que eligió el modelo)
      voto_py      5 soluciones de resolver_py con temperatura 0,7; gana la alternativa más votada.
                   La proporción de votos es una medida de confianza: con poca confianza el tutor puede derivar al docente
  - preguntas: las 200 de desarrollo (180 respondibles + 20 fuera de alcance), en los mismos 5 pliegues.

La redacción del mensaje al estudiante (segunda etapa, prompts/ensenar_v0.2.txt; v0.1 es la primera versión) no cambia la alternativa elegida:
se prueba aparte con --ensenar, en pocas preguntas, para revisar los mensajes y medir la latencia completa.

Uso:
  python experiments/razonamiento/ejecutar.py --simulado            # flujo completo sin API
  python experiments/razonamiento/ejecutar.py --verificar           # ¿qué modelos responden hoy en OpenRouter?
  python experiments/razonamiento/ejecutar.py --piloto 10           # 10 preguntas, todos los brazos
  python experiments/razonamiento/ejecutar.py                       # corrida principal (Colab)
  python experiments/razonamiento/ejecutar.py --ensenar gemma-12b --n 20   # mensajes al estudiante (segunda etapa)
Las respuestas se guardan a medida que llegan: si Colab se desconecta, volver a ejecutar retoma sin pagar dos veces.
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
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

RAIZ = Path(__file__).resolve().parents[2]
DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))
from rag.calculo import (TOLERANCIA, VERSION_CALCULO, elegir_alternativa, ejecutar_codigo, extraer_codigo,  # noqa: E402
                         extraer_respuesta, numeros_alternativa)
from rag.chatbot import (ALPHA, BM25_CFG, DENSO_CFG, ClienteLLM, ClienteSimulado, Plantilla, armar_contexto,  # noqa: E402
                         formatear_consulta, interpretar)
from rag.metricas import diferencia_pareada, ic_bootstrap  # noqa: E402

# Funciones compartidas con el sprint anterior (mismos pliegues, mismo buscador por pliegue, mismas pruebas)
_spec = importlib.util.spec_from_file_location("modelos_pequenos_ejecutar", RAIZ / "experiments/modelos_pequenos/ejecutar.py")
mp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mp)

VERSION = "v0.1"                       # versión de los prompts del resolvedor (prompts/resolver_*_v0.1.txt)
# Segunda etapa (mensaje al estudiante). v0.2: tampoco escribe la fórmula o el texto de la alternativa correcta
# (con v0.1, en una pregunta cuya respuesta era una fórmula, el mensaje la escribía).
VERSIONES_ENSENAR = ("v0.1", "v0.2")
SEMILLA, PLIEGUES, UMBRAL = mp.SEMILLA, mp.PLIEGUES, mp.UMBRAL
K = 3
MAX_TOKENS_BASE, MAX_TOKENS_RESOLVER, PENALIZACION = 1200, 1500, 1.1
MUESTRAS, TEMPERATURA_VOTO = 5, 0.7
MODELOS = {
    "gemma-4b": mp.MODELOS["gemma-4b"],
    "gemma-12b": mp.MODELOS["gemma-12b"],
    "llama-8b": mp.MODELOS["llama-8b"],
    "llama-70b": ("meta-llama/llama-3.3-70b-instruct", {}),
}
BRAZOS = ["base", "resolver", "resolver_py", "voto_py"]
# llamadas que se piden a la API (voto_py se arma con las 5 muestras)
LLAMADAS = ["base", "resolver", "resolver_py"] + [f"muestra_{i}" for i in range(MUESTRAS)]
COMPARACIONES = [("base", "resolver", "resolver − base"), ("base", "resolver_py", "resolver_py − base"),
                 ("base", "voto_py", "voto_py − base"), ("resolver", "resolver_py", "efecto de Python (resolver_py − resolver)"),
                 ("resolver_py", "voto_py", "efecto del voto (voto_py − resolver_py)")]
UMBRALES_CONFIANZA = [0.0, 0.4, 0.6, 0.8, 1.0]
HILOS = 6   # las tareas se intercalan entre modelos (proveedores distintos), así que se toleran más hilos que antes


def plantillas():
    P = lambda n: Plantilla(RAIZ / "prompts" / n)
    return dict(base=P("tutor_v0.4.txt"), resolver=P(f"resolver_libre_{VERSION}.txt"),
                resolver_py=P(f"resolver_py_{VERSION}.txt"),
                ensenar={v: P(f"ensenar_{v}.txt") for v in VERSIONES_ENSENAR})


def procesar_resolvedor(x: dict, alternativas: dict | None, con_python: bool) -> dict:
    """Letra del modelo, ejecución del código y letra final (la de Python si coincide con una alternativa)."""
    letra_modelo = extraer_respuesta(x["texto"])
    out = dict(letra_modelo=letra_modelo, codigo=False, py_ok=False, py_error=None, py_valores=None, py_origen=None, letra_py=None,
               py_motivo=None, letra_final=letra_modelo, fuente_final="modelo", version_calculo=VERSION_CALCULO)
    if not con_python or letra_modelo == "ABSTENER":
        return out
    codigo = extraer_codigo(x["texto"])
    out["codigo"] = codigo is not None
    if codigo is None:
        return out
    r = ejecutar_codigo(codigo)
    out.update(py_ok=r["ok"], py_error=r["error"], py_valores=r["valores"], py_origen=r.get("origen"))
    if r["ok"]:
        letra, motivo = elegir_alternativa(r["valores"], alternativas)
        out.update(letra_py=letra, py_motivo=motivo)
        if letra:
            out.update(letra_final=letra, fuente_final="python")
    return out


def votar(letras: list, preferida: str | None) -> tuple[str | None, float]:
    """Alternativa más votada (las muestras sin respuesta no votan) y proporción de votos sobre el total de muestras."""
    validas = [l for l in letras if l]
    if not validas:
        return None, 0.0
    c = Counter(validas)
    maximo = max(c.values())
    empatadas = sorted(l for l, v in c.items() if v == maximo)
    gana = preferida if preferida in empatadas else empatadas[0]
    return gana, maximo / len(letras)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--simulado", action="store_true")
    ap.add_argument("--verificar", action="store_true")
    ap.add_argument("--piloto", type=int, default=0, help="n preguntas de desarrollo, todos los brazos")
    ap.add_argument("--modelos", nargs="+", default=list(MODELOS), choices=list(MODELOS))
    ap.add_argument("--ensenar", default=None, choices=list(MODELOS), help="segunda etapa: mensajes al estudiante")
    ap.add_argument("--n", type=int, default=20, help="preguntas para --ensenar")
    ap.add_argument("--version-ensenar", default="v0.2", choices=VERSIONES_ENSENAR)
    ap.add_argument("--hilos", type=int, default=HILOS)
    args = ap.parse_args()
    if args.verificar:
        return verificar(args.modelos)

    suf = "_simulado" if args.simulado else ""
    etapa = "ensenar" if args.ensenar else "piloto" if args.piloto else "desarrollo"
    gen = f"_t{MAX_TOKENS_BASE}-{MAX_TOKENS_RESOLVER}_p{PENALIZACION}"
    R, PRIV = DIR / f"resultados{suf}" / VERSION, DIR / f"privado{suf}" / VERSION
    RUNS = DIR / f"runs{suf}" / VERSION / (etapa if etapa != "desarrollo" else "")
    for d in (R, PRIV, RUNS):
        d.mkdir(parents=True, exist_ok=True)

    bat, publicable, fuente = mp.cargar_bateria()
    dev = bat[bat.particion == "desarrollo"].reset_index(drop=True)
    pliegue = mp.particiones(dev)
    commit = subprocess.run(["git", "-C", str(RAIZ), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    fecha = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).isoformat(timespec="seconds")
    if etapa == "piloto":
        preg = pd.concat([g.sample(max(1, args.piloto // 5), random_state=SEMILLA)
                          for _, g in dev[dev.respondible].groupby("subtema")]).reset_index(drop=True)
    else:
        preg = dev
    assert set(preg.particion) == {"desarrollo"}, "Este sprint usa solo desarrollo"

    top, expansion = mp.contextos_por_pregunta(bat, dev, pliegue, args.simulado)
    P = plantillas()
    cliente = ClienteSimulado() if args.simulado else ClienteLLM(max_tokens=MAX_TOKENS_BASE)
    modelos = {m: MODELOS[m] for m in args.modelos}

    if etapa == "ensenar":
        return ensenar(args, cliente, P, dev, top, pliegue, publicable, R, PRIV, gen)

    cache_ruta = PRIV / f"respuestas_{etapa}{gen}.jsonl"
    cache, lock = {}, threading.Lock()
    if cache_ruta.exists():
        for l in open(cache_ruta, encoding="utf-8"):
            x = json.loads(l)
            cache[x["modelo"], x["llamada"], x["consulta_id"]] = x
    alts = {r.id: (r.alternativas if isinstance(r.alternativas, dict) else None) for r in preg.itertuples()}
    alts_todas = {r.id: (r.alternativas if isinstance(r.alternativas, dict) else None) for r in bat.itertuples()}
    # si cambió la forma de leer el resultado de Python, se vuelven a procesar las respuestas guardadas (sin llamar a la API)
    viejas = [k for k, x in cache.items() if k[1] != "base" and x.get("version_calculo") != VERSION_CALCULO]
    if viejas:
        with ThreadPoolExecutor(max_workers=8) as ex:
            nuevas = list(ex.map(lambda k: procesar_resolvedor(cache[k], alts_todas.get(k[2]), con_python=k[1] != "resolver"), viejas))
        for k, n in zip(viejas, nuevas):
            cache[k].update(n)
        with open(cache_ruta, "w", encoding="utf-8") as fh:
            for x in cache.values():
                fh.write(json.dumps(x, ensure_ascii=False).encode("utf-8", "replace").decode("utf-8") + "\n")
        print(f"Respuestas guardadas vueltas a procesar con la lectura de Python v{VERSION_CALCULO}: {len(viejas)}")

    def armar(m, llamada, r):
        consulta = formatear_consulta(r.enunciado, alts[r.id])
        fichas = [f for f, _ in top[r.id][:K]]
        plantilla = P["base"] if llamada == "base" else P["resolver"] if llamada == "resolver" else P["resolver_py"]
        sistema, usuario = plantilla.llenar(consulta, armar_contexto(fichas))
        return fichas, sistema, usuario

    def guardar(x):
        with lock:
            with open(cache_ruta, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(x, ensure_ascii=False).encode("utf-8", "replace").decode("utf-8") + "\n")
            cache[x["modelo"], x["llamada"], x["consulta_id"]] = x

    # la respuesta «base» (tutor v0.4, k = 3) ya se obtuvo en el sprint anterior para los modelos pequeños: se reutiliza
    # solo si el prompt es idéntico (mismo hash), así no se paga dos veces la misma consulta
    previa = RAIZ / "experiments/modelos_pequenos/privado/v0.4/respuestas_desarrollo_t1200_p1.1.jsonl"
    reutilizadas, preg_id = 0, preg.set_index("id", drop=False)
    if previa.exists() and not args.simulado:
        for l in open(previa, encoding="utf-8"):
            x = json.loads(l)
            if x["contexto"] != f"k{K}" or x["modelo"] not in modelos or x["consulta_id"] not in alts:
                continue
            if (x["modelo"], "base", x["consulta_id"]) in cache:
                continue
            _, s, u = armar(x["modelo"], "base", preg_id.loc[x["consulta_id"]])
            if hashlib.sha256((s + "\n" + u).encode()).hexdigest()[:12] == x["prompt_hash"]:
                y = {k: v for k, v in x.items() if k not in ("contexto", "respuesta", "formato_ok")}
                guardar(dict(y, llamada="base", reutilizada="modelos_pequenos"))
                reutilizadas += 1

    # tareas intercaladas: pregunta por pregunta, todos los modelos (reparte la carga entre proveedores)
    tareas = [(m, ll, r) for r in preg.itertuples() for ll in LLAMADAS for m in modelos if (m, ll, r.id) not in cache]
    print(f"Prompts {VERSION} · batería {fuente} · etapa {etapa} · {len(preg)} preguntas · modelos {list(modelos)} · k = {K} · "
          f"en caché {len(cache)} (reutilizadas del sprint anterior: {reutilizadas}) · por pedir {len(tareas)}")

    def una(m, llamada, r):
        fichas, sistema, usuario = armar(m, llamada, r)
        extra = dict(modelos[m][1], repetition_penalty=PENALIZACION)
        if llamada == "base":
            g = cliente.generar(modelos[m][0], sistema, usuario, extra_body=extra)
        else:
            muestra = int(llamada.split("_")[1]) if llamada.startswith("muestra") else None
            g = cliente.generar(modelos[m][0], sistema, usuario, extra_body=extra, json_=False, max_tokens=MAX_TOKENS_RESOLVER,
                                temperatura=TEMPERATURA_VOTO if muestra is not None else 0.0,
                                semilla=SEMILLA + 1 + muestra if muestra is not None else SEMILLA)
        g["texto"] = g["texto"].encode("utf-8", "replace").decode("utf-8")
        x = dict(modelo=m, llamada=llamada, consulta_id=r.id, pliegue=pliegue[r.id], **g,
                 contexto_final=[f["id"] for f in fichas], topk=[(f["id"], round(s, 4)) for f, s in top[r.id][:K]],
                 prompt_hash=hashlib.sha256((sistema + "\n" + usuario).encode()).hexdigest()[:12])
        if llamada != "base":
            x.update(procesar_resolvedor(x, alts[r.id], con_python=llamada != "resolver"))
        guardar(x)

    with ThreadPoolExecutor(max_workers=args.hilos) as ex:
        fut = [ex.submit(una, *t) for t in tareas]
        for i, f in enumerate(as_completed(fut), 1):
            f.result()
            if i % 200 == 0 or i == len(fut):
                print(f"  {i}/{len(fut)}")

    pc = calificar(cache, preg, modelos)
    pc.to_csv(R / f"por_consulta_{etapa}.csv", index=False)   # incluye la confianza del voto
    escribir_registros(cache, preg, publicable, RUNS, commit, fecha, fuente, args, modelos)
    tabla = tabla_brazos(pc)
    tabla.round(4).to_csv(R / f"tabla_brazos_{etapa}.csv", index=False)
    pd.set_option("display.width", 250)
    print(tabla[["modelo", "brazo", "n", "exactitud", "ic95", "exactitud_teoria", "exactitud_practica", "abstencion_correcta",
                 "sin_respuesta", "truncadas", "latencia_p50_s", "costo_por_1000_consultas_usd"]].round(3).to_string(index=False))
    diag = diagnostico_python(cache, preg, modelos)
    diag.to_csv(R / f"diagnostico_python_{etapa}.csv", index=False)
    print("\nDiagnóstico de Python (brazo resolver_py, preguntas respondibles):")
    print(diag.to_string(index=False))
    print(f"\nCosto de esta etapa: US$ {sum(x['costo_usd'] for k, x in cache.items() if k[0] in modelos and k[2] in alts):.4f}")
    if etapa == "piloto":
        return motivos_python(cache, alts, modelos)
    comp = comparaciones(pc, modelos)
    comp.round(4).to_csv(R / "comparaciones.csv", index=False)
    cob = cobertura_voto(pc)
    cob.round(4).to_csv(R / "cobertura_segun_confianza.csv", index=False)
    json.dump(dict(fecha=fecha, commit=commit, prompts=VERSION, k=K, bateria=fuente, modo="simulado" if args.simulado else "api",
                   modelos={m: v[0] for m, v in modelos.items()}, brazos=BRAZOS, muestras_voto=MUESTRAS, temperatura_voto=TEMPERATURA_VOTO,
                   max_tokens=dict(base=MAX_TOKENS_BASE, resolvedor=MAX_TOKENS_RESOLVER), repetition_penalty=PENALIZACION,
                   tolerancia_python=TOLERANCIA, n_preguntas=len(preg), n_respondibles=int(preg.respondible.sum()),
                   respuestas_base_reutilizadas=int(sum(1 for x in cache.values() if x.get("reutilizada"))),
                   pliegues={str(f): [q for q, p in pliegue.items() if p == f] for f in range(PLIEGUES)},
                   expansion_por_pliegue={str(f): v for f, v in expansion.items()},
                   costo_total_usd=round(float(pc.drop_duplicates(["modelo", "brazo", "consulta_id"]).costo_usd.sum()), 4),
                   validacion_usada=False, evaluacion_final_usada=False, version_scikit_learn=__import__("sklearn").__version__),
              open(R / "resumen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\nComparaciones (exactitud en las 180 respondibles):")
    print(comp[["modelo", "comparacion", "exactitud_a", "exactitud_b", "diferencia", "ic95", "p_mcnemar", "p_holm"]].round(3).to_string(index=False))


def verificar(modelos):
    cliente = ClienteLLM(max_tokens=20)
    for m in modelos:
        mid, extra = MODELOS[m]
        try:
            g = cliente.generar(mid, "Responde solo en JSON.", 'Devuelve {"ok": true}', extra_body=extra)
            print(f"  {m:10s} {mid:36s} disponible · proveedor {g['proveedor']} · {g['latencia_ms']} ms")
        except Exception as e:
            print(f"  {m:10s} {mid:36s} NO disponible: {type(e).__name__}: {str(e)[:120]}")


def calificar(cache, preg, modelos) -> pd.DataFrame:
    """Una fila por (modelo, brazo, pregunta). voto_py se arma con las 5 muestras."""
    filas = []
    for r in preg.itertuples():
        resp = bool(r.respondible)
        for m in modelos:
            def fila(brazo, decision, alternativa, xs, extra=None):
                abst = decision == "abstener"
                f = dict(consulta_id=r.id, modelo=m, brazo=brazo, pliegue=xs[0]["pliegue"], subtema=r.subtema, componente=r.componente,
                         respondible=resp, decision=decision, alternativa=alternativa,
                         sin_respuesta=int(decision == "responder" and alternativa is None) if resp else np.nan,
                         truncada=int(any(x.get("fin") == "length" for x in xs)),
                         tokens_entrada=sum(x["tokens_entrada"] for x in xs), tokens_salida=sum(x["tokens_salida"] for x in xs),
                         latencia_ms=max(x["latencia_ms"] for x in xs),   # las 5 muestras pueden pedirse a la vez
                         costo_usd=sum(x["costo_usd"] for x in xs),
                         correcta=int(not abst and alternativa == r.clave) if resp else np.nan,
                         abstencion_indebida=int(abst) if resp else np.nan, abstencion_correcta=int(abst) if not resp else np.nan,
                         ficha_relevante_en_contexto=int(bool(set(r.unidades_relevantes or []) & set(xs[0]["contexto_final"]))) if resp else np.nan,
                         confianza=np.nan)
                f.update(extra or {})
                filas.append(f)

            x = cache.get((m, "base", r.id))
            if x:
                d, ok = interpretar(x["texto"])
                fila("base", d["decision"], d["alternativa"], [x], dict(formato_ok=ok))
            for ll in ("resolver", "resolver_py"):
                x = cache.get((m, ll, r.id))
                if x:
                    lf = x["letra_final"]
                    fila(ll, "abstener" if lf == "ABSTENER" else "responder", None if lf == "ABSTENER" else lf, [x],
                         dict(fuente_final=x["fuente_final"], codigo=x["codigo"], py_ok=x["py_ok"]))
            xs = [cache.get((m, f"muestra_{i}", r.id)) for i in range(MUESTRAS)]
            if all(xs):
                greedy = cache.get((m, "resolver_py", r.id))
                gana, conf = votar([x["letra_final"] for x in xs], greedy["letra_final"] if greedy else None)
                fila("voto_py", "abstener" if gana == "ABSTENER" else "responder", None if gana in (None, "ABSTENER") else gana, xs,
                     dict(confianza=conf))
    return pd.DataFrame(filas)


def tabla_brazos(pc) -> pd.DataFrame:
    T = []
    for (m, b), g in pc.groupby(["modelo", "brazo"], sort=False):
        gr, gn = g[g.respondible], g[~g.respondible]
        lo, hi = ic_bootstrap(gr.correcta) if len(gr) else (np.nan, np.nan)
        T.append(dict(modelo=m, brazo=b, n=len(g), exactitud=gr.correcta.mean(), ic95=f"[{lo:.3f}; {hi:.3f}]",
                      exactitud_teoria=gr[gr.componente == "teoria"].correcta.mean(),
                      exactitud_practica=gr[gr.componente == "practica"].correcta.mean(),
                      abstencion_correcta=gn.abstencion_correcta.mean() if len(gn) else np.nan,
                      abstencion_indebida=gr.abstencion_indebida.mean(), sin_respuesta=gr.sin_respuesta.mean(),
                      truncadas=int(g.truncada.sum()),
                      decidio_python=(gr.fuente_final == "python").mean() if "fuente_final" in g and b == "resolver_py" else np.nan,
                      tokens_entrada=g.tokens_entrada.mean(), tokens_salida=g.tokens_salida.mean(),
                      latencia_p50_s=g.latencia_ms.median() / 1000, latencia_p95_s=g.latencia_ms.quantile(0.95) / 1000,
                      costo_por_1000_consultas_usd=g.costo_usd.mean() * 1000))
    orden = {b: i for i, b in enumerate(BRAZOS)}
    return pd.DataFrame(T).sort_values(["modelo", "brazo"], key=lambda s: s.map(orden) if s.name == "brazo" else s).reset_index(drop=True)


def comparaciones(pc, modelos) -> pd.DataFrame:
    C = []
    r = pc[pc.respondible]
    for m in modelos:
        g = r[r.modelo == m]
        ids = sorted(g.consulta_id.unique())
        acc = {b: g[g.brazo == b].set_index("consulta_id").correcta.reindex(ids).to_numpy() for b in BRAZOS if (g.brazo == b).any()}
        for a, b, nombre in COMPARACIONES:
            if a not in acc or b not in acc:
                continue
            d, mc = diferencia_pareada(acc[a], acc[b]), mp.mcnemar_exacto(acc[b], acc[a])
            C.append(dict(modelo=m, comparacion=nombre, exactitud_a=np.nanmean(acc[a]), exactitud_b=np.nanmean(acc[b]),
                          diferencia=d["diferencia"], ic95=f"[{d['ic95'][0]:+.3f}; {d['ic95'][1]:+.3f}]", p_bootstrap=d["p_bootstrap"],
                          solo_b_acierta=mc["solo_a"], solo_a_acierta=mc["solo_b"], p_mcnemar=mc["p_mcnemar"]))
    C = pd.DataFrame(C)
    if len(C):   # corrección de Holm sobre todas las comparaciones del sprint
        orden = np.argsort(C.p_mcnemar.to_numpy())
        ajust, previo = np.empty(len(C)), 0.0
        for j, i in enumerate(orden):
            previo = max(previo, min(1.0, (len(C) - j) * C.p_mcnemar.iloc[i]))
            ajust[i] = previo
        C["p_holm"] = ajust
    return C


def cobertura_voto(pc) -> pd.DataFrame:
    """Si el tutor deriva al docente cuando la confianza del voto es baja: cuántas responde y con qué exactitud."""
    T = []
    for m, g in pc[pc.brazo == "voto_py"].groupby("modelo"):
        gr, gn = g[g.respondible], g[~g.respondible]
        for u in UMBRALES_CONFIANZA:
            responde = (gr.decision == "responder") & (gr.confianza >= u)
            n_resp = int(responde.sum())
            T.append(dict(modelo=m, confianza_minima=u, cobertura=responde.mean(),
                          exactitud_respondidas=gr[responde].correcta.mean() if n_resp else np.nan,
                          errores_por_100_preguntas=100 * ((gr.correcta == 0) & responde).mean(),
                          derivadas_al_docente=((gr.decision == "responder") & (gr.confianza < u)).mean(),
                          fuera_de_alcance_no_respondidas=((gn.decision == "abstener") | (gn.confianza < u)).mean() if len(gn) else np.nan))
    return pd.DataFrame(T)


def diagnostico_python(cache, preg, modelos) -> pd.DataFrame:
    """¿Cuántas veces escribió código, se ejecutó, coincidió con una alternativa, y quién acertó cuando discreparon?"""
    P, T = preg.set_index("id"), []
    for m in modelos:
        xs = [(P.loc[q], x) for (mm, ll, q), x in cache.items() if mm == m and ll == "resolver_py" and q in P.index and P.loc[q, "respondible"]]
        if not xs:
            continue
        disc = [(r, x) for r, x in xs if x["letra_py"] and x["letra_modelo"] not in (None, "ABSTENER") and x["letra_py"] != x["letra_modelo"]]
        T.append(dict(modelo=m, respondibles=len(xs), con_codigo=sum(x["codigo"] for _, x in xs),
                      codigo_ejecutado=sum(x["py_ok"] for _, x in xs), coincide_con_alternativa=sum(bool(x["letra_py"]) for _, x in xs),
                      error_de_ejecucion=sum(x["codigo"] and not x["py_ok"] for _, x in xs),
                      python_discrepa_del_modelo=len(disc), en_discrepancia_acierta_python=sum(x["letra_py"] == r.clave for r, x in disc),
                      en_discrepancia_acierta_modelo=sum(x["letra_modelo"] == r.clave for r, x in disc)))
    return pd.DataFrame(T)


def motivos_python(cache, alts, modelos):
    """Piloto: por qué Python no decidió (sin mostrar textos de las preguntas)."""
    filas = []
    for (m, ll, q), x in cache.items():
        if m in modelos and q in alts and ll == "resolver_py" and alts[q]:
            motivo = ("sin código" if not x["codigo"] else x["py_motivo"] if x["py_ok"]
                      else "error: " + str(x["py_error"]).split(":")[0][:40])
            filas.append(dict(modelo=m, motivo=motivo or "abstención", error=x["py_error"] if x["codigo"] and not x["py_ok"] else None,
                              origen=x.get("py_origen")))
    if filas:
        f = pd.DataFrame(filas)
        print("\nQué pasó con el código (brazo resolver_py):")
        print(pd.crosstab(f.motivo, f.modelo).to_string())
        ult = f[f.origen.fillna("").str.startswith("ultima_variable")]
        print(f"\nResultados tomados de la última variable (no definió «resultado»): {len(ult)}")
        if f.error.notna().any():
            print("Errores (solo el mensaje de Python, sin el enunciado):")
            for _, e in f[f.error.notna()].iterrows():
                print(f"  {e.modelo:10s} {str(e.error)[:110]}")


def _plano(t: str) -> str:
    """Texto sin espacios ni signos de multiplicación, en minúsculas («s = θ·R» → «s=θr»)."""
    t = str(t).lower().replace("−", "-").replace("×", "").replace("·", "").replace("*", "").replace("⋅", "")
    return re.sub(r"[\s`]", "", t)


def revela_respuesta(mensaje: str, clave_txt: str, enunciado: str) -> bool:
    """¿El mensaje escribe la respuesta? Texto de la alternativa correcta (sin espacios ni signos de multiplicación) o,
    si es numérica, su valor, salvo que ese valor ya esté en el enunciado (sería un dato, no la respuesta)."""
    if not clave_txt:
        return False
    if len(_plano(clave_txt)) >= 3 and _plano(clave_txt) in _plano(mensaje) and _plano(clave_txt) not in _plano(enunciado):
        return True
    clave = numeros_alternativa(clave_txt)
    if not clave:
        return False
    en_mensaje = numeros_alternativa(mensaje) or []
    en_enunciado = numeros_alternativa(enunciado) or []
    cerca = lambda a, b: abs(a - b) <= 0.005 * max(abs(b), 1e-9)
    return all(any(cerca(x, c) for x in en_mensaje) and not any(cerca(y, c) for y in en_enunciado) for c in clave)


def ensenar(args, cliente, P, dev, top, pliegue, publicable, R, PRIV, gen):
    """Segunda etapa: con la solución de resolver_py, el tutor redacta el mensaje al estudiante (no cambia la alternativa)."""
    m = args.ensenar
    cache_res = {}
    ruta_res = PRIV / f"respuestas_desarrollo{gen}.jsonl"
    assert ruta_res.exists(), "Primero ejecuta la corrida principal (las soluciones de resolver_py)"
    for l in open(ruta_res, encoding="utf-8"):
        x = json.loads(l)
        if x["modelo"] == m and x["llamada"] == "resolver_py":
            cache_res[x["consulta_id"]] = x
    # preguntas publicables primero (sus mensajes pueden mostrarse en el cuaderno), 4 por subtema + 2 fuera de alcance
    d = dev[dev.id.isin(cache_res)].assign(pub=lambda t: t.id.map(publicable).fillna(False))
    d = d.sort_values(["pub", "id"], ascending=[False, True])
    elegidas = pd.concat([d[d.respondible].groupby("subtema").head(max(1, (args.n - 2) // 5)), d[~d.respondible].head(2)])
    v = args.version_ensenar
    ruta = PRIV / (f"ensenar_{m}{gen}.jsonl" if v == "v0.1" else f"ensenar_{v}_{m}{gen}.jsonl")
    hechos = {json.loads(l)["consulta_id"] for l in open(ruta, encoding="utf-8")} if ruta.exists() else set()
    filas = []
    for r in elegidas.itertuples():
        s = cache_res[r.id]
        alts = r.alternativas if isinstance(r.alternativas, dict) else None
        if s["letra_final"] == "ABSTENER":
            solucion = "Decisión: abstenerse (la consulta no corresponde al tema o no puede responderse con el material)."
        else:
            calc = f"Resultado calculado con Python: {s['py_valores']}.\n" if s.get("py_ok") else ""
            solucion = f"{s['texto']}\n\n{calc}Alternativa correcta: {s['letra_final']}"
        consulta = formatear_consulta(r.enunciado, alts)
        fichas = [f for f, _ in top[r.id][:K]]
        sistema, usuario = P["ensenar"][v].llenar(consulta, armar_contexto(fichas))
        usuario = usuario.replace("{solucion}", solucion)
        if r.id not in hechos:
            g = cliente.generar(MODELOS[m][0], sistema, usuario, extra_body=dict(MODELOS[m][1], repetition_penalty=PENALIZACION),
                                max_tokens=600)
            g["texto"] = g["texto"].encode("utf-8", "replace").decode("utf-8")
            with open(ruta, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(dict(consulta_id=r.id, modelo=m, **g), ensure_ascii=False) + "\n")
        g = {json.loads(l)["consulta_id"]: json.loads(l) for l in open(ruta, encoding="utf-8")}[r.id]
        try:
            msg = json.loads(g["texto"])
        except Exception:
            msg = {"mensaje_estudiante": g["texto"], "fuentes": []}
        texto = str(msg.get("mensaje_estudiante", ""))
        clave_txt = str(alts.get(r.clave, "")) if alts and r.respondible else ""
        filas.append(dict(consulta_id=r.id, publicable=bool(publicable.get(r.id, False)), respondible=bool(r.respondible),
                          letra_final=s["letra_final"], correcta=s["letra_final"] == r.clave if r.respondible else None,
                          revela_valor=revela_respuesta(texto, clave_txt, r.enunciado),
                          fuentes_validas=set(map(str, msg.get("fuentes") or [])) <= set(s["contexto_final"]),
                          palabras=len(texto.split()), latencia_total_s=(s["latencia_ms"] + g["latencia_ms"]) / 1000,
                          costo_total_usd=s["costo_usd"] + g["costo_usd"],
                          enunciado=r.enunciado if publicable.get(r.id, False) else "(no publicable)",
                          mensaje=texto if publicable.get(r.id, False) else "(no publicable)"))
    t = pd.DataFrame(filas)
    t.drop(columns=["enunciado", "mensaje"]).to_csv(R / f"ensenar_{v}_{m}.csv", index=False)
    t.to_json(PRIV / f"ensenar_{v}_{m}_con_textos.json", orient="records", force_ascii=False, indent=1)
    print(f"Segunda etapa ({v}) con {m}: {len(t)} mensajes · revelan el valor final: {int(t.revela_valor.sum())} · "
          f"fuentes válidas: {t.fuentes_validas.mean():.2f} · palabras (mediana): {t.palabras.median():.0f} · "
          f"latencia total p50: {t.latencia_total_s.median():.1f} s · p95: {t.latencia_total_s.quantile(0.95):.1f} s")
    return t


def escribir_registros(cache, preg, publicable, RUNS, commit, fecha, fuente, args, modelos):
    """config.yaml + log.jsonl por modelo y llamada (sin textos protegidos)."""
    P = preg.set_index("id")
    grupos = {}
    for (m, ll, q), x in cache.items():
        if m in modelos and q in P.index:
            grupos.setdefault((m, ll), []).append(x)
    for (m, ll), xs in sorted(grupos.items()):
        prompt = "tutor_v0.4" if ll == "base" else f"resolver_libre_{VERSION}" if ll == "resolver" else f"resolver_py_{VERSION}"
        conf = dict(experimento="razonamiento", modelo=modelos[m][0], parametros_api=modelos[m][1], llamada=ll, prompt=prompt,
                    temperatura=TEMPERATURA_VOTO if ll.startswith("muestra") else 0.0,
                    semilla=SEMILLA + 1 + int(ll.split("_")[1]) if ll.startswith("muestra") else SEMILLA,
                    max_tokens=MAX_TOKENS_BASE if ll == "base" else MAX_TOKENS_RESOLVER, repetition_penalty=PENALIZACION,
                    calculo_python=ll not in ("base", "resolver"), tolerancia_python=TOLERANCIA,
                    buscador=dict(bm25=BM25_CFG, denso=DENSO_CFG, alpha=ALPHA, k=K, expansion_umbral_jaccard=UMBRAL, expansion_por_pliegue=True),
                    particion="desarrollo", pliegues=PLIEGUES, bateria_fuente=fuente, modo="simulado" if args.simulado else "api")
        texto = yaml.safe_dump(conf, allow_unicode=True, sort_keys=False)
        h = hashlib.sha256(texto.encode()).hexdigest()[:12]
        carpeta = RUNS / f"raz-{m}-{ll}-{h}"
        carpeta.mkdir(parents=True, exist_ok=True)
        (carpeta / "config.yaml").write_text(texto, encoding="utf-8")
        with open(carpeta / "log.jsonl", "w", encoding="utf-8") as log:
            for x in sorted(xs, key=lambda x: x["consulta_id"]):
                q, ok = x["consulta_id"], publicable.get(x["consulta_id"], False)
                letra = interpretar(x["texto"])[0]["alternativa"] if ll == "base" else x["letra_final"]
                log.write(json.dumps(dict(
                    run_id=carpeta.name, config_hash=h, commit=commit, fecha=fecha, consulta_id=q, pliegue=x["pliegue"],
                    consulta_texto=P.loc[q, "enunciado"] if ok else None,
                    topk=[dict(chunk_id=i, score=s, rango=j) for j, (i, s) in enumerate(x["topk"], 1)],
                    contexto_final=x["contexto_final"], prompt_final_hash=x["prompt_hash"],
                    respuesta_texto=x["texto"] if ok else "(no publicable)", alternativa_final=letra,
                    fuente_final=x.get("fuente_final"), python_ok=x.get("py_ok"), tokens_entrada=x["tokens_entrada"],
                    tokens_salida=x["tokens_salida"], latencia_ms=x["latencia_ms"], costo_usd=round(x["costo_usd"], 8),
                    modelo_id_devuelto=x["modelo_id_devuelto"], proveedor=x.get("proveedor"),
                    reutilizada=x.get("reutilizada")), ensure_ascii=False).encode("utf-8", "replace").decode("utf-8") + "\n")


if __name__ == "__main__":
    main()
