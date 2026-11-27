"""Otros algoritmos y arquitecturas para el buscador (sprint «arquitectura de búsqueda»).

Punto de partida: BM25 optimizado (sprint anterior): raíces · k1 = 4,0 · b = 0,1 · título ×2 · ejemplos sin
enunciado. Diagnóstico previo: el buscador falla cuando la pregunta no comparte palabras con la ficha.

Candidatas:
  - bm25_opt  : referencia.
  - denso     : otro algoritmo. Embeddings de palabras en español (spaCy es_core_news_lg) y similitud
                coseno. Se eligen por CV la ponderación (media | idf) y el tratamiento de los ejemplos.
  - hibrido   : otra arquitectura. α·BM25 + (1 − α)·denso, con las puntuaciones normalizadas por consulta.
                Se eligen por CV la configuración densa y α.
  - expansion : otra arquitectura. BM25 sobre la ficha + las preguntas de ENTRENAMIENTO que la tienen como
                respuesta (src/rag/expansion.py), con el filtro anti-fuga de Jaccard ≤ 0,45. Se elige por CV
                el modo: concatenar el texto o fusionar dos índices con peso λ.

Protocolo (sin fuga, igual que los sprints anteriores):
  1. Selección con CV de 5 particiones en DESARROLLO (StratifiedGroupKFold por subtema y familia, semilla
     20261015). En la expansión, el índice de cada partición se construye SOLO con las preguntas de las
     otras 4 particiones.
  2. Estimación honesta con CV ANIDADA.
  3. Comparación final, una sola vez, en el holdout de VALIDACIÓN, con bootstrap pareado.
  4. Sensibilidad del umbral anti-fuga de la expansión (sin filtro, 0,45, 0,40, 0,35).
  La evaluación final no se usa (su texto solo sirve para EXCLUIR preguntas de entrenamiento parecidas).

Uso: python experiments/arquitectura_busqueda/ejecutar.py
"""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from rank_bm25 import BM25Okapi
from sklearn.model_selection import StratifiedGroupKFold

RAIZ = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(RAIZ / "src"), str(RAIZ / "experiments/feature_engineering")]
_sp = importlib.util.spec_from_file_location("opt", RAIZ / "experiments/optimizacion_hiperparametros/ejecutar.py")
opt = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(opt)
fe = opt.fe
from rag.denso import BuscadorDenso, codificador  # noqa: E402
from rag.expansion import filtrar, minmax, textos_expansion  # noqa: E402
from rag.metricas import diferencia_pareada, ic_bootstrap, por_consulta  # noqa: E402
from rag.preprocesamiento import tokens_raices  # noqa: E402

SEMILLA, PRINCIPAL, K_MAX, UMBRAL = 20261015, "recall@5", 10, 0.45
DIR = Path(__file__).resolve().parent
R = DIR / "resultados"
BM25_OPT = dict(preprocesamiento="raices", k1=4.0, b=0.1, peso_titulo=2, ejemplos="sin_enunciado")
DENSO = [dict(ponderacion=p, ejemplos=e) for p in ("media", "idf") for e in ("completos", "sin_enunciado")]
ALPHAS = [0.5, 0.6, 0.7, 0.8, 0.9]
EXPANSION = [dict(modo="concatenar", lam=None)] + [dict(modo="fusion", lam=l) for l in (0.2, 0.35, 0.5)]


# ---------------------------------------------------------------- buscadores (puntuaciones por ficha)
class Sistema:
    """Devuelve, para una consulta, una puntuación por ficha en el orden del corpus."""

    def __init__(self, ids, puntuar):
        self.ids, self.puntuar = ids, puntuar

    def buscar(self, consulta: str, k: int = K_MAX):
        s = self.puntuar(consulta)
        orden = np.argsort(-s, kind="stable")[:k]
        return [(self.ids[i], float(s[i])) for i in orden]


def textos_bm25(corpus):
    return [c["index_text"] for c in opt.preparar_corpus(corpus, BM25_OPT["peso_titulo"], BM25_OPT["ejemplos"])]


def bm25(textos, k1=BM25_OPT["k1"], b=BM25_OPT["b"]):
    idx = BM25Okapi([tokens_raices(t) or ["_vacio_"] for t in textos], k1=k1, b=b)
    return lambda q: np.asarray(idx.get_scores(tokens_raices(q)), dtype=float)


def sistema_bm25(corpus, ids):
    return Sistema(ids, bm25(textos_bm25(corpus)))


_CACHE_DENSO = {}


def puntuador_denso(corpus, ids, cfg):
    clave = (cfg["ponderacion"], cfg["ejemplos"])
    if clave not in _CACHE_DENSO:
        textos = [c["index_text"] for c in opt.preparar_corpus(corpus, 1, cfg["ejemplos"])]
        _CACHE_DENSO[clave] = BuscadorDenso(codificador("spacy_es_lg", cfg["ponderacion"])).ajustar(ids, textos)
    return _CACHE_DENSO[clave].puntuar


def sistema_denso(corpus, ids, cfg):
    return Sistema(ids, puntuador_denso(corpus, ids, cfg))


def sistema_hibrido(corpus, ids, cfg):
    sb, sd, a = bm25(textos_bm25(corpus)), puntuador_denso(corpus, ids, cfg), cfg["alpha"]
    return Sistema(ids, lambda q: a * minmax(sb(q)) + (1 - a) * minmax(sd(q)))


def sistema_expansion(corpus, ids, cfg, preguntas_entrenamiento):
    base = textos_bm25(corpus)
    exp = textos_expansion(ids, preguntas_entrenamiento)
    if cfg["modo"] == "concatenar":
        return Sistema(ids, bm25([b + "\n" + e for b, e in zip(base, exp)]))
    sb, se, lam = bm25(base), bm25(exp, k1=1.5, b=0.75), cfg["lam"]
    return Sistema(ids, lambda q: (1 - lam) * minmax(sb(q)) + lam * minmax(se(q)))


def evaluar(sis: Sistema, q: pd.DataFrame, registrar=None) -> pd.DataFrame:
    filas = []
    for r in q.itertuples():
        t0 = time.perf_counter(); top = sis.buscar(r.enunciado); lat = (time.perf_counter() - t0) * 1000
        m = por_consulta([d for d, _ in top], set(r.unidades_relevantes))
        m.update(id=r.id, subtema=r.subtema, componente=r.componente, origen=r.origen, latencia_ms=lat)
        filas.append(m)
        if registrar:
            registrar(r, top, m, lat)
    return pd.DataFrame(filas)


def nombre_cfg(familia, cfg):
    return familia + "|" + json.dumps(cfg, sort_keys=True, ensure_ascii=False)


def main():
    corpus, q, fuente = fe.cargar(None)
    ids = [c["id"] for c in corpus]
    privada = RAIZ / "data/bateria/privado/bateria_v4_completa.jsonl"
    ruta = privada if privada.exists() else RAIZ / "data/bateria/bateria_v4_publica.jsonl"
    toda = pd.DataFrame([json.loads(l) for l in open(ruta, encoding="utf-8")])
    toda = toda[toda.enunciado.notna() & (toda.enunciado != "")]
    # Qué textos se pueden publicar: se decide con la batería PÚBLICA (los protegidos van sin enunciado)
    pub = pd.DataFrame([json.loads(l) for l in open(RAIZ / "data/bateria/bateria_v4_publica.jsonl", encoding="utf-8")])
    publicable = dict(zip(pub.id, pub.texto_publicable.astype(bool) & pub.enunciado.fillna("").ne("")))
    dev = q[q.particion == "desarrollo"].reset_index(drop=True)
    val = q[q.particion == "validacion"].reset_index(drop=True)
    R.mkdir(parents=True, exist_ok=True)
    commit = subprocess.run(["git", "-C", str(RAIZ), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    fecha = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).isoformat(timespec="seconds")
    print(f"Batería {fuente}: desarrollo {len(dev)} · validación {len(val)}")

    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=SEMILLA).split(dev, dev.subtema, dev.familia))
    for tr, te in folds:
        assert not set(dev.iloc[tr].familia) & set(dev.iloc[te].familia)
    F = [f"fold{i}" for i in range(1, 6)]

    # 1. CV en desarrollo ------------------------------------------------------------------------
    t0 = time.time()
    candidatos = [("bm25_opt", {})] + [("denso", c) for c in DENSO] + \
                 [("hibrido", {**c, "alpha": a}) for c in DENSO for a in ALPHAS] + [("expansion", c) for c in EXPANSION]
    fijos = {nombre_cfg("bm25_opt", {}): evaluar(sistema_bm25(corpus, ids), dev).set_index("id")}
    for c in DENSO:
        fijos[nombre_cfg("denso", c)] = evaluar(sistema_denso(corpus, ids, c), dev).set_index("id")
    for c in DENSO:
        for a in ALPHAS:
            cc = {**c, "alpha": a}
            fijos[nombre_cfg("hibrido", cc)] = evaluar(sistema_hibrido(corpus, ids, cc), dev).set_index("id")
    filas, uso_exp = [], []
    for fam, cfg in candidatos:
        fila = dict(familia=fam, cfg=json.dumps(cfg, ensure_ascii=False))
        for i, (tr, te) in enumerate(folds, 1):
            prueba = dev.iloc[te]
            if fam == "expansion":
                entren = dev.iloc[tr]
                usar, _ = filtrar(entren, toda[~toda.id.isin(entren.id)], UMBRAL)
                r = evaluar(sistema_expansion(corpus, ids, cfg, usar), prueba).set_index("id")
                if cfg == EXPANSION[0]:
                    uso_exp.append(dict(particion=i, preguntas_entrenamiento=len(entren), usadas_tras_filtro=len(usar)))
                fila[f"fold{i}"] = float(r[PRINCIPAL].mean())
            else:
                fila[f"fold{i}"] = float(fijos[nombre_cfg(fam, cfg)].loc[prueba.id, PRINCIPAL].mean())
        filas.append(fila)
    cv = pd.DataFrame(filas)
    cv["recall5_cv"] = cv[F].mean(axis=1); cv["de_cv"] = cv[F].std(axis=1)
    cv.round(4).to_csv(R / "cv_desarrollo.csv", index=False)
    pd.DataFrame(uso_exp).to_csv(R / "expansion_preguntas_usadas_cv.csv", index=False)
    print(f"CV: {len(cv)} configuraciones en {time.time() - t0:.0f} s")

    def elegir(fam, columnas):
        t = cv[cv.familia == fam].assign(m=cv[columnas].mean(axis=1))
        if fam == "hibrido":  # desempate: más peso a BM25 (lo más simple)
            t = t.assign(a=t.cfg.map(lambda s: -json.loads(s)["alpha"]))
            return json.loads(t.sort_values(["m", "a"], ascending=[False, True]).iloc[0].cfg)
        return json.loads(t.sort_values("m", ascending=False, kind="stable").iloc[0].cfg)

    elegidas = {fam: elegir(fam, F) for fam in ("denso", "hibrido", "expansion")}
    print("Elegidas por CV:", elegidas)

    # 2. CV anidada ----------------------------------------------------------------------------------
    ref = cv[cv.familia == "bm25_opt"].iloc[0]
    anidada = []
    for i, nombre in enumerate(F, 1):
        internas = [f for f in F if f != nombre]
        fila = dict(particion_externa=i, bm25_opt=ref[nombre])
        for fam in ("denso", "hibrido", "expansion"):
            sel = elegir(fam, internas)
            fila[f"{fam}_cfg"] = json.dumps(sel, ensure_ascii=False)
            fila[fam] = cv[(cv.familia == fam) & (cv.cfg == json.dumps(sel, ensure_ascii=False))].iloc[0][nombre]
        anidada.append(fila)
    anidada = pd.DataFrame(anidada); anidada.round(4).to_csv(R / "cv_anidada.csv", index=False)
    print(anidada[["particion_externa", "bm25_opt", "denso", "hibrido", "expansion"]].round(3).to_string(index=False))

    # 3. Holdout de validación (una vez) -----------------------------------------------------------
    usar_val, jmax_val = filtrar(dev, toda[~toda.id.isin(dev.id)], UMBRAL)
    finales = {
        "bm25_opt": (BM25_OPT, lambda: sistema_bm25(corpus, ids)),
        "denso": (elegidas["denso"], lambda: sistema_denso(corpus, ids, elegidas["denso"])),
        "hibrido": (elegidas["hibrido"], lambda: sistema_hibrido(corpus, ids, elegidas["hibrido"])),
        "expansion": ({**elegidas["expansion"], "umbral_jaccard": UMBRAL, "preguntas_entrenamiento_usadas": len(usar_val)},
                      lambda: sistema_expansion(corpus, ids, elegidas["expansion"], usar_val)),
    }
    res = {}
    for nombre, (cfg, crear) in finales.items():
        conf = {"experimento": "arquitectura-busqueda", "candidata": nombre, **cfg, "bm25_base": BM25_OPT,
                "codificador_denso": "spacy es_core_news_lg" if nombre in ("denso", "hibrido") else None,
                "corpus": "v5.1", "k_contexto": 5, "k_max": K_MAX, "semilla": SEMILLA, "bateria": "bateria_v4",
                "bateria_fuente": fuente, "particion_evaluada": "validacion", "seleccion": "CV de 5 particiones en desarrollo"}
        texto = yaml.safe_dump(conf, allow_unicode=True, sort_keys=False)
        chash = hashlib.sha256(texto.encode()).hexdigest()[:12]; run_id = f"ab-{nombre}-{chash}"
        carpeta = DIR / "runs" / run_id; carpeta.mkdir(parents=True, exist_ok=True)
        (carpeta / "config.yaml").write_text(texto, encoding="utf-8")
        log = open(carpeta / "log.jsonl", "w", encoding="utf-8")

        def registrar(r, top, m, lat):
            log.write(json.dumps(dict(run_id=run_id, config_hash=chash, commit=commit, fecha=fecha, consulta_id=r.id,
                                      consulta_texto=r.enunciado if r.texto_publicable else None,
                                      topk=[dict(chunk_id=d, score=round(s, 4), rango=i) for i, (d, s) in enumerate(top, 1)],
                                      relevantes=list(r.unidades_relevantes), recall_5=m["recall@5"], mrr_10=round(m["mrr@10"], 4),
                                      latencia_ms=round(lat, 3)), ensure_ascii=False) + "\n")
        val_full = val.assign(texto_publicable=val.id.map(publicable))
        r = evaluar(crear(), val_full, registrar); log.close(); res[nombre] = r
        resumen = {k: float(r[k].mean()) for k in r.columns if k.startswith(("recall", "mrr", "ndcg", "fallo", "precision"))}
        (carpeta / "metricas.json").write_text(json.dumps(dict(run_id=run_id, n=len(r), **resumen,
                                                               consulta_ms=round(float(r.latencia_ms.mean()), 3)), indent=1), encoding="utf-8")
        print(f"{nombre}: Recall@5 validación = {resumen['recall@5']:.3f} · run {run_id}")

    filas = []
    for nombre, r in res.items():
        lo, hi = ic_bootstrap(r[PRINCIPAL]); cfg = finales[nombre][0]
        fam_cfg = json.dumps(elegidas.get(nombre, {}), ensure_ascii=False)
        fila_cv = cv[(cv.familia == nombre) & (cv.cfg == fam_cfg)].iloc[0]
        f = dict(candidata=nombre, configuracion=json.dumps(cfg, ensure_ascii=False), recall5_cv=fila_cv.recall5_cv, de_cv=fila_cv.de_cv,
                 recall5_val=r[PRINCIPAL].mean(), ic95_val=f"[{lo:.3f}; {hi:.3f}]", recall1=r["recall@1"].mean(),
                 recall10=r["recall@10"].mean(), mrr10=r["mrr@10"].mean(), fallo5=r["fallo@5"].mean(),
                 practica=r.loc[r.componente == "practica", PRINCIPAL].mean(), teoria=r.loc[r.componente == "teoria", PRINCIPAL].mean(),
                 consulta_ms=r.latencia_ms.mean())
        if nombre != "bm25_opt":
            d = diferencia_pareada(res["bm25_opt"][PRINCIPAL], r[PRINCIPAL])
            f.update(delta_vs_bm25_opt=d["diferencia"], ic95_delta=f"[{d['ic95'][0]:+.3f}; {d['ic95'][1]:+.3f}]", p=d["p_bootstrap"],
                     mejora=int((r[PRINCIPAL].values > res["bm25_opt"][PRINCIPAL].values + 1e-9).sum()),
                     empeora=int((r[PRINCIPAL].values < res["bm25_opt"][PRINCIPAL].values - 1e-9).sum()))
        filas.append(f)
    tabla = pd.DataFrame(filas); tabla.round(4).to_csv(R / "tabla_final.csv", index=False)
    curva = pd.DataFrame({n: [r[f"recall@{k}"].mean() for k in range(1, K_MAX + 1)] for n, r in res.items()}, index=range(1, K_MAX + 1))
    curva.index.name = "k"; curva.round(4).to_csv(R / "recall_vs_k.csv")

    # Subgrupos en validación (origen × componente)
    sub = []
    for nombre, r in res.items():
        for (o, c), g in r.groupby(["origen", "componente"]):
            sub.append(dict(candidata=nombre, origen=o, componente=c, n=len(g), recall5=g[PRINCIPAL].mean()))
    pd.DataFrame(sub).round(4).to_csv(R / "subgrupos_validacion.csv", index=False)

    # 4. Sensibilidad del umbral anti-fuga de la expansión (validación) ------------------------------
    sens = []
    for u in (None, 0.45, 0.40, 0.35):
        usar_u, _ = filtrar(dev, toda[~toda.id.isin(dev.id)], u)
        r = evaluar(sistema_expansion(corpus, ids, elegidas["expansion"], usar_u), val)
        d = diferencia_pareada(res["bm25_opt"][PRINCIPAL], r[PRINCIPAL])
        sens.append(dict(umbral_jaccard="sin filtro" if u is None else u, preguntas_usadas=len(usar_u), recall5=r[PRINCIPAL].mean(),
                         delta_vs_bm25_opt=d["diferencia"], ic95=f"[{d['ic95'][0]:+.3f}; {d['ic95'][1]:+.3f}]", p=d["p_bootstrap"],
                         practica=r.loc[r.componente == "practica", PRINCIPAL].mean()))
    sens = pd.DataFrame(sens); sens.round(4).to_csv(R / "sensibilidad_umbral.csv", index=False)
    print(sens.round(3).to_string(index=False))

    json.dump(dict(fecha=fecha, commit=commit, bateria=fuente, n_desarrollo=len(dev), n_validacion=len(val),
                   bm25_opt=BM25_OPT, elegidas=elegidas, umbral_jaccard=UMBRAL,
                   expansion_validacion=dict(preguntas_entrenamiento=len(dev), usadas=len(usar_val),
                                             jaccard_max_usadas=round(max(jmax_val[r.id] for r in usar_val), 3),
                                             ids_usados=[r.id for r in usar_val]),
                   cv_anidada={c: round(float(anidada[c].mean()), 4) for c in ("bm25_opt", "denso", "hibrido", "expansion")},
                   cv_anidada_particiones_que_mejora={c: int((anidada[c] > anidada.bm25_opt + 1e-9).sum()) for c in ("denso", "hibrido", "expansion")},
                   evaluacion_final_usada=False),
              open(R / "resumen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(tabla.drop(columns=["configuracion"]).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
