"""Sprint «modelos pequeños y dosis de contexto»: ¿con qué modelo pequeño y con cuántas fichas el RAG mejora la exactitud?

Diseño (todo en la partición de DESARROLLO; validación y evaluación final no se usan):
  - modelos   : Llama 3.1 8B, Llama 3.2 3B, Gemma 3 12B y Gemma 3 4B (Qwen3 8B estaba previsto, pero OpenRouter lo retiró)
  - contexto  : sin RAG / con RAG y k = 1, 2, 3 o 5 fichas (las k primeras del mismo ranking)
  - plantilla : tutor_v0.4 (v0.3 + regla de brevedad; ver prompts/README.md). --plantilla v0.3 reproduce el primer piloto
  - preguntas : las 200 de desarrollo (180 respondibles + 20 fuera de alcance), en 5 particiones (StratifiedGroupKFold
                por subtema y familia). En cada partición, el índice de expansión se construye SIN las preguntas de esa
                partición (filtro de Jaccard ≤ 0,45 frente a todo lo que no es entrenamiento): ninguna pregunta se
                responde con un índice que la contenga.

Selección honesta de k: para cada modelo, k se elige con validación cruzada anidada (en cada partición externa se
elige el k con mayor exactitud en las otras cuatro y se aplica a esa partición).

Uso:
  python experiments/modelos_pequenos/ejecutar.py --simulado                 # flujo completo sin API
  python experiments/modelos_pequenos/ejecutar.py --verificar                # ¿qué modelos responden hoy en OpenRouter?
  python experiments/modelos_pequenos/ejecutar.py --piloto 10                # 10 preguntas, todas las configuraciones
  python experiments/modelos_pequenos/ejecutar.py                            # corrida principal (Colab)
  python experiments/modelos_pequenos/ejecutar.py --local llama3.1:8b --k 1 --dispositivo gpu --n 30
                                                                              # prueba en equipo propio (Ollama)
Las respuestas se guardan a medida que llegan: si Colab se desconecta, volver a ejecutar retoma sin pagar dos veces.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.model_selection import StratifiedGroupKFold

RAIZ = Path(__file__).resolve().parents[2]
DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))
from rag.chatbot import (ALPHA, BM25_CFG, DENSO_CFG, ClienteLLM, ClienteOllama, ClienteSimulado, CodificadorE5,  # noqa: E402
                         CodificadorPrueba, Plantilla, Recuperador, armar_contexto, formatear_consulta, interpretar)
from rag.expansion import filtrar  # noqa: E402
from rag.metricas import diferencia_pareada, ic_bootstrap  # noqa: E402

SEMILLA, UMBRAL, PLIEGUES = 20261015, 0.45, 5
PLANTILLA_DEFECTO = "v0.4"
# Segundo piloto (v0.4): los modelos pequeños seguían cortándose en bucles con decodificación voraz (temperatura 0).
# Se agrega una penalización leve a la repetición y un límite de salida menor, iguales en todas las configuraciones.
MAX_TOKENS_DEFECTO, PENALIZACION_DEFECTO = 1200, 1.1
KS = (1, 2, 3, 5)
CONTEXTOS = ["sin_rag"] + [f"k{k}" for k in KS]
# nombre corto → (id en OpenRouter, parámetros adicionales de la API)
MODELOS = {
    "llama-8b": ("meta-llama/llama-3.1-8b-instruct", {}),
    "llama-3b": ("meta-llama/llama-3.2-3b-instruct", {}),
    "gemma-12b": ("google/gemma-3-12b-it", {}),
    "gemma-4b": ("google/gemma-3-4b-it", {}),
    "qwen-8b": ("qwen/qwen3-8b", {"reasoning": {"enabled": False}}),   # modelo híbrido: sin «pensamiento» oculto
}
# Qwen3 8B fue retirado de OpenRouter (diciembre de 2026); queda definido por si vuelve a estar disponible
MODELOS_DEFECTO = ["llama-8b", "llama-3b", "gemma-12b", "gemma-4b"]
HILOS = 4   # con 8 hilos los proveedores devolvían límites de velocidad (RateLimitError)


def cargar_bateria():
    privada = RAIZ / "data/bateria/privado/bateria_v4_completa.jsonl"
    publica = RAIZ / "data/bateria/bateria_v4_publica.jsonl"
    ruta = privada if privada.exists() else publica
    bat = pd.DataFrame([json.loads(l) for l in open(ruta, encoding="utf-8")])
    pub = pd.DataFrame([json.loads(l) for l in open(publica, encoding="utf-8")])
    publicable = dict(zip(pub.id, pub.texto_publicable.astype(bool) & pub.enunciado.fillna("").ne("")))
    fuente = "completa (privada)" if ruta == privada else "pública (sin las preguntas de libros protegidos)"
    return bat[bat.enunciado.fillna("").ne("")].reset_index(drop=True), publicable, fuente


def particiones(dev: pd.DataFrame) -> dict:
    """Pliegue (0–4) de cada pregunta de desarrollo; las familias no se separan entre pliegues."""
    cv = StratifiedGroupKFold(PLIEGUES, shuffle=True, random_state=SEMILLA)
    return {dev.id.iloc[i]: f for f, (_, te) in enumerate(cv.split(dev, dev.subtema, dev.familia)) for i in te}


def contextos_por_pregunta(bat, dev, pliegue, simulado):
    """Para cada pregunta: las 5 primeras fichas del buscador construido SIN su pliegue. Devuelve también la expansión usada."""
    corpus = [json.loads(l) for l in open(RAIZ / "data/corpus/processed/corpus_v5_1.jsonl", encoding="utf-8")]
    cod = CodificadorPrueba() if simulado else CodificadorE5(DENSO_CFG["modelo"])
    top, expansion = {}, {}
    for f in range(PLIEGUES):
        prueba = dev[dev.id.map(pliegue) == f]
        entren = dev[dev.respondible & ~dev.id.isin(prueba.id)]
        usar, jmax = filtrar(entren, bat[~bat.id.isin(entren.id)], UMBRAL)
        rec = Recuperador(corpus, usar, cod, ALPHA)
        expansion[f] = dict(ids=[r.id for r in usar], jaccard_max=round(max(jmax[r.id] for r in usar), 3))
        for r in prueba.itertuples():
            consulta = formatear_consulta(r.enunciado, r.alternativas if isinstance(r.alternativas, dict) else None)
            top[r.id] = [(c, s) for c, s in rec.buscar(consulta, max(KS))]
    return top, expansion


def mcnemar_exacto(a: np.ndarray, b: np.ndarray) -> dict:
    from scipy.stats import binomtest
    solo_a, solo_b = int(((a == 1) & (b == 0)).sum()), int(((a == 0) & (b == 1)).sum())
    p = binomtest(min(solo_a, solo_b), solo_a + solo_b, 0.5).pvalue if solo_a + solo_b else 1.0
    return dict(solo_a=solo_a, solo_b=solo_b, p_mcnemar=float(p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--simulado", action="store_true")
    ap.add_argument("--verificar", action="store_true", help="prueba una llamada mínima a cada modelo")
    ap.add_argument("--piloto", type=int, default=0, help="n preguntas de desarrollo, todas las configuraciones")
    ap.add_argument("--modelos", nargs="+", default=MODELOS_DEFECTO, choices=list(MODELOS))
    ap.add_argument("--local", default=None, help="nombre del modelo en Ollama (prueba en equipo propio)")
    ap.add_argument("--k", type=int, default=1, help="fichas para la prueba local (0 = sin RAG)")
    ap.add_argument("--dispositivo", default="gpu", help="etiqueta de la prueba local (gpu / cpu)")
    ap.add_argument("--n", type=int, default=30, help="preguntas de la prueba local")
    ap.add_argument("--hilos", type=int, default=HILOS)
    ap.add_argument("--plantilla", default=PLANTILLA_DEFECTO, help="versión de la plantilla del tutor")
    ap.add_argument("--max-tokens", type=int, default=MAX_TOKENS_DEFECTO, dest="max_tokens")
    ap.add_argument("--penalizacion", type=float, default=PENALIZACION_DEFECTO,
                    help="repetition_penalty de la API (1.0 = sin penalización)")
    args = ap.parse_args()
    global PLANTILLA
    PLANTILLA = args.plantilla

    if args.verificar:
        return verificar(args.modelos)
    sufijo = "_simulado" if args.simulado else ""
    etapa = "local" if args.local else "piloto" if args.piloto else "desarrollo"
    # los parámetros de generación forman parte del nombre de la caché: respuestas obtenidas con otros parámetros no se reutilizan
    sufijo_gen = f"_t{args.max_tokens}_p{args.penalizacion}"
    R, PRIV = DIR / f"resultados{sufijo}" / PLANTILLA, DIR / f"privado{sufijo}" / PLANTILLA
    RUNS = DIR / f"runs{sufijo}" / PLANTILLA / (etapa if etapa != "desarrollo" else "")
    for d in (R, PRIV, RUNS):
        d.mkdir(parents=True, exist_ok=True)

    bat, publicable, fuente = cargar_bateria()
    dev = bat[bat.particion == "desarrollo"].reset_index(drop=True)
    pliegue = particiones(dev)
    commit = subprocess.run(["git", "-C", str(RAIZ), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    fecha = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).isoformat(timespec="seconds")

    # ---- preguntas
    if etapa == "piloto":
        preg = pd.concat([g.sample(max(1, args.piloto // 5), random_state=SEMILLA) for _, g in dev.groupby("subtema")]).reset_index(drop=True)
    elif etapa == "local":
        preg = pd.concat([g.sample(max(1, args.n // 5), random_state=SEMILLA)
                          for _, g in dev[dev.respondible].groupby("subtema")]).reset_index(drop=True)
    else:
        preg = dev
    assert set(preg.particion) == {"desarrollo"}, "Este sprint usa solo desarrollo"

    top, expansion = contextos_por_pregunta(bat, dev, pliegue, args.simulado)
    p_rag, p_sin = Plantilla(RAIZ / f"prompts/tutor_{PLANTILLA}.txt"), Plantilla(RAIZ / f"prompts/tutor_{PLANTILLA}_sin_rag.txt")

    if etapa == "local":
        modelos = {args.local: (args.local, {})}
        contextos = ["sin_rag" if args.k == 0 else f"k{args.k}"]
        # API nativa de Ollama: recibe la misma penalización por repetición que la API y una ventana de contexto de 8192
        # tokens (la vía compatible con OpenAI no los recibía; ver README). Caché con otro nombre: no se mezcla con aquella.
        cliente = ClienteSimulado() if args.simulado else ClienteOllama(max_tokens=args.max_tokens, num_ctx=8192)
        cache_ruta = PRIV / f"respuestas_local_nativo_{args.local.replace(':', '_')}_{args.dispositivo}{sufijo_gen}.jsonl"
        hilos = 1   # en un equipo propio las consultas llegan de una en una (como en el uso real)
    else:
        modelos = {m: MODELOS[m] for m in args.modelos}
        contextos = CONTEXTOS
        cliente = ClienteSimulado() if args.simulado else ClienteLLM(max_tokens=args.max_tokens)
        cache_ruta = PRIV / f"respuestas_{etapa}{sufijo_gen}.jsonl"
        hilos = args.hilos

    cache, lock = {}, threading.Lock()
    if cache_ruta.exists():
        for l in open(cache_ruta, encoding="utf-8"):
            x = json.loads(l)
            x["respuesta"], x["formato_ok"] = interpretar(x["texto"])
            cache[x["modelo"], x["contexto"], x["consulta_id"]] = x
    tareas = [(m, c, r) for m in modelos for c in contextos for r in preg.itertuples() if (m, c, r.id) not in cache]
    print(f"Plantilla {PLANTILLA} · batería {fuente} · etapa {etapa} · {len(preg)} preguntas · modelos {list(modelos)} · "
          f"contextos {contextos} · en caché {len(cache)} · por pedir {len(tareas)}")

    def una(m, c, r):
        consulta = formatear_consulta(r.enunciado, r.alternativas if isinstance(r.alternativas, dict) else None)
        k = 0 if c == "sin_rag" else int(c[1:])
        fichas = [f for f, _ in top[r.id][:k]]
        sistema, usuario = (p_sin.llenar(consulta) if k == 0 else p_rag.llenar(consulta, armar_contexto(fichas)))
        extra = dict(modelos[m][1], **({"repetition_penalty": args.penalizacion} if args.penalizacion != 1.0 else {}))
        g = cliente.generar(modelos[m][0], sistema, usuario, extra_body=extra)
        # Algunos modelos devuelven a veces caracteres inválidos (sustitutos sueltos); se reemplazan por "?" para poder guardar
        g["texto"] = g["texto"].encode("utf-8", "replace").decode("utf-8")
        resp, ok = interpretar(g["texto"])
        x = dict(modelo=m, contexto=c, consulta_id=r.id, pliegue=pliegue[r.id], **g, respuesta=resp, formato_ok=ok,
                 contexto_final=[f["id"] for f in fichas], topk=[(f["id"], round(s, 4)) for f, s in top[r.id][:k]],
                 prompt_hash=hashlib.sha256((sistema + "\n" + usuario).encode()).hexdigest()[:12])
        with lock:
            with open(cache_ruta, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(x, ensure_ascii=False).encode("utf-8", "replace").decode("utf-8") + "\n")
            cache[m, c, r.id] = x
        return x

    with ThreadPoolExecutor(max_workers=hilos) as ex:
        fut = [ex.submit(una, *t) for t in tareas]
        for i, f in enumerate(as_completed(fut), 1):
            f.result()
            if i % 100 == 0 or i == len(fut):
                print(f"  {i}/{len(fut)}")

    pc = calificar(cache, preg, modelos, contextos)
    escribir_registros(pc, cache, preg, publicable, RUNS, commit, fecha, fuente, args, modelos, expansion)
    nombre = f"_{args.local.replace(':', '_')}_{args.dispositivo}" if etapa == "local" else ""
    pc.to_csv(R / f"por_consulta_{etapa}{nombre}.csv", index=False)
    if etapa == "local":
        return resumen_local(pc, R / f"local{nombre}.csv", args, cache)
    tabla = tabla_configuraciones(pc)
    tabla.round(4).to_csv(R / f"tabla_configuraciones_{etapa}.csv", index=False)
    pd.set_option("display.width", 220)
    print(tabla[["modelo", "contexto", "n", "exactitud", "ic95", "exactitud_teoria", "exactitud_practica",
                 "abstencion_correcta", "formato_ok", "truncadas", "latencia_p50_ms", "costo_por_1000_consultas_usd"]].round(3).to_string(index=False))
    print(f"Costo de esta etapa: US$ {pc.costo_usd.sum():.4f}")
    if etapa == "piloto":
        return diagnostico_cortes(cache, pc)
    comp, elegidos = comparaciones(pc, modelos)
    comp.round(4).to_csv(R / "comparaciones.csv", index=False)
    elegidos.to_csv(R / "k_elegido_por_pliegue.csv", index=False)
    seg = segun_recuperacion(pc)
    seg.round(4).to_csv(R / "exactitud_segun_recuperacion.csv", index=False)
    json.dump(dict(fecha=fecha, commit=commit, plantilla=PLANTILLA, bateria=fuente, modo="simulado" if args.simulado else "api",
                   modelos={m: v[0] for m, v in modelos.items()}, contextos=contextos, n_preguntas=len(preg),
                   n_respondibles=int(preg.respondible.sum()), pliegues={str(f): [q for q, p in pliegue.items() if p == f] for f in range(PLIEGUES)},
                   expansion_por_pliegue={str(f): v for f, v in expansion.items()}, costo_total_usd=round(float(pc.costo_usd.sum()), 4),
                   validacion_usada=False, evaluacion_final_usada=False, version_scikit_learn=__import__("sklearn").__version__),
              open(R / "resumen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(comp[comp.comparacion.str.contains("elegido")].round(3).to_string(index=False))


def verificar(modelos):
    cliente = ClienteLLM(max_tokens=20)
    for m in modelos:
        mid, extra = MODELOS[m]
        try:
            g = cliente.generar(mid, "Responde solo en JSON.", 'Devuelve {"ok": true}', extra_body=extra)
            print(f"  {m:10s} {mid:36s} disponible · proveedor {g['proveedor']} · {g['latencia_ms']} ms")
        except Exception as e:
            print(f"  {m:10s} {mid:36s} NO disponible: {type(e).__name__}: {str(e)[:120]}")


def calificar(cache, preg, modelos, contextos) -> pd.DataFrame:
    P, filas = preg.set_index("id"), []
    for (m, c, q), x in cache.items():
        if q not in P.index or m not in modelos or c not in contextos:
            continue
        r, d = P.loc[q], x["respuesta"]
        abst, resp = d["decision"] == "abstener", bool(r.respondible)
        rel = set(r.unidades_relevantes or [])
        f = dict(consulta_id=q, modelo=m, contexto=c, k=0 if c == "sin_rag" else int(c[1:]), pliegue=x["pliegue"],
                 subtema=r.subtema, componente=r.componente, respondible=resp, decision=d["decision"], alternativa=d["alternativa"],
                 formato_ok=x["formato_ok"], truncada=x.get("fin") == "length", tokens_entrada=x["tokens_entrada"],
                 tokens_salida=x["tokens_salida"], latencia_ms=x["latencia_ms"], costo_usd=x["costo_usd"],
                 correcta=int(resp and not abst and d["alternativa"] == r.clave) if resp else np.nan,
                 abstencion_indebida=int(abst) if resp else np.nan, abstencion_correcta=int(abst) if not resp else np.nan)
        if c != "sin_rag":
            f["ficha_relevante_en_contexto"] = int(bool(rel & set(x["contexto_final"]))) if resp else np.nan
            f["fuentes_validas"] = int(set(d["fuentes"]) <= set(x["contexto_final"]))
        filas.append(f)
    return pd.DataFrame(filas).sort_values(["modelo", "k", "consulta_id"]).reset_index(drop=True)


def tabla_configuraciones(pc) -> pd.DataFrame:
    T = []
    for (m, c), g in pc.groupby(["modelo", "contexto"], sort=False):
        gr, gn = g[g.respondible], g[~g.respondible]
        lo, hi = ic_bootstrap(gr.correcta) if len(gr) else (np.nan, np.nan)
        T.append(dict(modelo=m, contexto=c, k=g.k.iloc[0], n=len(g), exactitud=gr.correcta.mean(), ic95=f"[{lo:.3f}; {hi:.3f}]",
                      exactitud_teoria=gr[gr.componente == "teoria"].correcta.mean(),
                      exactitud_practica=gr[gr.componente == "practica"].correcta.mean(),
                      abstencion_indebida=gr.abstencion_indebida.mean(), abstencion_correcta=gn.abstencion_correcta.mean() if len(gn) else np.nan,
                      formato_ok=g.formato_ok.mean(), truncadas=int(g.truncada.sum()),
                      fuentes_validas=g["fuentes_validas"].mean() if "fuentes_validas" in g else np.nan,
                      tokens_entrada=g.tokens_entrada.mean(), tokens_salida=g.tokens_salida.mean(),
                      latencia_p50_ms=g.latencia_ms.median(), latencia_p95_ms=g.latencia_ms.quantile(0.95),
                      costo_por_1000_consultas_usd=g.costo_usd.mean() * 1000, costo_total_usd=g.costo_usd.sum()))
    return pd.DataFrame(T).sort_values(["modelo", "k"]).reset_index(drop=True)


def comparaciones(pc, modelos):
    """Cada k frente a sin RAG (mismas preguntas) y el k elegido por validación cruzada anidada frente a sin RAG."""
    C, E = [], []
    r = pc[pc.respondible]
    for m in modelos:
        g = r[r.modelo == m]
        if g.empty:
            continue
        ids = sorted(g.consulta_id.unique())
        acc = {c: g[g.contexto == c].set_index("consulta_id").correcta.reindex(ids).to_numpy() for c in CONTEXTOS if (g.contexto == c).any()}
        if "sin_rag" not in acc:
            continue
        base = acc["sin_rag"]
        for c in [c for c in CONTEXTOS[1:] if c in acc]:
            d, mc = diferencia_pareada(base, acc[c]), mcnemar_exacto(acc[c], base)
            C.append(dict(modelo=m, comparacion=f"{c} − sin RAG", exactitud_sin_rag=np.nanmean(base), exactitud_rag=np.nanmean(acc[c]),
                          diferencia=d["diferencia"], ic95=f"[{d['ic95'][0]:+.3f}; {d['ic95'][1]:+.3f}]", p_bootstrap=d["p_bootstrap"],
                          solo_rag_acierta=mc["solo_a"], solo_sin_rag_acierta=mc["solo_b"], p_mcnemar=mc["p_mcnemar"]))
        # validación cruzada anidada: en cada pliegue externo, el k con mejor exactitud en los otros cuatro (empate → menor k)
        plg = g[g.contexto == "sin_rag"].set_index("consulta_id").pliegue.reindex(ids).to_numpy()
        elegido = np.full(len(ids), np.nan)
        for f in range(PLIEGUES):
            dentro, fuera = plg == f, plg != f
            if not dentro.any():
                continue
            puntajes = {c: np.nanmean(acc[c][fuera]) for c in CONTEXTOS[1:] if c in acc}
            mejor = max(puntajes, key=lambda c: (round(puntajes[c], 6), -int(c[1:])))
            elegido[dentro] = acc[mejor][dentro]
            E.append(dict(modelo=m, pliegue=f, k_elegido=int(mejor[1:]), exactitud_entrenamiento=round(puntajes[mejor], 4)))
        d, mc = diferencia_pareada(base, elegido), mcnemar_exacto(elegido, base)
        C.append(dict(modelo=m, comparacion="RAG (k elegido por VC anidada) − sin RAG", exactitud_sin_rag=np.nanmean(base),
                      exactitud_rag=np.nanmean(elegido), diferencia=d["diferencia"], ic95=f"[{d['ic95'][0]:+.3f}; {d['ic95'][1]:+.3f}]",
                      p_bootstrap=d["p_bootstrap"], solo_rag_acierta=mc["solo_a"], solo_sin_rag_acierta=mc["solo_b"], p_mcnemar=mc["p_mcnemar"]))
    return pd.DataFrame(C), pd.DataFrame(E)


def segun_recuperacion(pc):
    g = pc[pc.respondible & (pc.contexto != "sin_rag")].copy()
    g["recupero"] = np.where(g.ficha_relevante_en_contexto == 1, "ficha relevante en el contexto", "sin ficha relevante")
    return g.groupby(["modelo", "contexto", "recupero"]).agg(n=("correcta", "size"), exactitud=("correcta", "mean")).reset_index()


def diagnostico_cortes(cache, pc):
    """Respuestas cortadas por modelo y cuántas parecen un bucle (el final se repite)."""
    filas = []
    for (m, c, q), x in cache.items():
        if x.get("fin") != "length":
            continue
        cola = x["texto"][-1200:]
        trozos = [cola[i:i + 30] for i in range(0, len(cola) - 30, 10)]
        bucle = len(trozos) > 0 and len(set(trozos)) / len(trozos) < 0.6
        filas.append(dict(modelo=m, contexto=c, bucle=bucle))
    if not filas:
        print("Sin respuestas cortadas.")
        return
    d = pd.DataFrame(filas).groupby("modelo").agg(cortadas=("bucle", "size"), en_bucle=("bucle", "sum"))
    print("Respuestas cortadas (y cuántas parecen bucle):")
    print(d.to_string())


def resumen_local(pc, ruta, args, cache):
    """Latencia total y, por separado, velocidad de lectura (pregunta + fichas) y de escritura (respuesta)."""
    x = pd.DataFrame([cache[args.local, c, q] for c, q in zip(pc.contexto, pc.consulta_id)])
    lect = x.tokens_entrada / x.get("segundos_lectura", pd.Series(np.nan, index=x.index)).replace(0, np.nan)
    escr = x.tokens_salida / x.get("segundos_escritura", pd.Series(np.nan, index=x.index)).replace(0, np.nan)
    t = pd.DataFrame([dict(modelo=args.local, dispositivo=args.dispositivo, k=args.k, n=len(pc), exactitud=pc.correcta.mean(),
                           formato_ok=pc.formato_ok.mean(), truncadas=int(pc.truncada.sum()), latencia_p50_s=pc.latencia_ms.median() / 1000,
                           latencia_p95_s=pc.latencia_ms.quantile(0.95) / 1000, tokens_entrada_medio=pc.tokens_entrada.mean(),
                           tokens_salida_medio=pc.tokens_salida.mean(), lectura_tokens_por_s=lect.median(),
                           escritura_tokens_por_s=escr.median())])
    t.round(3).to_csv(ruta, index=False)
    print(t.round(3).to_string(index=False))


def escribir_registros(pc, cache, preg, publicable, RUNS, commit, fecha, fuente, args, modelos, expansion):
    """config.yaml + log.jsonl por modelo y contexto (esquema de evaluation/log_schema.json, sin textos protegidos)."""
    P = preg.set_index("id")
    for (m, c), g in pc.groupby(["modelo", "contexto"]):
        conf = dict(experimento="modelos-pequenos", modelo=modelos[m][0], parametros_api=modelos[m][1], contexto=c,
                    plantilla=f"tutor_{PLANTILLA}" + ("_sin_rag" if c == "sin_rag" else ""), temperatura=0.0, max_tokens=args.max_tokens, repetition_penalty=args.penalizacion,
                    buscador=None if c == "sin_rag" else dict(bm25=BM25_CFG, denso=DENSO_CFG, alpha=ALPHA, k=int(c[1:]),
                                                               expansion_umbral_jaccard=UMBRAL, expansion_por_pliegue=True),
                    particion="desarrollo", pliegues=PLIEGUES, semilla=SEMILLA, bateria_fuente=fuente,
                    modo="simulado" if args.simulado else ("local" if args.local else "api"), dispositivo=args.dispositivo if args.local else None)
        texto = yaml.safe_dump(conf, allow_unicode=True, sort_keys=False)
        h = hashlib.sha256(texto.encode()).hexdigest()[:12]
        carpeta = RUNS / f"mp-{m.replace(':', '_')}-{c}-{h}"
        carpeta.mkdir(parents=True, exist_ok=True)
        (carpeta / "config.yaml").write_text(texto, encoding="utf-8")
        with open(carpeta / "log.jsonl", "w", encoding="utf-8") as log:
            for q in g.consulta_id:
                x, ok = cache[m, c, q], publicable.get(q, False)
                d = x["respuesta"]
                log.write(json.dumps(dict(
                    run_id=carpeta.name, config_hash=h, commit=commit, fecha=fecha, consulta_id=q, pliegue=x["pliegue"],
                    consulta_texto=P.loc[q, "enunciado"] if ok else None,
                    topk=[dict(chunk_id=i, score=s, rango=j) for j, (i, s) in enumerate(x["topk"], 1)],
                    contexto_final=x["contexto_final"], prompt_final_hash=x["prompt_hash"],
                    respuesta_json=d if ok else dict(decision=d["decision"], alternativa=d["alternativa"], fuentes=d["fuentes"], texto="(no publicable)"),
                    decision_final=d["decision"], tokens_entrada=x["tokens_entrada"], tokens_salida=x["tokens_salida"],
                    latencia_ms=x["latencia_ms"], costo_usd=round(x["costo_usd"], 8), modelo_id_devuelto=x["modelo_id_devuelto"],
                    proveedor=x.get("proveedor")), ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
