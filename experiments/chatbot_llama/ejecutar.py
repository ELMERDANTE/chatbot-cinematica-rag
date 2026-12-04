"""Último sprint: el chatbot completo con Llama, CON RAG frente a SIN RAG.

Diseño (factorial 2 × 2, mismas preguntas en todas las celdas, pareado):
  - condición : con RAG (buscador adoptado + tutor_vX) / sin RAG (mismo LLM, tutor_vX_sin_rag); X = --plantilla
  - modelo    : Llama 3.3 70B (principal) / Llama 3.1 8B (barato)
  - preguntas : partición de VALIDACIÓN completa (72 respondibles de alternativas + 8 fuera de alcance).
                La evaluación final no se toca. Desarrollo no sirve aquí: sus preguntas están dentro del
                índice (expansión supervisada) y el resultado con RAG quedaría inflado.

Medidas automáticas (por consulta):
  - correcta            : la alternativa interna coincide con la clave (respondibles; abstenerse cuenta como no correcta)
  - abstencion_correcta : se abstiene en una pregunta fuera de alcance
  - abstencion_indebida : se abstiene en una pregunta respondible
  - formato_ok          : JSON válido con los campos de la plantilla
  - fuentes_validas     : todas las fuentes citadas estaban en el contexto entregado (solo con RAG)
  - tokens, latencia, costo
La rúbrica experta (afirmaciones no sustentadas, calidad socrática) se hace aparte, a ciegas, con la hoja
privado/hoja_revision_ciega.csv que genera este script.

Uso:
  python experiments/chatbot_llama/ejecutar.py --simulado          # todo el flujo sin API ni Hugging Face
  python experiments/chatbot_llama/ejecutar.py --piloto 6          # 6 preguntas de desarrollo, prueba de formato y costo
  python experiments/chatbot_llama/ejecutar.py                     # corrida principal (Colab, con OPENROUTER_API_KEY)
  python experiments/chatbot_llama/ejecutar.py --docente consultas_docente.csv   # cuestionario del docente

Las respuestas se guardan a medida que llegan (privado/respuestas.jsonl): si Colab se desconecta, volver a
ejecutar retoma donde quedó sin pagar dos veces.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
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
from rag.chatbot import (ALPHA, BM25_CFG, DENSO_CFG, K_CONTEXTO, MAX_TOKENS, Chatbot, ClienteLLM, ClienteSimulado,  # noqa: E402
                         CodificadorE5, CodificadorPrueba, Plantilla, Recuperador, formatear_consulta, interpretar)
from rag.expansion import filtrar  # noqa: E402
from rag.metricas import diferencia_pareada, ic_bootstrap, recall_at  # noqa: E402

SEMILLA, UMBRAL = 20261015, 0.45
MODELOS = {"llama-70b": "meta-llama/llama-3.3-70b-instruct", "llama-8b": "meta-llama/llama-3.1-8b-instruct"}
CONDICIONES = ("con_rag", "sin_rag")
PLANTILLA = "v0.3"        # vigente; v0.2 se conserva como primera corrida (ver README)
N_REVISION = 30           # preguntas de validación que van a la hoja de revisión ciega (modelo principal)
HILOS = 4


def cargar_bateria():
    privada = RAIZ / "data/bateria/privado/bateria_v4_completa.jsonl"
    publica = RAIZ / "data/bateria/bateria_v4_publica.jsonl"
    ruta = privada if privada.exists() else publica
    bat = pd.DataFrame([json.loads(l) for l in open(ruta, encoding="utf-8")])
    pub = pd.DataFrame([json.loads(l) for l in open(publica, encoding="utf-8")])
    publicable = dict(zip(pub.id, pub.texto_publicable.astype(bool) & pub.enunciado.fillna("").ne("")))
    fuente = "completa (privada)" if ruta == privada else "pública (sin las preguntas de libros protegidos)"
    return bat[bat.enunciado.fillna("").ne("")].reset_index(drop=True), publicable, fuente


def construir(bat: pd.DataFrame, excluir=(), simulado: bool = False, plantilla: str = PLANTILLA):
    """Chatbot completo. Buscador: expansión con preguntas de desarrollo (sin las de `excluir`) filtradas con
    Jaccard ≤ 0,45 frente a todo lo que no es entrenamiento. Devuelve (chatbot, preguntas usadas, jaccard máx.)."""
    corpus = [json.loads(l) for l in open(RAIZ / "data/corpus/processed/corpus_v5_1.jsonl", encoding="utf-8")]
    dev = bat[(bat.particion == "desarrollo") & bat.respondible]
    entren = dev[~dev.id.isin(set(excluir))]
    usar, jmax = filtrar(entren, bat[~bat.id.isin(entren.id)], UMBRAL)
    cod = CodificadorPrueba() if simulado else CodificadorE5(DENSO_CFG["modelo"])
    cliente = ClienteSimulado() if simulado else ClienteLLM()
    bot = Chatbot(Recuperador(corpus, usar, cod, ALPHA), Plantilla(RAIZ / f"prompts/tutor_{plantilla}.txt"),
                  Plantilla(RAIZ / f"prompts/tutor_{plantilla}_sin_rag.txt"), cliente)
    return bot, usar, jmax


def mcnemar_exacto(a: np.ndarray, b: np.ndarray) -> dict:
    """Prueba exacta de McNemar (binomial sobre los pares discordantes). a, b: aciertos 0/1 pareados."""
    from scipy.stats import binomtest
    solo_a, solo_b = int(((a == 1) & (b == 0)).sum()), int(((a == 0) & (b == 1)).sum())
    p = binomtest(min(solo_a, solo_b), solo_a + solo_b, 0.5).pvalue if solo_a + solo_b else 1.0
    return dict(solo_a=solo_a, solo_b=solo_b, p_mcnemar=float(p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--simulado", action="store_true", help="LLM y embeddings simulados (sin API)")
    ap.add_argument("--piloto", type=int, default=0, help="n preguntas de desarrollo para probar formato y costo")
    ap.add_argument("--docente", type=str, default=None, help="CSV con columnas id,consulta (cuestionario del docente)")
    ap.add_argument("--modelos", nargs="+", default=list(MODELOS), choices=list(MODELOS))
    ap.add_argument("--hilos", type=int, default=HILOS)
    ap.add_argument("--plantilla", default=PLANTILLA, help="versión de la plantilla del tutor (v0.2, v0.3, …)")
    args = ap.parse_args()
    modo = "simulado" if args.simulado else "api"
    etapa = "docente" if args.docente else "piloto" if args.piloto else "validacion"
    # Pilotos de distinto tamaño usan índices distintos (excluyen sus propias preguntas): no comparten caché
    clave_etapa = f"piloto{args.piloto}" if etapa == "piloto" else etapa
    sufijo = "_simulado" if args.simulado else ""
    # Cada versión de la plantilla tiene sus propias carpetas: no se mezclan ni se sobrescriben corridas
    R, PRIV = DIR / f"resultados{sufijo}" / args.plantilla, DIR / f"privado{sufijo}" / args.plantilla
    RUNS = DIR / (f"runs{sufijo}" if etapa == "validacion" else f"runs_{etapa}{sufijo}") / args.plantilla
    if etapa == "piloto":
        RUNS = RUNS / clave_etapa   # pilotos de distinto tamaño pueden tener la misma configuración
    for d in (R, PRIV, RUNS):
        d.mkdir(parents=True, exist_ok=True)

    bat, publicable, fuente = cargar_bateria()
    dev = bat[(bat.particion == "desarrollo") & bat.respondible]
    commit = subprocess.run(["git", "-C", str(RAIZ), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    fecha = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).isoformat(timespec="seconds")

    # ---- preguntas a responder
    if etapa == "validacion":
        preg = bat[bat.particion == "validacion"].copy()
    elif etapa == "piloto":
        preg = dev.sample(args.piloto, random_state=SEMILLA).copy()
    else:
        d = pd.read_csv(args.docente)
        preg = pd.DataFrame(dict(id=d.id.astype(str), enunciado=d.consulta, alternativas=None, clave=None, respondible=None,
                                 particion="docente", unidades_relevantes=[[] for _ in range(len(d))], componente=None,
                                 subtema=None))
        publicable.update({i: False for i in preg.id})   # las consultas del docente no se publican salvo que él decida
    assert "evaluacion_final" not in set(preg.particion), "La evaluación final no se usa en este sprint"

    bot, usar, jmax = construir(bat, excluir=set(preg.id), simulado=args.simulado, plantilla=args.plantilla)
    print(f"Plantilla {args.plantilla} · batería {fuente} · etapa {etapa} · {len(preg)} preguntas · modelos {args.modelos} · "
          f"expansión con {len(usar)} preguntas de desarrollo · modo {modo}")

    # ---- respuestas (con caché: se retoma si se corta)
    cache_ruta = PRIV / f"respuestas_{clave_etapa}.jsonl"
    cache = {}
    if cache_ruta.exists():
        for l in open(cache_ruta, encoding="utf-8"):
            x = json.loads(l)
            # Se vuelve a interpretar el texto crudo con el lector vigente: corregir el lector no requiere volver a llamar a la API
            x["respuesta"], x["formato_ok"] = interpretar(x["texto"])
            cache[x["modelo"], x["condicion"], x["consulta_id"]] = x
    lock = threading.Lock()
    tareas = [(m, c, r) for m in args.modelos for c in CONDICIONES for r in preg.itertuples()
              if (m, c, r.id) not in cache]
    print(f"En caché: {len(cache)} · por pedir: {len(tareas)}")

    def una(m, c, r):
        consulta = formatear_consulta(r.enunciado, r.alternativas if isinstance(r.alternativas, dict) else None)
        out = bot.responder(consulta, MODELOS[m], con_rag=(c == "con_rag"))
        x = dict(modelo=m, condicion=c, consulta_id=r.id, **out)
        with lock:
            with open(cache_ruta, "a", encoding="utf-8") as f:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
            cache[m, c, r.id] = x
        return x

    with ThreadPoolExecutor(max_workers=args.hilos) as ex:
        futuros = [ex.submit(una, *t) for t in tareas]
        for i, f in enumerate(as_completed(futuros), 1):
            f.result()
            if i % 20 == 0 or i == len(futuros):
                print(f"  {i}/{len(futuros)}")

    # ---- calificación por consulta
    filas = []
    for (m, c, qid), x in cache.items():
        if qid not in set(preg.id) or m not in args.modelos:
            continue
        r = preg.set_index("id").loc[qid]
        d = x["respuesta"]; abst = d["decision"] == "abstener"
        resp = None if r.respondible is None or pd.isna(r.respondible) else bool(r.respondible)
        f = dict(consulta_id=qid, modelo=m, condicion=c, subtema=r.subtema, componente=r.componente, respondible=resp,
                 decision=d["decision"], alternativa=d["alternativa"], formato_ok=x["formato_ok"],
                 tokens_entrada=x["tokens_entrada"], tokens_salida=x["tokens_salida"], latencia_ms=x["latencia_ms"],
                 costo_usd=x["costo_usd"], truncada=x.get("fin") == "length")
        if resp is not None:
            f["correcta"] = int(bool(resp) and not abst and d["alternativa"] == r.clave) if resp else np.nan
            f["abstencion_indebida"] = int(abst) if resp else np.nan
            f["abstencion_correcta"] = int(abst) if not resp else np.nan
        if c == "con_rag":
            f["fuentes_validas"] = int(set(d["fuentes"]) <= set(x["contexto_final"]))
            f["cita_fuentes"] = int(len(d["fuentes"]) > 0)
            if resp:
                f["recall5"] = recall_at(x["contexto_final"], set(r.unidades_relevantes), 5)
        filas.append(f)
    pc = pd.DataFrame(filas).sort_values(["modelo", "condicion", "consulta_id"]).reset_index(drop=True)

    # ---- registros públicos (uno por modelo × condición), con el esquema de evaluation/log_schema.json
    for (m, c), g in pc.groupby(["modelo", "condicion"]):
        conf = dict(experimento="chatbot-llama", etapa=etapa, modelo=MODELOS[m], condicion=c,
                    plantilla=f"tutor_{args.plantilla}" + ("" if c == "con_rag" else "_sin_rag"), temperatura=0.0, max_tokens=MAX_TOKENS,
                    buscador=dict(bm25=BM25_CFG, denso=DENSO_CFG, alpha=ALPHA, expansion_umbral_jaccard=UMBRAL,
                                  expansion_preguntas=len(usar)) if c == "con_rag" else None,
                    k_contexto=K_CONTEXTO, corpus="v5.1", semilla=SEMILLA, bateria_fuente=fuente, modo=modo)
        texto = yaml.safe_dump(conf, allow_unicode=True, sort_keys=False)
        h = hashlib.sha256(texto.encode()).hexdigest()[:12]; run_id = f"cl-{m}-{c}-{h}"
        carpeta = RUNS / run_id; carpeta.mkdir(parents=True, exist_ok=True)
        (carpeta / "config.yaml").write_text(texto, encoding="utf-8")
        with open(carpeta / "log.jsonl", "w", encoding="utf-8") as log:
            for qid in g.consulta_id:
                x = cache[m, c, qid]; ok = publicable.get(qid, False)
                log.write(json.dumps(dict(
                    run_id=run_id, config_hash=h, commit=commit, fecha=fecha, consulta_id=qid,
                    consulta_texto=preg.set_index("id").loc[qid, "enunciado"] if ok else None,
                    topk=[dict(chunk_id=i, score=round(s, 4), rango=k) for k, (i, s) in enumerate(x["topk"], 1)],
                    contexto_final=x["contexto_final"], prompt_final_hash=x["prompt_hash"],
                    respuesta_json=x["respuesta"] if ok else dict(decision=x["respuesta"]["decision"],
                                                                  alternativa=x["respuesta"]["alternativa"],
                                                                  fuentes=x["respuesta"]["fuentes"], texto="(no publicable)"),
                    decision_final=x["respuesta"]["decision"], tokens_entrada=x["tokens_entrada"],
                    tokens_salida=x["tokens_salida"], latencia_ms=x["latencia_ms"], costo_usd=round(x["costo_usd"], 8),
                    modelo_id_devuelto=x["modelo_id_devuelto"], proveedor=x.get("proveedor")), ensure_ascii=False) + "\n")

    if etapa == "docente":
        hoja_ciega(pc, cache, preg, PRIV / "hoja_revision_docente.csv", PRIV / "clave_revision_docente.csv", todas=True)
        print(f"Listo. Hoja de revisión del cuestionario del docente en {PRIV}")
        return
    pc.to_csv(R / f"por_consulta_{clave_etapa}.csv", index=False)
    if etapa == "piloto":
        resumen_piloto(pc); return

    # ---- tabla principal por modelo × condición
    T = []
    for (m, c), g in pc.groupby(["modelo", "condicion"]):
        gr, gn = g[g.respondible == True], g[g.respondible == False]  # noqa: E712
        lo, hi = ic_bootstrap(gr.correcta)
        T.append(dict(modelo=m, condicion=c, n=len(g), exactitud=gr.correcta.mean(), ic95=f"[{lo:.3f}; {hi:.3f}]",
                      exactitud_teoria=gr[gr.componente == "teoria"].correcta.mean(),
                      exactitud_practica=gr[gr.componente == "practica"].correcta.mean(),
                      abstencion_indebida=gr.abstencion_indebida.mean(), abstencion_correcta=gn.abstencion_correcta.mean(),
                      formato_ok=g.formato_ok.mean(), fuentes_validas=g.get("fuentes_validas", pd.Series(dtype=float)).mean(),
                      tokens_entrada=g.tokens_entrada.mean(), tokens_salida=g.tokens_salida.mean(),
                      latencia_p50_ms=g.latencia_ms.median(), latencia_p95_ms=g.latencia_ms.quantile(0.95),
                      costo_por_consulta_usd=g.costo_usd.mean(), costo_total_usd=g.costo_usd.sum(),
                      costo_por_1000_consultas_usd=g.costo_usd.mean() * 1000))
    tabla = pd.DataFrame(T); tabla.round(6).to_csv(R / "tabla_principal.csv", index=False)

    # ---- comparaciones pareadas (sobre las mismas preguntas respondibles)
    resp_ids = sorted(pc[pc.respondible == True].consulta_id.unique())  # noqa: E712
    acc = {(m, c): pc[(pc.modelo == m) & (pc.condicion == c)].set_index("consulta_id").correcta.reindex(resp_ids).to_numpy()
           for m in args.modelos for c in CONDICIONES}
    pares = [((m, "sin_rag"), (m, "con_rag"), f"{m}: con RAG − sin RAG") for m in args.modelos]
    if len(args.modelos) == 2:
        pares += [(("llama-8b", c), ("llama-70b", c), f"{c}: 70B − 8B") for c in CONDICIONES]
    C = []
    for a, b, nombre in pares:
        d = diferencia_pareada(acc[a], acc[b]); mc = mcnemar_exacto(acc[b], acc[a])
        C.append(dict(comparacion=nombre, exactitud_a=np.nanmean(acc[a]), exactitud_b=np.nanmean(acc[b]),
                      diferencia=d["diferencia"], ic95=f"[{d['ic95'][0]:+.3f}; {d['ic95'][1]:+.3f}]", p_bootstrap=d["p_bootstrap"],
                      solo_b_acierta=mc["solo_a"], solo_a_acierta=mc["solo_b"], p_mcnemar=mc["p_mcnemar"]))
    comp = pd.DataFrame(C); comp.round(4).to_csv(R / "comparaciones.csv", index=False)

    # ---- con RAG: exactitud según si el buscador trajo la ficha relevante
    g = pc[(pc.condicion == "con_rag") & (pc.respondible == True)]  # noqa: E712
    seg = g.assign(recupero=np.where(g.recall5 > 0, "recuperó ficha relevante", "no recuperó")).groupby(
        ["modelo", "recupero"]).agg(n=("correcta", "size"), exactitud=("correcta", "mean")).reset_index()
    seg.round(4).to_csv(R / "exactitud_segun_recuperacion.csv", index=False)

    hoja_ciega(pc, cache, preg, PRIV / "hoja_revision_ciega.csv", PRIV / "clave_revision.csv", todas=False)
    json.dump(dict(fecha=fecha, commit=commit, plantilla=args.plantilla, bateria=fuente, modo=modo, etapa=etapa, modelos={m: MODELOS[m] for m in args.modelos},
                   n_preguntas=len(preg), n_respondibles=len(resp_ids), expansion_preguntas=len(usar),
                   expansion_ids=[r.id for r in usar], jaccard_max_expansion=round(max(jmax[r.id] for r in usar), 3),
                   costo_total_usd=round(float(pc.costo_usd.sum()), 4), evaluacion_final_usada=False),
              open(R / "resumen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    pd.set_option("display.width", 200)
    print(tabla[["modelo", "condicion", "exactitud", "ic95", "abstencion_indebida", "abstencion_correcta", "formato_ok",
                 "latencia_p50_ms", "costo_por_1000_consultas_usd"]].round(3).to_string(index=False))
    print(comp.round(3).to_string(index=False))
    print(f"Costo total: US$ {pc.costo_usd.sum():.4f}")


FUENTE_ID = re.compile(r"\s*\[?CIN-[A-Z]+-[A-Z]\d+\]?")
FUENTE_INICIO = re.compile(r"\b(?:[Ee]n|[Ss]eg[uú]n|[Dd]e acuerdo con)\s*\[?CIN-[A-Z]+-[A-Z]\d+\]?\s*,?\s*(\w)")


def quitar_ids(t: str) -> str:
    """Quita los identificadores de fichas sin dejar frases rotas («Según [CIN-…], la…» → «La…»)."""
    t = FUENTE_INICIO.sub(lambda m: m.group(1).upper(), t)
    return re.sub(r"\s+([,.;:?])", r"\1", FUENTE_ID.sub("", t)).strip()
MENCIONA_FUENTE = re.compile(r"CIN-[A-Z]+-[A-Z]\d+|contexto proporcionado|seg[uú]n el contexto|en el contexto \[|"
                             r"informaci[oó]n proporcionada|material proporcionado|la ficha", re.I)


def hoja_ciega(pc, cache, preg, ruta_hoja, ruta_clave, todas: bool):
    """Hoja para la rúbrica experta: el revisor no sabe si la respuesta es con o sin RAG (orden y etiquetas al azar).

    Solo el modelo principal (70B). Validación: muestra estratificada de N_REVISION preguntas respondibles.
    El revisor evalúa lo que vería el estudiante (mensaje_estudiante); se quitan los identificadores de fichas
    ([CIN-…]) para no delatar la condición. Las respuestas que aun así mencionan el material («según el
    contexto…») quedan marcadas en la clave (menciona_fuente) para un análisis de sensibilidad sin ellas.
    """
    m = "llama-70b" if "llama-70b" in set(pc.modelo) else pc.modelo.iloc[0]
    ids = sorted(pc[pc.modelo == m].consulta_id.unique())
    if not todas:
        sub = preg[preg.id.isin(ids) & (preg.respondible == True)]  # noqa: E712
        ids = sorted(sub.groupby("subtema", group_keys=False).apply(
            lambda g: g.sample(max(1, round(N_REVISION * len(g) / len(sub))), random_state=SEMILLA)).id)[:N_REVISION]
    rng = np.random.default_rng(SEMILLA); H, K = [], []
    P = preg.set_index("id")
    for qid in ids:
        orden = list(CONDICIONES); rng.shuffle(orden)
        for etiqueta, c in zip("AB", orden):
            if (m, c, qid) not in cache:
                continue
            d = cache[m, c, qid]["respuesta"]
            alt = P.loc[qid, "alternativas"]
            msj = d["mensaje_estudiante"]
            H.append(dict(item=f"{qid}-{etiqueta}", consulta=formatear_consulta(P.loc[qid, "enunciado"], alt if isinstance(alt, dict) else None),
                          clave=P.loc[qid, "clave"], mensaje_estudiante=quitar_ids(msj),
                          correcta_0_1="", afirmaciones_totales="", afirmaciones_no_sustentadas="", calidad_socratica_1_5="",
                          observaciones=""))
            K.append(dict(item=f"{qid}-{etiqueta}", condicion=c, modelo=m, menciona_fuente=bool(MENCIONA_FUENTE.search(msj))))
    pd.DataFrame(H).to_csv(ruta_hoja, index=False, encoding="utf-8-sig")
    pd.DataFrame(K).to_csv(ruta_clave, index=False)


def resumen_piloto(pc):
    print(pc.groupby(["modelo", "condicion"]).agg(n=("consulta_id", "size"), exactitud=("correcta", "mean"),
                                                  formato_ok=("formato_ok", "mean"), truncadas=("truncada", "sum"),
                                                  tokens_entrada=("tokens_entrada", "mean"), tokens_salida=("tokens_salida", "mean"),
                                                  latencia_ms=("latencia_ms", "median"), costo_usd=("costo_usd", "sum")).round(4).to_string())
    print("Exactitud por componente:")
    print(pc.pivot_table(index=["modelo", "condicion"], columns="componente", values="correcta", aggfunc="mean").round(3).to_string())
    print(f"Costo estimado de la corrida principal (80 preguntas): US$ "
          f"{pc.groupby(['modelo', 'condicion']).costo_usd.mean().sum() * 80:.3f}")


if __name__ == "__main__":
    main()
