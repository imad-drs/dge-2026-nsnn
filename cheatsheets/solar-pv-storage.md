# Solar PV, solar thermal and storage

## PV
- Annual energy = kWp × specific yield. Algeria north ~1,600–1,800, south ~1,900–2,200 kWh/kWp/yr. Check site with **PVGIS** (free, EU JRC).
- Losses: heat (≈ −0.35%/°C above 25 °C cell temp), dust/sand soiling (can be 1–5%/week in desert without cleaning), inverter (~2–3%), cables.
- Area ≈ 5–6 m²/kWp (rooftop), ~1.5–2 ha/MWp (ground with spacing).
- Cost (utility scale, global) ~0.4–0.8 $/W installed; rooftop more. Verify locally.
- Algeria has national solar programmes (multi-GW targets); verify current status.

## Solar thermal
- Flat-plate / evacuated tube: hot water up to ~80–120 °C, efficiency 40–70%. Good for food, pharma, cleaning (CIP), pre-heating boiler feed water.
- Concentrated solar (parabolic trough, Fresnel): process steam 150–400 °C.

## Storage
| Type | Use | Numbers |
|---|---|---|
| Li-ion (LFP) | Hours | 85–95% round trip, 3,000–6,000 cycles |
| Thermal (hot water, molten salt, PCM) | Heat shifting | Cheap per kWh of heat |
| Pumped hydro | Grid scale | ~75–80% round trip |
| Hydrogen | Seasonal / industrial | ~30–40% power-to-power |

## Sizing recipe
1. Load profile (kWh/day, peak kW, day/night split).
2. PV kWp = annual kWh to cover / yield.
3. Storage = energy needed outside sun hours / DoD / efficiency.
4. Check grid connection rules and self-consumption options.
