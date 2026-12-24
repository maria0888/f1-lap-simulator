"""Simulador de tempo de volta quase estático (QSS) para carros de Fórmula 1."""
from .solver import LapResult, format_time, simulate
from .track import Track
from .vehicle import Vehicle

__all__ = ["LapResult", "Track", "Vehicle", "format_time", "simulate"]
