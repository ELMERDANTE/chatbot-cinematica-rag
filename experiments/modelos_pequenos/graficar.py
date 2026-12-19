"""Gráficos del sprint «modelos pequeños y dosis de contexto».

Uso: python experiments/modelos_pequenos/graficar.py [--simulado]
  → resultados/<plantilla>/exactitud_vs_fichas.png, teoria_practica_vs_fichas.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "src"))
from eda_utils import SERIE, estilo  # noqa: E402

PLANTILLA = sys.argv[sys.argv.index("--plantilla") + 1] if "--plantilla" in sys.argv else "v0.4"
R = Path(__file__).resolve().parent / ("resultados_simulado" if "--simulado" in sys.argv else "resultados") / PLANTILLA
NOMBRE = {"llama-8b": "Llama 3.1 8B", "llama-3b": "Llama 3.2 3B", "gemma-12b": "Gemma 3 12B", "gemma-4b": "Gemma 3 4B",
          "qwen-8b": "Qwen3 8B"}
ETQ = {0: "sin RAG", 1: "1", 2: "2", 3: "3", 5: "5"}


def curva(ax, t, col, titulo):
    xs = sorted(t.k.unique())
    pos = {k: i for i, k in enumerate(xs)}
    for i, (m, g) in enumerate(t.groupby("modelo", sort=False)):
        g = g.sort_values("k")
        ax.plot([pos[k] for k in g.k], g[col], marker="o", ms=5, lw=1.8, color=SERIE[i % len(SERIE)], label=NOMBRE.get(m, m))
    ax.set_xticks(range(len(xs))); ax.set_xticklabels([ETQ.get(k, str(k)) for k in xs])
    ax.axvspan(-0.4, 0.4, color="#eeeeee", zorder=0)
    ax.set_xlabel("Fichas entregadas al modelo (k)"); ax.set_ylim(0, 1); ax.set_title(titulo, pad=8)


def main():
    estilo()
    t = pd.read_csv(R / "tabla_configuraciones_desarrollo.csv")
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    curva(ax, t, "exactitud", "Exactitud según el número de fichas (desarrollo, 180 preguntas)")
    ax.set_ylabel("Exactitud"); ax.legend(loc="lower right", fontsize=8.5)
    fig.savefig(R / "exactitud_vs_fichas.png"); plt.close(fig)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    curva(axs[0], t, "exactitud_teoria", "Teoría"); curva(axs[1], t, "exactitud_practica", "Práctica")
    axs[0].set_ylabel("Exactitud"); axs[1].legend(loc="lower right", fontsize=8.5)
    fig.savefig(R / "teoria_practica_vs_fichas.png"); plt.close(fig)
    print("Gráficos en", R)


if __name__ == "__main__":
    main()
