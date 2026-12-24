"""Modelo do carro (massa pontual com aerodinâmica, motor e pneus).

Valores padrão aproximados de um F1 moderno, para fins de estudo.
"""
from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

G = 9.81
RHO = 1.20          # densidade do ar (kg/m^3)


@dataclass
class Vehicle:
    mass: float = 798.0 + 50.0      # carro mínimo + piloto e combustível médio (kg)
    power: float = 720e3            # potência na roda, já descontadas as perdas (W)
    cl_a: float = 4.6               # coeficiente de sustentação negativa x área frontal (m^2)
    cd_a: float = 1.25              # coeficiente de arrasto x área frontal (m^2)
    mu: float = 1.45                # coeficiente de aderência do pneu
    rolling: float = 0.015          # resistência ao rolamento
    max_brake_g: float = 4.5        # desaceleração máxima de frenagem (g)

    @classmethod
    def load(cls, path: str | Path) -> "Vehicle":
        return cls(**json.loads(Path(path).read_text(encoding="utf-8")))

    def to_dict(self) -> dict:
        return asdict(self)

    # ---------- forças ----------
    def downforce(self, v: float) -> float:
        return 0.5 * RHO * self.cl_a * v * v

    def drag(self, v: float) -> float:
        return 0.5 * RHO * self.cd_a * v * v

    def grip(self, v: float) -> float:
        """Força total que o pneu consegue transmitir (N): peso + downforce, vezes o atrito."""
        return self.mu * (self.mass * G + self.downforce(v))

    # ---------- limites ----------
    def corner_speed(self, curvature: float) -> float:
        """Velocidade máxima numa curva de raio 1/curvatura.

        Equilíbrio: m v^2 k = mu (m g + 0.5 rho ClA v^2)
        => v^2 = mu m g / (m k - mu 0.5 rho ClA)
        Se o denominador for <= 0, a downforce cresce mais rápido que a força centrípeta:
        a curva não limita a velocidade (o limite passa a ser o motor).
        """
        k = abs(curvature)
        if k < 1e-9:
            return math.inf
        denom = self.mass * k - self.mu * 0.5 * RHO * self.cl_a
        if denom <= 0:
            return math.inf
        return math.sqrt(self.mu * self.mass * G / denom)

    def _lateral_used(self, v: float, curvature: float) -> float:
        return self.mass * v * v * abs(curvature)

    def _remaining_grip(self, v: float, curvature: float) -> float:
        """Círculo de aderência: o que sobra para acelerar ou frear depois da curva."""
        total = self.grip(v)
        lat = min(self._lateral_used(v, curvature), total)
        return math.sqrt(max(total * total - lat * lat, 0.0))

    def max_accel(self, v: float, curvature: float) -> float:
        """Aceleração longitudinal máxima (m/s^2), limitada por motor e por aderência."""
        v_eff = max(v, 1.0)
        traction = min(self.power / v_eff, self._remaining_grip(v, curvature))
        resist = self.drag(v) + self.rolling * (self.mass * G + self.downforce(v))
        return (traction - resist) / self.mass

    def max_decel(self, v: float, curvature: float) -> float:
        """Desaceleração máxima (m/s^2, positiva): freio + arrasto, limitada por aderência."""
        brake = min(self._remaining_grip(v, curvature), self.max_brake_g * G * self.mass)
        return (brake + self.drag(v)) / self.mass
