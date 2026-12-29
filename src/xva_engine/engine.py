"""Zero-dependency Monte Carlo IRS Exposure Profile (EE, EPE, 95% PFE, CVA, DVA)."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class SwapXVASpec:
    notional: float = 10_000_000.0
    maturity_years: float = 5.0
    fixed_rate: float = 0.042
    r0: float = 0.042
    mean_rev_a: float = 0.25
    long_run_b: float = 0.042
    rate_vol: float = 0.012
    cpty_hazard: float = 0.025  # counterparty hazard rate (250 bps)
    own_hazard: float = 0.010  # own bank hazard rate (100 bps)
    recovery: float = 0.40
    steps_per_year: int = 4


@dataclass(frozen=True)
class XVAResult:
    time_grid: List[float]
    ee_profile: List[float]
    ene_profile: List[float]
    pfe95_profile: List[float]
    epe: float
    max_pfe95: float
    cva: float
    dva: float
    bilateral_cva: float
    cva_bps: float


def compute_swap_xva(spec: SwapXVASpec, n_paths: int = 600, seed: int = 42) -> XVAResult:
    """Simulate Hull-White/Vasicek short-rate paths to compute IRS EE, PFE95, CVA & DVA."""
    if spec.notional <= 0.0 or spec.maturity_years <= 0.0:
        raise ValueError("notional and maturity_years must be positive")
    if not (0.0 <= spec.recovery < 1.0):
        raise ValueError("recovery must be in [0, 1)")

    n_steps = max(2, int(round(spec.maturity_years * spec.steps_per_year)))
    dt = spec.maturity_years / n_steps
    sqrt_dt = math.sqrt(dt)
    rng = random.Random(seed)
    times = [i * dt for i in range(n_steps + 1)]

    pos_exp: List[List[float]] = [[] for _ in range(n_steps + 1)]
    neg_exp: List[List[float]] = [[] for _ in range(n_steps + 1)]

    for _ in range(n_paths):
        r = spec.r0
        for step in range(n_steps + 1):
            t_rem = max(0.0, spec.maturity_years - times[step])
            # Approximate payer-swap MTM = Notional * (r - K) * annuity_factor(t_rem)
            if t_rem > 1e-6:
                annuity = (1.0 - math.exp(-max(0.005, r) * t_rem)) / max(0.005, r)
                mtm = spec.notional * (r - spec.fixed_rate) * annuity
            else:
                mtm = 0.0
            pos_exp[step].append(max(0.0, mtm))
            neg_exp[step].append(max(0.0, -mtm))
            if step < n_steps:
                z = rng.gauss(0.0, 1.0)
                r += spec.mean_rev_a * (spec.long_run_b - r) * dt + spec.rate_vol * sqrt_dt * z

    ee_prof, ene_prof, pfe_prof = [], [], []
    for step in range(n_steps + 1):
        p_sorted = sorted(pos_exp[step])
        ee_prof.append(sum(p_sorted) / n_paths)
        ene_prof.append(sum(neg_exp[step]) / n_paths)
        idx95 = min(n_paths - 1, int(round(0.95 * (n_paths - 1))))
        pfe_prof.append(p_sorted[idx95])

    lgd = 1.0 - spec.recovery
    cva = 0.0
    dva = 0.0
    for i in range(1, n_steps + 1):
        t_prev, t_curr = times[i - 1], times[i]
        t_mid = 0.5 * (t_prev + t_curr)
        df = math.exp(-spec.r0 * t_mid)
        dp_cpty = math.exp(-spec.cpty_hazard * t_prev) - math.exp(-spec.cpty_hazard * t_curr)
        dp_own = math.exp(-spec.own_hazard * t_prev) - math.exp(-spec.own_hazard * t_curr)
        ee_mid = 0.5 * (ee_prof[i - 1] + ee_prof[i])
        ene_mid = 0.5 * (ene_prof[i - 1] + ene_prof[i])
        cva += lgd * df * ee_mid * dp_cpty
        dva += lgd * df * ene_mid * dp_own

    epe = sum(ee_prof) / len(ee_prof)
    return XVAResult(
        time_grid=times,
        ee_profile=ee_prof,
        ene_profile=ene_prof,
        pfe95_profile=pfe_prof,
        epe=epe,
        max_pfe95=max(pfe_prof),
        cva=cva,
        dva=dva,
        bilateral_cva=cva - dva,
        cva_bps=(cva / spec.notional) * 10000.0,
    )
