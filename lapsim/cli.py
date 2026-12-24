"""Linha de comando: simula uma volta, mostra o resumo e gera os gráficos.

    python -m lapsim.cli tracks/circuito_exemplo.json
    python -m lapsim.cli tracks/circuito_exemplo.json --set cl_a=3.8 --set cd_a=0.95   # estudo de acerto
    python -m lapsim.cli tracks/circuito_exemplo.json --sweep cl_a 3.0 5.5 6           # varredura de parâmetro
"""
from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from .solver import format_time, simulate
from .track import Track
from .vehicle import Vehicle


def plot(result, out: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    tr = result.track
    fig = plt.figure(figsize=(12, 7), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, width_ratios=[1, 1.6])

    ax_map = fig.add_subplot(gs[:, 0])
    sc = ax_map.scatter(tr.x, tr.y, c=result.speed_kmh, cmap="turbo", s=6)
    ax_map.set_aspect("equal")
    ax_map.set_title(f"{tr.name}: velocidade no traçado")
    ax_map.axis("off")
    fig.colorbar(sc, ax=ax_map, label="km/h", shrink=0.7)

    ax_v = fig.add_subplot(gs[0, 1])
    ax_v.plot(tr.s, result.speed_kmh, lw=1.4, label="velocidade")
    ax_v.plot(tr.s, np.minimum(result.v_corner * 3.6, 400), lw=0.8, ls="--", alpha=0.6, label="limite de curva")
    ax_v.set_ylabel("km/h")
    ax_v.set_ylim(0, 380)
    ax_v.set_title(f"Volta simulada: {format_time(result.lap_time)}")
    ax_v.legend(loc="lower right")
    ax_v.grid(alpha=0.3)

    ax_a = fig.add_subplot(gs[1, 1], sharex=ax_v)
    ax_a.plot(tr.s, result.ax / 9.81, lw=1.0, color="tab:red")
    ax_a.axhline(0, color="k", lw=0.5)
    ax_a.set_ylabel("aceleração longitudinal (g)")
    ax_a.set_xlabel("distância (m)")
    ax_a.grid(alpha=0.3)

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=130)
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Simulador de tempo de volta (QSS)")
    ap.add_argument("track")
    ap.add_argument("--car", help="JSON com parâmetros do carro")
    ap.add_argument("--set", action="append", default=[], metavar="PARAM=VALOR")
    ap.add_argument("--sweep", nargs=4, metavar=("PARAM", "INICIO", "FIM", "PASSOS"))
    ap.add_argument("--plot", default="docs/volta.png")
    args = ap.parse_args(argv)

    car = Vehicle.load(args.car) if args.car else Vehicle()
    for item in args.set:
        key, val = item.split("=", 1)
        car = replace(car, **{key: float(val)})
    track = Track.load(args.track)

    if args.sweep:
        name, a, b, n = args.sweep[0], float(args.sweep[1]), float(args.sweep[2]), int(args.sweep[3])
        print(f"{name:>10} | tempo")
        for val in np.linspace(a, b, n):
            r = simulate(track, replace(car, **{name: float(val)}))
            print(f"{val:10.3f} | {format_time(r.lap_time)}")
        return

    result = simulate(track, car)
    print(json.dumps(result.summary(), ensure_ascii=False, indent=2))
    if args.plot:
        plot(result, Path(args.plot))
        print(f"gráfico salvo em {args.plot}")


if __name__ == "__main__":
    main()
