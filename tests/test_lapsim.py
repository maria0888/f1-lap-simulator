import math
from dataclasses import replace

from lapsim import Track, Vehicle, simulate
from lapsim.vehicle import G, RHO

CAR = Vehicle()


def test_corner_speed_balances_forces():
    k = 1 / 60
    v = CAR.corner_speed(k)
    lateral = CAR.mass * v * v * k
    assert math.isclose(lateral, CAR.grip(v), rel_tol=1e-9)


def test_straight_has_no_corner_limit():
    assert CAR.corner_speed(0.0) == math.inf


def test_more_downforce_means_faster_corners():
    assert replace(CAR, cl_a=5.5).corner_speed(1 / 80) > CAR.corner_speed(1 / 80)


def test_standing_start_on_straight_matches_physics_bounds():
    track = Track.from_segments("reta", [{"type": "straight", "length": 1000}], step=1)
    r = simulate(track, CAR, flying=False, v_start=0.0)
    # Nunca mais rápido que a velocidade em que a potência só vence o arrasto
    v_top = (CAR.power / (0.5 * RHO * CAR.cd_a)) ** (1 / 3)
    assert r.v.max() < v_top
    # Nem mais rápido que um carro acelerando a 1.5 g o tempo todo
    assert r.lap_time > math.sqrt(2 * 1000 / (1.5 * G))


def test_car_brakes_before_hairpin():
    track = Track.from_segments("grampo", [{"type": "straight", "length": 800},
                                           {"type": "corner", "radius": 30, "angle": 180, "dir": "L"}], step=1)
    r = simulate(track, CAR, flying=False, v_start=60)
    entry = int((track.curvature > 0).argmax())          # primeiro ponto da curva
    assert r.v[entry] <= CAR.corner_speed(1 / 30) + 0.5
    assert r.v[: entry - 50].max() > r.v[entry] * 2      # chegou rápido e freou


def test_example_track_closes_and_lap_is_plausible():
    track = Track.load("tracks/circuito_exemplo.json")
    assert track.closure_error() < 1.0
    r = simulate(track, CAR)
    avg_kmh = track.length / r.lap_time * 3.6
    assert 180 < avg_kmh < 300
