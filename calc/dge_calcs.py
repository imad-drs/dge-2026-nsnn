"""
DGE quick-calculation library.

Every function prints its inputs and result when verbose=True, so outputs can be pasted
into slides or a research log. Default factors are ORDER-OF-MAGNITUDE values: verify
them for the real case and say so on the slide.

Run `python dge_calcs.py` to see the desalination worked example.
"""
from __future__ import annotations
import math

# ---------------------------------------------------------------- default factors
# All values are typical, to be verified. Tag them [ASSUMPTION] when used.
FACTORS = {
    "grid_dz_kgco2_per_kwh": 0.55,      # Algerian grid, mostly natural gas
    "gas_kgco2_per_kwh": 0.202,         # natural gas, per kWh of fuel (LHV)
    "gas_kgco2_per_nm3": 2.0,           # natural gas, per Nm3
    "gas_kwh_per_nm3": 10.5,            # higher heating value ~10.5, LHV ~9.5
    "diesel_kgco2_per_l": 2.68,
    "petrol_kgco2_per_l": 2.31,
    "lpg_kgco2_per_kg": 3.0,
    "h2_lhv_kwh_per_kg": 33.3,
    "electrolyser_kwh_per_kg_h2": 52.0,
    "pv_yield_north_dz_kwh_per_kwp": 1700,
    "pv_yield_south_dz_kwh_per_kwp": 2000,
    "pv_m2_per_kwp": 5.5,
    "water_cp_kj_per_kg_k": 4.18,
}


def _p(verbose, label, value, unit, note=""):
    if verbose:
        print(f"  {label:<38} {value:>14,.2f} {unit} {note}")
    return value


# ---------------------------------------------------------------- energy
def energy_kwh(power_kw: float, hours: float, verbose=True) -> float:
    """E = P * t"""
    return _p(verbose, "Energy", power_kw * hours, "kWh")


def heat_kwh(mass_kg: float, delta_t_k: float, cp_kj_per_kg_k: float = FACTORS["water_cp_kj_per_kg_k"], verbose=True) -> float:
    """Q = m * cp * dT, returned in kWh."""
    return _p(verbose, "Heat (m*cp*dT)", mass_kg * cp_kj_per_kg_k * delta_t_k / 3600, "kWh")


def affinity_power_ratio(speed_ratio: float, verbose=True) -> float:
    """Pumps/fans: power scales with speed cubed."""
    return _p(verbose, "Power ratio (speed^3)", speed_ratio ** 3, "-")


def vsd_savings_kwh(motor_kw: float, hours: float, speed_ratio: float, verbose=True) -> float:
    base = motor_kw * hours
    new = base * speed_ratio ** 3
    return _p(verbose, "VSD savings", base - new, "kWh/yr", f"({(1 - speed_ratio**3):.0%})")


# ---------------------------------------------------------------- renewables
def pv_kwp_for_energy(annual_kwh: float, yield_kwh_per_kwp: float = FACTORS["pv_yield_north_dz_kwh_per_kwp"], verbose=True) -> float:
    kwp = annual_kwh / yield_kwh_per_kwp
    _p(verbose, "PV size", kwp, "kWp")
    _p(verbose, "PV area (approx.)", kwp * FACTORS["pv_m2_per_kwp"], "m2")
    return kwp


def pv_energy_kwh(kwp: float, yield_kwh_per_kwp: float = FACTORS["pv_yield_north_dz_kwh_per_kwp"], verbose=True) -> float:
    return _p(verbose, "PV annual energy", kwp * yield_kwh_per_kwp, "kWh/yr")


def battery_kwh(daily_kwh_to_shift: float, depth_of_discharge: float = 0.9, efficiency: float = 0.92, verbose=True) -> float:
    return _p(verbose, "Battery capacity", daily_kwh_to_shift / depth_of_discharge / efficiency, "kWh")


def h2_from_electricity_kg(kwh: float, kwh_per_kg: float = FACTORS["electrolyser_kwh_per_kg_h2"], verbose=True) -> float:
    return _p(verbose, "Hydrogen produced", kwh / kwh_per_kg, "kg H2")


# ---------------------------------------------------------------- carbon
def co2_from_electricity_t(kwh: float, factor: float = FACTORS["grid_dz_kgco2_per_kwh"], verbose=True) -> float:
    return _p(verbose, "CO2 electricity", kwh * factor / 1000, "t CO2")


def co2_from_gas_nm3_t(nm3: float, factor: float = FACTORS["gas_kgco2_per_nm3"], verbose=True) -> float:
    return _p(verbose, "CO2 natural gas", nm3 * factor / 1000, "t CO2")


def co2_from_diesel_t(litres: float, factor: float = FACTORS["diesel_kgco2_per_l"], verbose=True) -> float:
    return _p(verbose, "CO2 diesel", litres * factor / 1000, "t CO2")


def abatement_cost(capex: float, lifetime_yr: float, delta_opex_per_yr: float, t_co2_avoided_per_yr: float,
                   discount_rate: float = 0.08, verbose=True) -> float:
    """Cost per tonne CO2 avoided. delta_opex negative = savings."""
    annual_capex = capex * crf(discount_rate, lifetime_yr)
    return _p(verbose, "Abatement cost", (annual_capex + delta_opex_per_yr) / t_co2_avoided_per_yr, "currency/t CO2")


# ---------------------------------------------------------------- economics
def crf(rate: float, years: float) -> float:
    """Capital recovery factor."""
    if rate == 0:
        return 1 / years
    return rate * (1 + rate) ** years / ((1 + rate) ** years - 1)


def simple_payback(capex: float, annual_savings: float, verbose=True) -> float:
    return _p(verbose, "Simple payback", capex / annual_savings if annual_savings > 0 else math.inf, "years")


def npv(capex: float, annual_cashflow: float, years: int, rate: float = 0.08, verbose=True) -> float:
    value = -capex + sum(annual_cashflow / (1 + rate) ** t for t in range(1, years + 1))
    return _p(verbose, f"NPV ({years} yr, {rate:.0%})", value, "currency")


def irr(capex: float, annual_cashflow: float, years: int, verbose=True) -> float:
    lo, hi = -0.99, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(capex, annual_cashflow, years, mid, verbose=False) > 0:
            lo = mid
        else:
            hi = mid
    return _p(verbose, "IRR", mid * 100, "%")


def lcoe(capex: float, opex_per_yr: float, annual_kwh: float, years: int, rate: float = 0.08, verbose=True) -> float:
    return _p(verbose, "LCOE", (capex * crf(rate, years) + opex_per_yr) / annual_kwh, "currency/kWh")


def sensitivity(func, base_kwargs: dict, param: str, factors=(0.7, 1.0, 1.3), verbose=True) -> dict:
    """Run func with one parameter scaled. Returns {factor: result}."""
    out = {}
    for f in factors:
        kw = dict(base_kwargs)
        kw[param] = kw[param] * f
        kw["verbose"] = False
        out[f] = func(**kw)
        if verbose:
            print(f"  {param} x{f:<4} -> {out[f]:,.2f}")
    return out


# ---------------------------------------------------------------- example
def desalination_example():
    print("\n=== Desalination worked example (see workflow/example-desalination.md) ===")
    m3_per_day, sec = 50_000, 3.5           # m3/day, kWh/m3 [ASSUMPTION]
    print("Baseline")
    annual_kwh = energy_kwh(m3_per_day * sec / 24, 24 * 365)
    co2 = co2_from_electricity_t(annual_kwh)
    _p(True, "CO2 per m3", co2 * 1000 / (m3_per_day * 365), "kg/m3")
    _p(True, "Electricity cost @0.04 $/kWh", annual_kwh * 0.04, "$/yr")
    print("Solar PV 20 MWp")
    pv = pv_energy_kwh(20_000)
    _p(True, "Share of plant energy", pv / annual_kwh * 100, "%")
    co2_from_electricity_t(pv)
    capex = 20_000 * 1000 * 0.6             # 0.6 $/W [ASSUMPTION]
    print("Payback at subsidised vs real price")
    for price in (0.04, 0.08):
        simple_payback(capex, pv * price)
    print("NPV at 0.08 $/kWh")
    npv(capex, pv * 0.08 - 0.01 * capex, 25)


def dairy_baseline_example():
    print("\n=== Practice challenge 2 baseline (dairy) ===")
    total = co2_from_gas_nm3_t(1_800_000) + co2_from_electricity_t(3_200_000) + co2_from_diesel_t(180_000)
    _p(True, "Total", total, "t CO2/yr")


if __name__ == "__main__":
    desalination_example()
    dairy_baseline_example()
