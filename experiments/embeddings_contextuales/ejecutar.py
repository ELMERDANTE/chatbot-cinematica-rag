"""Embeddings CONTEXTUALES para el buscador (continuación del sprint «arquitectura de búsqueda»).

El sprint anterior probó embeddings ESTÁTICOS (vectores de palabras de spaCy) y no funcionaron. Aquí se
prueban modelos de frases multilingües que leen el texto completo (requieren Hugging Face; pensado para
ejecutarse en Google Colab con notebooks/07_embeddings_contextuales.ipynb).

Candidatas:
  - bm25_opt        : referencia (BM25 optimizado).
  - expansion       : referencia del sprint anterior (BM25 + expansión supervisada, concatenar, Jaccard ≤ 0,45).
  - denso_ctx       : solo embeddings contextuales. Se eligen por CV el modelo y el tratamiento de los ejemplos.
  - hibrido_ctx     : α·BM25 optimizado + (1 − α)·denso_ctx. Se eligen por CV modelo, ejemplos y α.
  - expansion_ctx   : α·(BM25 + expansión) + (1 − α)·denso_ctx. Se eligen por CV modelo, ejemplos y α.

Protocolo idéntico a los sprints anteriores: CV de 5 particiones en desarrollo (en la expansión, el índice de
cada partición se arma solo con las otras 4), CV anidada, holdout de validación una sola vez con bootstrap
pareado y verificación de fugas. La evaluación final no se usa.

Uso:
  python experiments/embeddings_contextuales/ejecutar.py            # en Colab (descarga los modelos)
  python experiments/embeddings_contextuales/ejecutar.py --prueba   # prueba local sin Hugging Face (spaCy)
"""
from __future__ import annotations

import argparse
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
from sklearn.model_selection import StratifiedGroupKFold

RAIZ = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(RAIZ / "src"), str(RAIZ / "experiments/feature_engineering")]
_sp = importlib.util.spec_from_file_location("ab", RAIZ / "experiments/arquitectura_busqueda/ejecutar.py")
ab = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ab)
opt, fe = ab.opt, ab.fe
from rag.expansion import filtrar, minmax, textos_expansion  # noqa: E402
from rag.metricas import diferencia_pareada, ic_bootstrap  # noqa: E402

SEMILLA, PRINCIPAL, K_MAX, UMBRAL = 20261015, "recall@5", 10, 0.45
MODELOS = ["intfloat/multilingual-e5-small", "intfloat/multilingual-e5-base",
           "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"]
EJEMPLOS = ["completos", "sin_enunciado"]
ALPHAS = [0.3, 0.5, 0.7, 0.9]
DIR = Path(__file__).resolve().parent


class Codificador:
    """Embeddings de frases normalizados. e5 necesita los prefijos «query: » y «passage: »."""

    def __init__(self, modelo: str, prueba: bool):
        self.modelo, self.prueba = modelo, prueba
        if prueba:
            from rag.denso import CodificadorEstatico
            self.m = CodificadorEstatico("idf")
        else:
            from sentence_transformers import SentenceTransformer
            self.m = SentenceTransformer(modelo)

    def codificar(self, textos, tipo):
        if self.prueba:
            return self.m.ajustar(textos).codificar(textos) if tipo == "passage" else self.m.codificar(textos)
        if "e5" in self.modelo:
            textos = [f"{tipo}: {t}" for t in textos]
        return np.asarray(self.m.encode(list(textos), batch_size=32, normalize_embeddings=True, show_progress_bar=False))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--prueba", action="store_true"); args = ap.parse_args()
    R = DIR / ("resultados_prueba" if args.prueba else "resultados"); R.mkdir(parents=True, exist_ok=True)
    corpus, q, fuente = fe.cargar(None)
    ids = [c["id"] for c in corpus]
    ruta = RAIZ / "data/bateria/bateria_v4_publica.jsonl"
    privada = RAIZ / "data/bateria/privado/bateria_v4_completa.jsonl"
    toda = pd.DataFrame([json.loads(l) for l in open(privada if privada.exists() else ruta, encoding="utf-8")])
    toda = toda[toda.enunciado.notna() & (toda.enunciado != "")]
    pub = pd.DataFrame([json.loads(l) for l in open(ruta, encoding="utf-8")])
    publicable = dict(zip(pub.id, pub.texto_publicable.astype(bool) & pub.enunciado.fillna("").ne("")))
    dev = q[q.particion == "desarrollo"].reset_index(drop=True)
    val = q[q.particion == "validacion"].reset_index(drop=True)
    commit = subprocess.run(["git", "-C", str(RAIZ), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    fecha = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).isoformat(timespec="seconds")
    print(f"Batería {fuente}: desarrollo {len(dev)} · validación {len(val)} · modo {'PRUEBA (spaCy)' if args.prueba else 'Colab'}")

    # Embeddings precalculados: fichas (por modelo y tratamiento de ejemplos) y consultas (por modelo)
    t0 = time.time(); D, Q = {}, {}
    consultas = pd.concat([dev, val])
    modelos = MODELOS[:1] if args.prueba else MODELOS
    for m in modelos:
        cod = Codificador(m, args.prueba)
        for e in EJEMPLOS:
            D[m, e] = cod.codificar([c["index_text"] for c in opt.preparar_corpus(corpus, 1, e)], "passage")
        Q[m] = dict(zip(consultas.id, cod.codificar(list(consultas.enunciado), "query")))
        print(f"  {m}: dimensión {D[m, EJEMPLOS[0]].shape[1]} ({time.time() - t0:.0f} s)")

    def s_denso(m, e):
        return lambda r: D[m, e] @ Q[m][r.id]

    s_bm25 = ab.bm25(ab.textos_bm25(corpus))
    base = ab.textos_bm25(corpus)

    def s_expansion(preguntas):
        f = ab.bm25([b + "\n" + x for b, x in zip(base, textos_expansion(ids, preguntas))])
        return lambda r: f(r.enunciado)

    def evaluar(puntuar, preguntas, registrar=None):
        filas = []
        for r in preguntas.itertuples():
            t = time.perf_counter(); s = puntuar(r); orden = np.argsort(-s, kind="stable")[:K_MAX]
            lat = (time.perf_counter() - t) * 1000
            top = [(ids[i], float(s[i])) for i in orden]
            m = ab.por_consulta([d for d, _ in top], set(r.unidades_relevantes))
            m.update(id=r.id, componente=r.componente, origen=r.origen, latencia_ms=lat); filas.append(m)
            if registrar:
                registrar(r, top, m, lat)
        return pd.DataFrame(filas)

    def combinar(a_fn, b_fn, alpha):
        return lambda r: alpha * minmax(a_fn(r)) + (1 - alpha) * minmax(b_fn(r))

    bm = lambda r: s_bm25(r.enunciado)  # noqa: E731
    configs = [("bm25_opt", {})] + [("denso_ctx", dict(modelo=m, ejemplos=e)) for m in modelos for e in EJEMPLOS]
    configs += [("hibrido_ctx", dict(modelo=m, ejemplos=e, alpha=a)) for m in modelos for e in EJEMPLOS for a in ALPHAS]
    configs += [("expansion", {})] + [("expansion_ctx", dict(modelo=m, ejemplos=e, alpha=a)) for m in modelos for e in EJEMPLOS for a in ALPHAS]

    # 1. CV en desarrollo
    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=SEMILLA).split(dev, dev.subtema, dev.familia))
    F = [f"fold{i}" for i in range(1, 6)]
    exp_fold = []
    for tr, te in folds:
        usar, _ = filtrar(dev.iloc[tr], toda[~toda.id.isin(dev.iloc[tr].id)], UMBRAL)
        exp_fold.append(s_expansion(usar))
    filas = []
    for fam, cfg in configs:
        fila = dict(familia=fam, cfg=json.dumps(cfg, ensure_ascii=False))
        for i, (tr, te) in enumerate(folds):
            p = dev.iloc[te]
            if fam == "bm25_opt": fn = bm
            elif fam == "expansion": fn = exp_fold[i]
            elif fam == "denso_ctx": fn = s_denso(cfg["modelo"], cfg["ejemplos"])
            elif fam == "hibrido_ctx": fn = combinar(bm, s_denso(cfg["modelo"], cfg["ejemplos"]), cfg["alpha"])
            else: fn = combinar(exp_fold[i], s_denso(cfg["modelo"], cfg["ejemplos"]), cfg["alpha"])
            fila[F[i]] = float(evaluar(fn, p)[PRINCIPAL].mean())
        filas.append(fila)
    cv = pd.DataFrame(filas); cv["recall5_cv"] = cv[F].mean(axis=1); cv["de_cv"] = cv[F].std(axis=1)
    cv.round(4).to_csv(R / "cv_desarrollo.csv", index=False)

    def elegir(fam, cols):
        t = cv[cv.familia == fam].assign(m=cv[cols].mean(axis=1))
        return json.loads(t.sort_values("m", ascending=False, kind="stable").iloc[0].cfg)

    FAM = ("denso_ctx", "hibrido_ctx", "expansion_ctx")
    elegidas = {f: elegir(f, F) for f in FAM}
    print("Elegidas por CV:", elegidas)

    # 2. CV anidada
    ref = cv[cv.familia == "bm25_opt"].iloc[0]; expr = cv[cv.familia == "expansion"].iloc[0]; an = []
    for i, n in enumerate(F, 1):
        fila = dict(particion_externa=i, bm25_opt=ref[n], expansion=expr[n])
        for f in FAM:
            sel = elegir(f, [x for x in F if x != n]); fila[f + "_cfg"] = json.dumps(sel, ensure_ascii=False)
            fila[f] = cv[(cv.familia == f) & (cv.cfg == json.dumps(sel, ensure_ascii=False))].iloc[0][n]
        an.append(fila)
    an = pd.DataFrame(an); an.round(4).to_csv(R / "cv_anidada.csv", index=False)
    print(an[["particion_externa", "bm25_opt", "expansion", *FAM]].round(3).to_string(index=False))

    # 3. Holdout de validación (una vez)
    usar_val, jmax = filtrar(dev, toda[~toda.id.isin(dev.id)], UMBRAL)
    exp_val = s_expansion(usar_val)
    finales = {"bm25_opt": ({}, bm), "expansion": ({"umbral_jaccard": UMBRAL}, exp_val)}
    for f in FAM:
        c = elegidas[f]; d = s_denso(c["modelo"], c["ejemplos"])
        finales[f] = (c, d if f == "denso_ctx" else combinar(bm if f == "hibrido_ctx" else exp_val, d, c["alpha"]))
    res = {}
    RUNS = DIR / ("runs_prueba" if args.prueba else "runs")
    for nombre, (cfg, fn) in finales.items():
        conf = {"experimento": "embeddings-contextuales", "candidata": nombre, **cfg, "bm25_base": ab.BM25_OPT,
                "corpus": "v5.1", "k_contexto": 5, "k_max": K_MAX, "semilla": SEMILLA, "bateria_fuente": fuente,
                "particion_evaluada": "validacion", "seleccion": "CV de 5 particiones en desarrollo", "prueba_local": args.prueba}
        texto = yaml.safe_dump(conf, allow_unicode=True, sort_keys=False)
        h = hashlib.sha256(texto.encode()).hexdigest()[:12]; run_id = f"ec-{nombre}-{h}"
        carpeta = RUNS / run_id; carpeta.mkdir(parents=True, exist_ok=True)
        (carpeta / "config.yaml").write_text(texto, encoding="utf-8"); log = open(carpeta / "log.jsonl", "w", encoding="utf-8")

        def registrar(r, top, m, lat):
            log.write(json.dumps(dict(run_id=run_id, config_hash=h, commit=commit, fecha=fecha, consulta_id=r.id,
                                      consulta_texto=r.enunciado if publicable.get(r.id, False) else None,
                                      topk=[dict(chunk_id=d, score=round(s, 4), rango=i) for i, (d, s) in enumerate(top, 1)],
                                      relevantes=list(r.unidades_relevantes), recall_5=m["recall@5"], mrr_10=round(m["mrr@10"], 4),
                                      latencia_ms=round(lat, 3)), ensure_ascii=False) + "\n")
        r = evaluar(fn, val, registrar); log.close(); res[nombre] = r
        met = {k: float(r[k].mean()) for k in r.columns if k.startswith(("recall", "mrr", "ndcg", "fallo", "precision"))}
        (carpeta / "metricas.json").write_text(json.dumps(dict(run_id=run_id, n=len(r), **met), indent=1), encoding="utf-8")
        print(f"{nombre}: Recall@5 validación = {met['recall@5']:.3f}")

    filas = []
    for n, r in res.items():
        lo, hi = ic_bootstrap(r[PRINCIPAL])
        f = dict(candidata=n, configuracion=json.dumps(finales[n][0], ensure_ascii=False), recall5_val=r[PRINCIPAL].mean(),
                 ic95_val=f"[{lo:.3f}; {hi:.3f}]", recall1=r["recall@1"].mean(), recall10=r["recall@10"].mean(),
                 mrr10=r["mrr@10"].mean(), fallo5=r["fallo@5"].mean(),
                 practica=r.loc[r.componente == "practica", PRINCIPAL].mean(), teoria=r.loc[r.componente == "teoria", PRINCIPAL].mean())
        for refn in ("bm25_opt", "expansion"):
            if n != refn and not (refn == "expansion" and n in ("bm25_opt", "denso_ctx", "hibrido_ctx")):
                d = diferencia_pareada(res[refn][PRINCIPAL], r[PRINCIPAL])
                f[f"delta_vs_{refn}"] = d["diferencia"]; f[f"ic95_vs_{refn}"] = f"[{d['ic95'][0]:+.3f}; {d['ic95'][1]:+.3f}]"
                f[f"p_vs_{refn}"] = d["p_bootstrap"]
        filas.append(f)
    tabla = pd.DataFrame(filas); tabla.round(4).to_csv(R / "tabla_final.csv", index=False)
    pd.DataFrame({n: [r[f"recall@{k}"].mean() for k in range(1, K_MAX + 1)] for n, r in res.items()},
                 index=pd.Index(range(1, K_MAX + 1), name="k")).round(4).to_csv(R / "recall_vs_k.csv")
    json.dump(dict(fecha=fecha, commit=commit, bateria=fuente, prueba_local=args.prueba, modelos=modelos, elegidas=elegidas,
                   n_desarrollo=len(dev), n_validacion=len(val),
                   expansion_validacion=dict(usadas=len(usar_val), jaccard_max_usadas=round(max(jmax[r.id] for r in usar_val), 3),
                                             ids_usados=[r.id for r in usar_val]),
                   cv_anidada={c: round(float(an[c].mean()), 4) for c in ("bm25_opt", "expansion", *FAM)},
                   evaluacion_final_usada=False), open(R / "resumen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(tabla.drop(columns=["configuracion"]).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
