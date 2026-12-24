# F1 Lap Simulator

![status](https://img.shields.io/badge/status-em%20desenvolvimento-orange)
![python](https://img.shields.io/badge/python-3.12-blue)
![método](https://img.shields.io/badge/método-quase%20estático%20(QSS)-informational)
![licença](https://img.shields.io/badge/licença-MIT-lightgrey)

Simulador de tempo de volta para carros de Fórmula 1. Dado um carro (massa, potência, aerodinâmica, pneus) e uma pista (retas e curvas), ele calcula a velocidade em cada metro do circuito, o tempo de volta e onde o carro está acelerando, freando ou limitado pela aderência.

É o mesmo tipo de ferramenta que as equipes usam como primeira etapa para responder perguntas de engenharia: vale a pena tirar asa para ganhar na reta? Quanto um pneu com mais aderência rende por volta?

![volta simulada](docs/volta.png)

## O que tem por trás

**1. Limite de curva.** Numa curva de raio R, a força centrípeta precisa ser sustentada pelo pneu. Com downforce, a aderência cresce com o quadrado da velocidade:

```
m · v² / R  =  μ · (m · g + ½ · ρ · ClA · v²)

           μ · m · g
v²  =  ─────────────────────
        m / R − μ · ½ · ρ · ClA
```

Quando o denominador chega a zero, a downforce cresce mais rápido que a força centrípeta: a curva deixa de limitar e quem manda é o motor. É por isso que curvas de alta de um F1 são feitas "de pé embaixo".

**2. Círculo de aderência.** O pneu tem um orçamento único de força. O que é usado para fazer a curva não está disponível para acelerar ou frear:

```
F_longitudinal_disponível = √( F_aderência² − F_lateral² )
```

**3. Passada para a frente.** A partir de cada ponto, o carro acelera o máximo que o motor (P / v) e a aderência permitem, descontando arrasto e resistência ao rolamento.

**4. Passada para trás.** Percorrendo a pista ao contrário, garante que o carro consegue frear a tempo para cada curva (até 4,5 g, mais o arrasto).

**5. Volta lançada.** O processo se repete emendando o fim da volta no começo até a velocidade convergir, como numa volta de classificação.

O tempo sai da soma de `ds / v` ao longo de toda a pista.

## Rodando

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m lapsim.cli tracks/circuito_exemplo.json
```

```json
{
  "pista": "Circuito Exemplo",
  "extensao_m": 4073.6,
  "tempo_volta": "0:55.373",
  "velocidade_max_kmh": 345.7,
  "velocidade_min_kmh": 87.7,
  "velocidade_media_kmh": 264.8
}
```

**Estudo de acerto** (menos asa para a reta):

```bash
python -m lapsim.cli tracks/circuito_exemplo.json --set cl_a=3.8 --set cd_a=1.0
```

**Varredura de parâmetro** (quanto vale cada unidade de downforce):

```bash
python -m lapsim.cli tracks/circuito_exemplo.json --sweep cl_a 3.0 5.5 6
```

## Modelando sua própria pista

Uma pista é uma lista de segmentos em JSON:

```json
{"name": "Minha pista", "segments": [
  {"type": "straight", "length": 900},
  {"type": "corner", "radius": 45, "angle": 90, "dir": "L"}
]}
```

`Track.closure_error()` diz se o traçado fecha (início e fim no mesmo ponto).

## Parâmetros do carro

| Parâmetro | Padrão | Significado |
|---|---|---|
| `mass` | 848 kg | carro mínimo + piloto e combustível médio |
| `power` | 720 kW | potência na roda, já descontadas as perdas |
| `cl_a` | 4,6 m² | downforce (coeficiente × área) |
| `cd_a` | 1,25 m² | arrasto (coeficiente × área) |
| `mu` | 1,45 | aderência do pneu |
| `max_brake_g` | 4,5 g | frenagem máxima |

Valores aproximados para estudo. Um JSON próprio pode ser passado com `--car`.

## Testes

```bash
pytest -q
```

Conferem o equilíbrio de forças na curva, o efeito da downforce, limites físicos em reta (velocidade máxima de potência contra arrasto), a frenagem antes de um grampo e se o circuito de exemplo fecha com média de velocidade plausível.

## Estrutura

```
lapsim/
  vehicle.py   modelo do carro: forças, limite de curva, aceleração e frenagem
  track.py     pista por segmentos, discretização e geometria
  solver.py    simulação quase estática (passadas para a frente e para trás)
  cli.py       linha de comando, varreduras e gráficos
tracks/        pistas em JSON
tests/         testes automatizados
```

## Limitações conhecidas

- Modelo de massa pontual: não considera transferência de carga, balanço aerodinâmico nem dinâmica de suspensão.
- Potência constante, sem curva de torque nem trocas de marcha.
- Pista plana, sem elevação nem inclinação lateral.
- Pneu sem degradação nem temperatura.

## Roteiro

- [ ] Comparar com telemetria real de F1 (biblioteca FastF1) e ajustar parâmetros
- [ ] Curva de potência com marchas e ERS (energia híbrida)
- [ ] Modelo de pneu com degradação e estratégia de pit stop
- [ ] Transferência de carga e balanço entre eixos
- [ ] Pistas reais a partir de coordenadas GPS

## Licença

MIT
