"""Gráficos del sprint «arquitectura de búsqueda».

Uso: python experiments/arquitectura_busqueda/graficar.py
  → resultados/comparacion_validacion.png, recall_vs_k.png, sensibilidad_umbral.png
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
ETIQ = {"bm25_opt": "BM25 optimizado\n(referencia)", "denso": "Denso\n(embeddings spaCy)",
        "hibrido": "Híbrido\nBM25 + denso", "expansion": "BM25 + expansión\nsupervisada"}


def comparacion():
    t = pd.read_csv(RES / "tabla_final.csv")
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    for i, r in enumerate(t.itertuples()):
        lo, hi = map(float, re.findall(r"[-\d.]+", r.ic95_val))
        ax.bar(i, r.recall5_val, color=SERIE[0] if r.candidata == "bm25_opt" else SERIE[i % len(SERIE)], width=0.6)
        ax.errorbar(i, r.recall5_val, yerr=[[r.recall5_val - lo], [hi - r.recall5_val]], color="black", capsize=4, lw=1)
        ax.text(i, hi + 0.02, f"{r.recall5_val:.3f}", ha="center", fontsize=9)
    ax.set_xticks(range(len(t))); ax.set_xticklabels([ETIQ[c] for c in t.candidata], fontsize=9)
    ax.set_ylim(0, 1); ax.set_ylabel("Recall@5 (validación)")
    ax.set_title("Recall@5 en validación por candidata, con IC 95 % bootstrap", pad=10)
    fig.savefig(RES / "comparacion_validacion.png"); plt.close(fig)


def curva():
    c = pd.read_csv(RES / "recall_vs_k.csv")
    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    for i, n in enumerate(["bm25_opt", "denso", "hibrido", "expansion"]):
        ax.plot(c.k, c[n], "--" if n == "bm25_opt" else "-", marker="o", ms=4, color=SERIE[i], lw=2.4 if n == "expansion" else 1.6,
                label=f"{ETIQ[n].replace(chr(10), ' ')} ({c[n].iloc[4]:.2f} en k = 5)")
    ax.axvline(5, color=TINTA_2, ls=":", lw=1); ax.text(5.1, 0.95, "k = 5 (contexto del RAG)", color=TINTA_2, fontsize=8.5)
    ax.set_xticks(range(1, 11)); ax.set_ylim(0, 1); ax.set_xlabel("k (fichas recuperadas)"); ax.set_ylabel("Recall@k")
    ax.set_title("Recall@k vs k en validación", pad=10); ax.legend(loc="lower right", fontsize=8.5)
    fig.savefig(RES / "recall_vs_k.png"); plt.close(fig)


def sensibilidad():
    s = pd.read_csv(RES / "sensibilidad_umbral.csv")
    ref = pd.read_csv(RES / "tabla_final.csv").set_index("candidata").loc["bm25_opt", "recall5_val"]
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    x = range(len(s))
    ax.plot(x, s.recall5, marker="o", color=SERIE[3], lw=2, label="BM25 + expansión supervisada")
    ax.axhline(ref, color=SERIE[0], ls="--", lw=1.5, label=f"BM25 optimizado ({ref:.3f})")
    for i, r in enumerate(s.itertuples()):
        ax.text(i, r.recall5 + 0.015, f"{r.recall5:.3f}\n(p {'< 0,001' if r.p < 0.001 else '= ' + f'{r.p:.3f}'.replace('.', ',')}; n = {r.preguntas_usadas})", ha="center", fontsize=8)
    ax.set_xticks(list(x)); ax.set_xticklabels([str(u) for u in s.umbral_jaccard]); ax.set_ylim(0.4, 0.85)
    ax.set_xlabel("Umbral de Jaccard (más bajo = filtro más estricto)"); ax.set_ylabel("Recall@5 (validación)")
    ax.set_title("Sensibilidad de la expansión al filtro anti-fuga", pad=10); ax.legend(loc="lower left", fontsize=8.5)
    fig.savefig(RES / "sensibilidad_umbral.png"); plt.close(fig)


if __name__ == "__main__":
    estilo(); comparacion(); curva(); sensibilidad(); print("Gráficos en", RES)
