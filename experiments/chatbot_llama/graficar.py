"""Gráficos del sprint «chatbot con Llama».

Uso: python experiments/chatbot_llama/graficar.py [--simulado] [--plantilla v0.3]
  → resultados/exactitud_rag.png, costo_vs_exactitud.png
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "src"))
from eda_utils import SERIE, estilo  # noqa: E402

PLANTILLA = sys.argv[sys.argv.index("--plantilla") + 1] if "--plantilla" in sys.argv else "v0.3"
R = Path(__file__).resolve().parent / ("resultados_simulado" if "--simulado" in sys.argv else "resultados") / PLANTILLA
NOMBRE = {"llama-70b": "Llama 3.3 70B", "llama-8b": "Llama 3.1 8B"}
COND = {"sin_rag": "Sin RAG", "con_rag": "Con RAG"}


def exactitud():
    t = pd.read_csv(R / "tabla_principal.csv")
    modelos = [m for m in NOMBRE if m in set(t.modelo)]
    fig, ax = plt.subplots(figsize=(7.6, 4.4)); ancho = 0.36
    for j, c in enumerate(COND):
        for i, m in enumerate(modelos):
            r = t[(t.modelo == m) & (t.condicion == c)].iloc[0]
            lo, hi = map(float, re.findall(r"[-\d.]+", r.ic95)); x = i + (j - 0.5) * ancho
            ax.bar(x, r.exactitud, ancho, color=SERIE[j], label=COND[c] if i == 0 else None)
            ax.errorbar(x, r.exactitud, yerr=[[r.exactitud - lo], [hi - r.exactitud]], color="black", capsize=4, lw=1)
            ax.text(x, hi + 0.02, f"{r.exactitud:.2f}", ha="center", fontsize=9)
    ax.set_xticks(range(len(modelos))); ax.set_xticklabels([NOMBRE[m] for m in modelos])
    ax.set_ylim(0, 1.05); ax.set_ylabel("Exactitud (preguntas respondibles)")
    ax.set_title("Exactitud con y sin RAG en validación, con IC 95 % bootstrap", pad=10); ax.legend(loc="upper right")
    fig.savefig(R / "exactitud_rag.png"); plt.close(fig)


def costo():
    t = pd.read_csv(R / "tabla_principal.csv")
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    for j, c in enumerate(COND):
        s = t[t.condicion == c]
        ax.scatter(s.costo_por_1000_consultas_usd, s.exactitud, s=70, color=SERIE[j], label=COND[c], zorder=3)
        for r in s.itertuples():
            ax.annotate(NOMBRE.get(r.modelo, r.modelo), (r.costo_por_1000_consultas_usd, r.exactitud),
                        xytext=(6, 4), textcoords="offset points", fontsize=8.5)
    ax.set_xscale("log"); ax.set_ylim(0, 1); ax.set_xlabel("Costo por 1000 consultas (US$, escala log)")
    ax.set_ylabel("Exactitud"); ax.set_title("Costo frente a exactitud", pad=10); ax.legend(loc="lower right")
    fig.savefig(R / "costo_vs_exactitud.png"); plt.close(fig)


if __name__ == "__main__":
    estilo(); exactitud(); costo(); print("Gráficos en", R)
