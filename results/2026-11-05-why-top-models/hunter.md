# Does hunting explain the top models' lead?

| Player | Wins | Eagle lost | Kills / game | Lives lost / game |
|---|---|---|---|---|
| Hunting script | 18 | 13 | 12.1 | 2.63 |
| Hunting script, firing as it drives | 16 | 26 | 10.6 | 2.36 |
| Hint follower, careful (baseline) | 12 | 20 | 11.1 | 2.57 |
| Turret (baseline) | 9 | 64 | 9.2 | 1.64 |
| Claude Opus 5.5 | 54 | 5 | 15.7 | 2.04 |
| gpt-6.1-sol | 49 | 5 | 15.4 | 2.09 |
| gpt-6-luna | 18 | 7 | 10.2 | 2.65 |
| Claude Haiku 5.5 | 11 | 16 | 10.4 | 2.62 |
| Claude Sonnet 5.5 | 8 | 16 | 10.5 | 2.61 |

## Paired, map as the unit

| Comparison | Wins / game (95%), p | Kills / game (95%), p | Eagle lost / game (95%), p |
|---|---|---|---|
| Hunting script vs Hint follower, careful (baseline) | +0.057 (-0.029 to +0.143), p 0.2927 | +1.029 (-0.286 to +2.324), p 0.1332 | -0.067 (-0.162 to +0.029), p 0.2335 |
| Hunting script vs Claude Opus 5.5 | -0.343 (-0.448 to -0.248), p 0.0000 | -3.600 (-4.867 to -2.410), p 0.0000 | +0.076 (-0.010 to +0.152), p 0.1163 |
| Hunting script vs gpt-6.1-sol | -0.295 (-0.390 to -0.190), p 0.0000 | -3.362 (-4.762 to -1.990), p 0.0001 | +0.076 (+0.010 to +0.143), p 0.0762 |
| Hunting script vs gpt-6-luna | +0.000 (-0.086 to +0.076), p 1.0000 | +1.848 (+0.705 to +2.933), p 0.0033 | +0.057 (-0.029 to +0.133), p 0.2682 |
| Hunting script vs Claude Haiku 5.5 | +0.067 (+0.010 to +0.133), p 0.0918 | +1.657 (+0.610 to +2.667), p 0.0042 | -0.029 (-0.133 to +0.076), p 0.7236 |
| Hunting script vs Claude Sonnet 5.5 | +0.095 (+0.029 to +0.162), p 0.0176 | +1.552 (+0.210 to +2.762), p 0.0251 | -0.029 (-0.124 to +0.067), p 0.6945 |
| Hunting script, firing as it drives vs Hint follower, careful (baseline) | +0.038 (-0.029 to +0.105), p 0.4316 | -0.457 (-1.733 to +0.638), p 0.4885 | +0.057 (-0.038 to +0.162), p 0.3732 |
| Hunting script, firing as it drives vs Claude Opus 5.5 | -0.362 (-0.467 to -0.257), p 0.0000 | -5.086 (-6.448 to -3.781), p 0.0000 | +0.200 (+0.086 to +0.324), p 0.0030 |
| Hunting script, firing as it drives vs gpt-6.1-sol | -0.314 (-0.400 to -0.229), p 0.0000 | -4.848 (-6.457 to -3.314), p 0.0000 | +0.200 (+0.095 to +0.314), p 0.0019 |
| Hunting script, firing as it drives vs gpt-6-luna | -0.019 (-0.095 to +0.048), p 0.7969 | +0.362 (-0.857 to +1.629), p 0.5854 | +0.181 (+0.076 to +0.295), p 0.0050 |
| Hunting script, firing as it drives vs Claude Haiku 5.5 | +0.048 (-0.010 to +0.105), p 0.1797 | +0.171 (-1.143 to +1.371), p 0.8080 | +0.095 (-0.019 to +0.210), p 0.1566 |
| Hunting script, firing as it drives vs Claude Sonnet 5.5 | +0.076 (+0.019 to +0.143), p 0.0352 | +0.067 (-1.105 to +1.200), p 0.9265 | +0.095 (-0.010 to +0.210), p 0.1459 |

## Checks

- Hunting script: 105 games, replay problems 0. Share of answers: Hunt 26%, Firing spot 21%, Clear shot 15%, Turret 13%, Right now 10%, Power-up 8%, Hunt: open the way 7%, Dodge 1%.
- Hunting script, firing as it drives: 105 games, replay problems 0. Share of answers: Hunt 28%, Firing spot 22%, Clear shot 14%, Turret 13%, Power-up 9%, Right now 8%, Hunt: open the way 6%, Dodge 1%.
