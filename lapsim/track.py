"""Pista descrita por segmentos (retas e curvas), discretizada em passos de distância."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass
class Track:
    name: str
    s: np.ndarray            # distância acumulada (m)
    curvature: np.ndarray    # 1/raio (1/m); sinal indica o lado da curva
    x: np.ndarray
    y: np.ndarray

    @property
    def length(self) -> float:
        return float(self.s[-1])

    @classmethod
    def from_segments(cls, name: str, segments: list[dict], step: float = 2.0) -> "Track":
        """Cada segmento: {"type": "straight", "length": m} ou {"type": "corner", "radius": m, "angle": graus, "dir": "L"|"R"}."""
        ks, xs, ys = [], [0.0], [0.0]
        heading = 0.0
        for seg in segments:
            if seg["type"] == "straight":
                length, k = float(seg["length"]), 0.0
            elif seg["type"] == "corner":
                r = float(seg["radius"])
                length = r * math.radians(float(seg["angle"]))
                k = (1.0 if seg.get("dir", "L") == "L" else -1.0) / r
            else:
                raise ValueError(f"segmento desconhecido: {seg}")
            n = max(1, int(round(length / step)))
            ds = length / n
            for _ in range(n):
                ks.append(k)
                heading += k * ds
                xs.append(xs[-1] + ds * math.cos(heading))
                ys.append(ys[-1] + ds * math.sin(heading))
        ds_all = np.hypot(np.diff(xs), np.diff(ys))
        s = np.concatenate([[0.0], np.cumsum(ds_all)])
        curvature = np.array([ks[0]] + ks)
        return cls(name, s, curvature, np.array(xs), np.array(ys))

    @classmethod
    def load(cls, path: str | Path, step: float = 2.0) -> "Track":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_segments(data["name"], data["segments"], step)

    def closure_error(self) -> float:
        """Distância entre o início e o fim do traçado (m). Perto de zero = circuito fechado."""
        return float(math.hypot(self.x[-1] - self.x[0], self.y[-1] - self.y[0]))
