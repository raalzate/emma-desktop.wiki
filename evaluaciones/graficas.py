"""Genera las gráficas de la página «Evaluaciones de IA» a partir de datos.csv.

Uso: python3 graficas.py   (requiere matplotlib)
"""
import csv
from collections import OrderedDict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
SERIES = ["#257de0", "#f47230", "#00b894"]  # azul, naranja, aqua: orden fijo
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

TITLES = {
    "bateria": ("Batería de casos fijos: corridas que pasan", "Escena con Claude Sonnet, juez Claude Opus"),
    "gemma": ("Gemma local: respuestas que pasan", "Banco de simulación, 48 respuestas (A1, A2) y 54 (B1, B2)"),
    "registro-402": ("Registro de Gemma local en A1 y A2", "Respuestas que pasan el juez, de 48, según la variante"),
}


def load():
    charts = OrderedDict()
    with open(HERE / "datos.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            chart = charts.setdefault(row["grafica"], OrderedDict())
            chart.setdefault(row["serie"], OrderedDict())[row["nivel"]] = (int(row["pasan"]), int(row["total"]))
    return charts


def draw(name, series):
    levels = list(next(iter(series.values())).keys())
    n = len(series)
    step = 0.84 / n   # el grupo ocupa 0.84; queda aire entre niveles
    width = step - 0.05  # separación fija entre barras vecinas
    fig, ax = plt.subplots(figsize=(8.4, 4.4), dpi=160)
    for i, (label, values) in enumerate(series.items()):
        xs = [j + (i - (n - 1) / 2) * step for j in range(len(levels))]
        pct = [100 * values[l][0] / values[l][1] for l in levels]
        ax.bar(xs, pct, width=width, color=SERIES[i], label=label, zorder=3)
        for x, l, p in zip(xs, levels, pct):
            ax.text(x, p + 1.5, f"{values[l][0]}/{values[l][1]}", ha="center", va="bottom", fontsize=8.5, color=TEXT)
    ax.set_xticks(range(len(levels)), levels, fontsize=11, color=TEXT)
    ax.set_xlim(-0.6, len(levels) - 0.4)
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100], ["0 %", "25 %", "50 %", "75 %", "100 %"], fontsize=9, color=MUTED)
    ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
    ax.tick_params(length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    title, subtitle = TITLES[name]
    fig.text(0.06, 0.95, title, fontsize=13, fontweight="bold", color=TEXT, va="top")
    fig.text(0.06, 0.885, subtitle, fontsize=9.5, color=MUTED, va="top")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.22), ncol=n, frameon=False, fontsize=9.5, labelcolor=TEXT)
    fig.subplots_adjust(top=0.8, bottom=0.17, left=0.08, right=0.97)
    fig.savefig(HERE / f"{name}.png", facecolor="white")
    plt.close(fig)


for chart_name, chart_series in load().items():
    draw(chart_name, chart_series)
