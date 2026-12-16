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
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]  # azul, naranja, aqua, amarillo: orden fijo
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"

TITLES = {
    "bateria": ("Batería de casos fijos: corridas que pasan", "Escena con Claude Sonnet, juez Claude Opus"),
    "gemma": ("Gemma local: respuestas que pasan", "Banco de simulación, 48 respuestas (A1, A2, C1) y 54 (B1, B2)"),
    "recuperacion": ("Agente de escena: turnos que caen en la frase de recuperación", "Gemma local, banco de simulación, una corrida por nivel. Meta: 0"),
    "modelos-a2": ("Nivel A2: modelo local frente a modelo en la nube", "Respuestas que pasan, banco de simulación con juez por respuesta"),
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
    top = 100 if max(max(100 * v[0] / v[1] for v in vals.values()) for vals in series.values()) > 30 else 20
    for i, (label, values) in enumerate(series.items()):
        xs = [j + (i - (n - 1) / 2) * step for j in range(len(levels))]
        pct = [100 * values[l][0] / values[l][1] for l in levels]
        ax.bar(xs, pct, width=width, color=SERIES[i], label=label, zorder=3)
        for x, l, p in zip(xs, levels, pct):
            ax.text(x, p + top * 0.015, f"{values[l][0]}/{values[l][1]}", ha="center", va="bottom", fontsize=8.5, color=TEXT)
    ax.set_xticks(range(len(levels)), levels, fontsize=11, color=TEXT)
    ax.set_xlim(-0.6, len(levels) - 0.4)
    ax.set_ylim(0, top * 1.12)
    ticks = [top * k / 4 for k in range(5)]
    ax.set_yticks(ticks, [f"{t:g} %" for t in ticks], fontsize=9, color=MUTED)
    ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
    ax.tick_params(length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    title, subtitle = TITLES[name]
    fig.text(0.06, 0.95, title, fontsize=13, fontweight="bold", color=TEXT, va="top")
    fig.text(0.06, 0.885, subtitle, fontsize=9.5, color=MUTED, va="top")
    if n > 1:  # una sola serie ya la nombra el título
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.22), ncol=n, frameon=False, fontsize=9.5, labelcolor=TEXT)
    fig.subplots_adjust(top=0.8, bottom=0.17, left=0.08, right=0.97)
    fig.savefig(HERE / f"{name}.png", facecolor="white")
    plt.close(fig)


for chart_name, chart_series in load().items():
    draw(chart_name, chart_series)


# --- Gráficas de valores (segundos, conteos): medidas.csv -------------------

VALUE_TITLES = {
    "latencia": ("IA local: tiempo de la respuesta completa", "Producción, 80 turnos por variante, antes y después de mover el juez del turno. Línea punteada: meta de 4 s", 4.0),
    "nube": ("IA en la nube: el respaldo local recorta los turnos más lentos", "Producción con Gemini, 100 turnos por variante, respuesta completa. Línea punteada: meta de 4 s", 4.0),
    "reintentos": ("Reintentos pedidos por el validador del agente", "Gemma local, banco de simulación, una corrida por nivel (210 turnos en total)", None),
    "llamadas": ("Llamadas al modelo en 210 turnos: 844", "Las canceladas son trabajo secundario que el aprendiz simulado interrumpe al contestar al instante", None),
}


def load_values():
    charts = OrderedDict()
    units = {}
    with open(HERE / "medidas.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            chart = charts.setdefault(row["grafica"], OrderedDict())
            chart.setdefault(row["serie"], OrderedDict())[row["grupo"]] = float(row["valor"])
            units[row["grafica"]] = row["unidad"]
    return charts, units


def fmt(value, unit):
    text = f"{value:.1f}".replace(".", ",") if unit == "s" else f"{value:.0f}"
    return f"{text} s" if unit == "s" else text


def draw_values(name, series, unit):
    groups = list(next(iter(series.values())).keys())
    n = len(series)
    step = 0.84 / n
    width = min(step - 0.05, 0.5)
    fig, ax = plt.subplots(figsize=(8.4, 4.4), dpi=160)
    top = max(max(vals.values()) for vals in series.values())
    for i, (label, values) in enumerate(series.items()):
        xs = [j + (i - (n - 1) / 2) * step for j in range(len(groups))]
        ys = [values[g] for g in groups]
        ax.bar(xs, ys, width=width, color=SERIES[i], label=label, zorder=3)
        for x, y in zip(xs, ys):
            ax.text(x, y + top * 0.015, fmt(y, unit), ha="center", va="bottom", fontsize=9, color=TEXT)
    title, subtitle, target = VALUE_TITLES[name]
    if target is not None:
        ax.axhline(target, color=MUTED, linewidth=1.2, linestyle=(0, (4, 3)), zorder=4)
    ax.set_xticks(range(len(groups)), groups, fontsize=10.5, color=TEXT)
    ax.set_xlim(-0.62, len(groups) - 0.38)
    ax.set_ylim(0, top * 1.14)
    ax.tick_params(length=0)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f} s" if unit == "s" else f"{v:.0f}")
    ax.tick_params(axis="y", labelsize=9, labelcolor=MUTED)
    ax.grid(axis="y", color=GRID, linewidth=0.8, zorder=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    fig.text(0.06, 0.95, title, fontsize=13, fontweight="bold", color=TEXT, va="top")
    fig.text(0.06, 0.885, subtitle, fontsize=9.5, color=MUTED, va="top")
    if n > 1:
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.22), ncol=n, frameon=False, fontsize=9.5, labelcolor=TEXT)
    fig.subplots_adjust(top=0.8, bottom=0.17, left=0.09, right=0.97)
    fig.savefig(HERE / f"{name}.png", facecolor="white")
    plt.close(fig)


value_charts, value_units = load_values()
for chart_name, chart_series in value_charts.items():
    draw_values(chart_name, chart_series, value_units[chart_name])
