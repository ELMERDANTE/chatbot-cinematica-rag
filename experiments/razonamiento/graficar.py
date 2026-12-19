"""Gráficos del sprint «razonamiento».

Uso: python experiments/razonamiento/graficar.py [--simulado]
  → resultados/v0.1/exactitud_por_brazo.png, teoria_practica_por_brazo.png, cobertura_vs_exactitud.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "src"))
from eda_utils import SERIE, TINTA, estilo  # noqa: E402

R = Path(__file__).resolve().parent / ("resultados_simulado" if "--simulado" in sys.argv else "resultados") / "v0.1"
MODELOS = {"gemma-4b": "Gemma 3 4B", "gemma-12b": "Gemma 3 12B", "llama-8b": "Llama 3.1 8B", "llama-70b": "Llama 3.3 70B"}
BRAZOS = {"base": "Base (tutor v0.4)", "resolver": "Resolver aparte", "resolver_py": "Resolver + Python",
          "voto_py": "Voto de 5 (Python)"}


def barras(ax, t, col, titulo, ic=False):
    mods = [m for m in MODELOS if m in set(t.modelo)]
    ancho = 0.8 / len(BRAZOS)
    for j, (b, nombre) in enumerate(BRAZOS.items()):
        g = t[t.brazo == b].set_index("modelo").reindex(mods)
        x = np.arange(len(mods)) + (j - (len(BRAZOS) - 1) / 2) * ancho
        ax.bar(x, g[col], width=ancho - 0.02, color=SERIE[j], label=nombre, zorder=2)
        if ic:
            lim = g.ic95.str.strip("[]").str.split(";", expand=True).astype(float)
            ax.errorbar(x, g[col], yerr=[g[col] - lim[0], lim[1] - g[col]], fmt="none", ecolor="#555555", elinewidth=0.9,
                        capsize=2, zorder=3)
        for xi, v in zip(x, g[col]):   # etiquetas: algunos colores tienen poco contraste con el fondo
            if pd.notna(v):
                ax.text(xi, 0.015, f"{v:.2f}", ha="center", va="bottom", fontsize=7, color="white", rotation=90, zorder=4)
    ax.set_xticks(range(len(mods))); ax.set_xticklabels([MODELOS[m] for m in mods])
    ax.set_ylim(0, 1); ax.set_title(titulo, pad=8); ax.grid(axis="x", visible=False)


def main():
    estilo()
    t = pd.read_csv(R / "tabla_brazos_desarrollo.csv")
    fig, ax = plt.subplots(figsize=(9, 4.8))
    barras(ax, t, "exactitud", "Exactitud por modelo y forma de resolver (desarrollo, 180 preguntas, k = 3)", ic=True)
    ax.set_ylabel("Exactitud"); ax.legend(loc="upper left", fontsize=8.5, ncol=2)
    fig.savefig(R / "exactitud_por_brazo.png"); plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    barras(axs[0], t, "exactitud_teoria", "Teoría (45 preguntas)")
    barras(axs[1], t, "exactitud_practica", "Práctica (135 preguntas)")
    axs[0].set_ylabel("Exactitud"); axs[1].legend(loc="upper left", fontsize=8.5, ncol=2)
    fig.savefig(R / "teoria_practica_por_brazo.png"); plt.close(fig)

    c = pd.read_csv(R / "cobertura_segun_confianza.csv")
    fig, ax = plt.subplots(figsize=(7.8, 4.8))
    for i, m in enumerate([m for m in MODELOS if m in set(c.modelo)]):
        g = c[c.modelo == m].sort_values("confianza_minima")
        ax.plot(g.cobertura, g.exactitud_respondidas, marker="o", ms=6, lw=2, color=SERIE[i], label=MODELOS[m])
        for u, x, y in zip(g.confianza_minima, g.cobertura, g.exactitud_respondidas):
            if pd.notna(y) and u in (0.6, 1.0):
                ax.annotate("≥3 de 5 votos" if u == 0.6 else "5 de 5", (x, y), textcoords="offset points", xytext=(5, 4),
                            fontsize=7.5, color=TINTA)
    ax.set_xlim(0, 1.02); ax.set_ylim(0, 1.02)
    ax.set_xlabel("Preguntas que el tutor responde (las demás se derivan al docente)")
    ax.set_ylabel("Exactitud en las respondidas")
    ax.set_title("Voto de 5: responder solo con suficiente acuerdo entre soluciones", pad=8)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8.5)
    fig.savefig(R / "cobertura_vs_exactitud.png"); plt.close(fig)
    print("Gráficos en", R)


if __name__ == "__main__":
    main()
