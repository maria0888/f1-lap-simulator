"""Simulação quase estática de tempo de volta (QSS).

Algoritmo clássico usado como primeira aproximação em engenharia de corrida:
1. Limite de curva: em cada ponto, a velocidade máxima que o pneu sustenta naquela curvatura.
2. Passada para a frente: a partir de cada ponto, o carro acelera o máximo possível (motor e aderência).
3. Passada para trás: de trás para a frente, o carro tem de conseguir frear a tempo para cada curva.
4. A velocidade final é o menor dos três limites. O tempo sai de dt = ds / v.

Para uma volta lançada, o processo é repetido emendando o fim da volta no começo até a velocidade convergir.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .track import Track
from .vehicle import Vehicle


@dataclass
class LapResult:
    track: Track
    v: np.ndarray            # velocidade (m/s) em cada ponto
    v_corner: np.ndarray     # limite de curva (m/s)
    lap_time: float          # segundos
    ax: np.ndarray           # aceleração longitudinal (m/s^2)

    @property
    def speed_kmh(self) -> np.ndarray:
        return self.v * 3.6

    def summary(self) -> dict:
        kmh = self.speed_kmh
        return {"pista": self.track.name, "extensao_m": round(self.track.length, 1),
                "tempo_volta_s": round(self.lap_time, 3), "tempo_volta": format_time(self.lap_time),
                "velocidade_max_kmh": round(float(kmh.max()), 1), "velocidade_min_kmh": round(float(kmh.min()), 1),
                "velocidade_media_kmh": round(self.track.length / self.lap_time * 3.6, 1),
                "tempo_em_aceleracao_total_pct": round(float(np.mean(self.ax > 0.5)) * 100, 1)}


def format_time(t: float) -> str:
    m, s = divmod(t, 60)
    return f"{int(m)}:{s:06.3f}"


def simulate(track: Track, car: Vehicle, flying: bool = True, v_start: float = 0.0, max_iter: int = 6) -> LapResult:
    n = len(track.s)
    ds = np.diff(track.s)
    k = track.curvature
    v_corner = np.array([min(car.corner_speed(ki), 400 / 3.6) for ki in k])

    v_entry = v_start
    for _ in range(max_iter if flying else 1):
        # passada para a frente (aceleração)
        fwd = np.empty(n)
        fwd[0] = min(v_entry, v_corner[0]) if flying else v_start
        for i in range(n - 1):
            a = car.max_accel(fwd[i], k[i])
            fwd[i + 1] = min(np.sqrt(max(fwd[i] ** 2 + 2 * a * ds[i], 0.0)), v_corner[i + 1])
        # passada para trás (frenagem)
        bwd = np.empty(n)
        bwd[-1] = fwd[-1]
        for i in range(n - 1, 0, -1):
            d = car.max_decel(bwd[i], k[i])
            bwd[i - 1] = min(np.sqrt(bwd[i] ** 2 + 2 * d * ds[i - 1]), v_corner[i - 1])
        v = np.minimum(fwd, bwd)
        if flying and abs(v[-1] - v_entry) < 0.01:
            break
        v_entry = v[-1]

    v_mid = np.maximum((v[:-1] + v[1:]) / 2, 0.1)
    lap_time = float(np.sum(ds / v_mid))
    ax = np.concatenate([np.diff(v ** 2) / (2 * ds), [0.0]])
    return LapResult(track, v, v_corner, lap_time, ax)
