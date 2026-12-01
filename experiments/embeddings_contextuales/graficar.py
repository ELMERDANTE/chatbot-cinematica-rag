"""Gráficos y tabla en Markdown del experimento «embeddings contextuales».

Uso: python experiments/embeddings_contextuales/graficar.py
  → resultados/comparacion_validacion.png, recall_vs_k.png y tabla_final.md
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "src"))
from eda_utils import SERIE, TINTA_2, estilo  # noqa: E402

RES = Path(__file__).resolve().parent / "resultados"
ETIQ = {"bm25_opt": "BM25 optimizado", "expansion": "BM25 + expansión", "denso_ctx": "Embeddings\ncontextuales",
        "hibrido_ctx": "Híbrido\nBM25 + embeddings", "expansion_ctx": "Expansión\n+ embeddings"}


def num(x, d=3):
    return "—" if pd.isna(x) else f"{x:.{d}f}".replace(".", ",")


def p_txt(p):
    return "—" if pd.isna(p) else ("< 0,001" if p < 0.001 else "= " + num(p))


def tabla_md(t):
    lin = ["| Candidata | Configuración | Recall@5 (IC 95 %) | Δ vs BM25 opt. (IC 95 %; p) | Δ vs expansión (IC 95 %; p) | Recall@1 | MRR@10 | Fallo@5 | Práctica | Teoría |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in t.itertuples():
        ic = r.ic95_val.strip("[]").replace(".", ",").replace(";", " –")
        d1 = "—" if pd.isna(getattr(r, "delta_vs_bm25_opt", float("nan"))) else \
            f"{r.delta_vs_bm25_opt:+.3f} ({r.ic95_vs_bm25_opt.strip('[]')}; p {p_txt(r.p_vs_bm25_opt)})".replace(".", ",")
        d2 = "—" if "delta_vs_expansion" not in t.columns or pd.isna(r.delta_vs_expansion) else \
            f"{r.delta_vs_expansion:+.3f} ({r.ic95_vs_expansion.strip('[]')}; p {p_txt(r.p_vs_expansion)})".replace(".", ",")
        lin.append(f"| {ETIQ[r.candidata].replace(chr(10), ' ')} | `{r.configuracion}` | {num(r.recall5_val)} ({ic}) | {d1} | {d2} | "
                   f"{num(r.recall1)} | {num(r.mrr10)} | {num(r.fallo5)} | {num(r.practica, 2)} | {num(r.teoria, 2)} |")
    (RES / "tabla_final.md").write_text("\n".join(lin) + "\n", encoding="utf-8")


def comparacion(t):
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    for i, r in enumerate(t.itertuples()):
        lo, hi = map(float, re.findall(r"[-\d.]+", r.ic95_val))
        ax.bar(i, r.recall5_val, color=SERIE[i % len(SERIE)], width=0.6)
        ax.errorbar(i, r.recall5_val, yerr=[[r.recall5_val - lo], [hi - r.recall5_val]], color="black", capsize=4, lw=1)
        ax.text(i, hi + 0.02, f"{r.recall5_val:.3f}", ha="center", fontsize=9)
    ax.set_xticks(range(len(t))); ax.set_xticklabels([ETIQ[c] for c in t.candidata], fontsize=9)
    ax.set_ylim(0, 1); ax.set_ylabel("Recall@5 (validación)")
    ax.set_title("Recall@5 en validación, con IC 95 % bootstrap", pad=10)
    fig.savefig(RES / "comparacion_validacion.png"); plt.close(fig)


def curva():
    c = pd.read_csv(RES / "recall_vs_k.csv")
    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    for i, n in enumerate([x for x in c.columns if x != "k"]):
        ax.plot(c.k, c[n], "--" if n == "bm25_opt" else "-", marker="o", ms=4, color=SERIE[i % len(SERIE)], lw=1.8,
                label=f"{ETIQ[n].replace(chr(10), ' ')} ({c[n].iloc[4]:.2f} en k = 5)")
    ax.axvline(5, color=TINTA_2, ls=":", lw=1); ax.text(5.1, 0.95, "k = 5 (contexto del RAG)", color=TINTA_2, fontsize=8.5)
    ax.set_xticks(range(1, 11)); ax.set_ylim(0, 1); ax.set_xlabel("k (fichas recuperadas)"); ax.set_ylabel("Recall@k")
    ax.set_title("Recall@k vs k en validación", pad=10); ax.legend(loc="lower right", fontsize=8.5)
    fig.savefig(RES / "recall_vs_k.png"); plt.close(fig)


if __name__ == "__main__":
    estilo()
    t = pd.read_csv(RES / "tabla_final.csv")
    tabla_md(t); comparacion(t); curva()
    print("Gráficos y tabla_final.md en experiments/embeddings_contextuales/resultados")
