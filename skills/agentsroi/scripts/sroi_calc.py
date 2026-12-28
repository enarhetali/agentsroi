#!/usr/bin/env python3
"""Deterministic SROI Calculator for Psychology & Social Humanities Research.

Zero-dependency Python stdlib module & CLI grounded in:
- Social Value International (SVI) 6-stage protocol
- HM Treasury Green Book & Wellbeing Guidance for Appraisal (WELLBY, 2021)
- HACT Mental Health Social Value Calculator v1.0 (SWEMWBS 12-band lookup)
- Indonesian Official Proxies (PMK SBM, BPS Sakernas, Permenkes 3/2023, SRTP 6.1%)
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import dataclass, field
from typing import Any, Dict, List, Literal, Optional, Sequence, Tuple

RetentionMode = Literal["multiplicative", "additive"]

CURRENCY_DEFAULT_DISCOUNT: Dict[str, float] = {
    "IDR": 0.061,  # Indonesia SRTP ~6.1% (ADB/Kemenkeu/SII 2026)
    "GBP": 0.035,  # UK HM Treasury Green Book real SRTP
    "AUD": 0.050,  # Australian PBAC health/social discount rate
    "USD": 0.035,
    "EUR": 0.035,
}

PSYCHOLOGY_PILLAR_DEFAULTS: Dict[str, Dict[str, Any]] = {
    "clinical": {
        "deadweight": 0.27,
        "attribution": 0.25,
        "displacement": 0.05,
        "drop_off": 0.25,
        "instruments": ["PHQ-9", "GAD-7", "WHO-5", "SWEMWBS", "ONS-4 WELLBY"],
    },
    "io": {
        "deadweight": 0.15,
        "attribution": 0.25,
        "displacement": 0.05,
        "drop_off": 0.25,
        "instruments": ["MBI", "iPCQ Absenteeism/Presenteeism", "Turnover Intention"],
    },
    "educational": {
        "deadweight": 0.15,
        "attribution": 0.20,
        "displacement": 0.01,
        "drop_off": 0.20,
        "instruments": ["School Climate", "CAAASI-Dem", "Academic Self-Efficacy"],
    },
    "community": {
        "deadweight": 0.20,
        "attribution": 0.25,
        "displacement": 0.00,
        "drop_off": 0.25,
        "instruments": ["UCLA Loneliness", "DJGLS", "Social Trust", "SPTK 0-10"],
    },
}

SWEMWBS_BANDS_GBP: List[Tuple[int, int, float]] = [
    (7, 14, 0.0),
    (15, 16, 9639.0),
    (17, 18, 12255.0),
    (19, 20, 17561.0),
    (21, 22, 21049.0),
    (23, 24, 22944.0),
    (25, 26, 24225.0),
    (27, 28, 24877.0),
    (29, 30, 25480.0),
    (31, 32, 25856.0),
    (33, 34, 26175.0),
    (35, 35, 26793.0),
]


@dataclass
class ScaleSpec:
    """Extensible psychometric/index specification for any pre-post or cohort scale."""

    name: str
    direction: Literal["higher_better", "lower_better"] = "higher_better"
    mode: Literal["mcid", "cutoff", "lookup_bands", "continuous_delta"] = "mcid"
    mcid: float = 0.0
    cutoff: Optional[float] = None
    bands: Optional[List[Tuple[float, float, float]]] = None


BUILTIN_SCALES: Dict[str, ScaleSpec] = {
    "SWEMWBS": ScaleSpec(
        name="SWEMWBS",
        direction="higher_better",
        mode="lookup_bands",
        bands=[(float(lo), float(hi), val) for lo, hi, val in SWEMWBS_BANDS_GBP],
    ),
    "PHQ-9": ScaleSpec(name="PHQ-9", direction="lower_better", mode="mcid", mcid=5.0, cutoff=10.0),
    "GAD-7": ScaleSpec(name="GAD-7", direction="lower_better", mode="mcid", mcid=4.0, cutoff=8.0),
    "WHO-5": ScaleSpec(name="WHO-5", direction="higher_better", mode="mcid", mcid=10.0, cutoff=50.0),
    "MBI-EE": ScaleSpec(name="MBI-EE", direction="lower_better", mode="mcid", mcid=5.0, cutoff=27.0),
    "UCLA-LONELINESS": ScaleSpec(name="UCLA-Loneliness", direction="lower_better", mode="mcid", mcid=4.0),
    "ONS-4": ScaleSpec(name="ONS-4", direction="higher_better", mode="continuous_delta"),
    "SPTK": ScaleSpec(name="SPTK", direction="higher_better", mode="continuous_delta"),
}


# Official Standar Biaya Universitas Indonesia (Peraturan Rektor UI No. 24/2026)
# Effective 1 September 2026 — usable for both Inputs and Psychology Service Proxies
SB_UI_2026_PROXIES: Dict[str, Dict[str, Any]] = {
    "jasa_konseling_psikolog": {"amount_idr": 500_000, "unit": "O/K", "ref": "Lampiran I No. 6 (p. 6)"},
    "konselor_psikolog_klinis_jam": {"amount_idr": 175_000, "unit": "O/J", "ref": "Lampiran V No. 3d (p. 87)"},
    "pemeriksaan_psikologis": {"amount_idr": 3_000_000, "unit": "O/Peserta", "ref": "Lampiran V No. 11a (p. 101)"},
    "konseling_terapi_peserta": {"amount_idr": 2_000_000, "unit": "O/Peserta", "ref": "Lampiran V No. 11b (p. 101)"},
    "wawancara_fgd_psikolog": {"amount_idr": 750_000, "unit": "O/Peserta", "ref": "Lampiran V No. 11c (p. 101)"},
    "instruktur_tes_psikologi": {"amount_idr": 500_000, "unit": "O/Sesi", "ref": "Lampiran V No. 11e (p. 101)"},
    "ketua_peneliti_pengabdi_bulan": {"amount_idr": 3_600_000, "unit": "O/B", "ref": "Lampiran III No. 2 (p. 42)"},
    "anggota_peneliti_pengabdi_bulan": {"amount_idr": 2_400_000, "unit": "O/B", "ref": "Lampiran III No. 2 (p. 42)"},
    "pembantu_peneliti_jam": {"amount_idr": 25_000, "unit": "O/J", "ref": "Lampiran III No. 2 (p. 43)"},
    "pembantu_lapangan_hari": {"amount_idr": 80_000, "unit": "O/H", "ref": "Lampiran III No. 2 (p. 43)"},
    "petugas_survei_responden": {"amount_idr": 8_000, "unit": "O/Responden", "ref": "Lampiran III No. 2 (p. 43)"},
    "biaya_responden": {"amount_idr": 50_000, "unit": "O/Responden", "ref": "Lampiran III No. 2 (p. 43)"},
    "narasumber_s3_nasional_jam": {"amount_idr": 1_300_000, "unit": "O/J", "ref": "Lampiran V No. 5 (p. 92)"},
    "fasilitator_nasional_sesi": {"amount_idr": 650_000, "unit": "O/Sesi", "ref": "Lampiran V No. 5 (p. 93)"},
}


def get_ui_proxy(key: str) -> Dict[str, Any]:
    """Return an official Peraturan Rektor UI No. 24/2026 (SB UI 2026) rate entry."""
    k = key.lower().strip()
    if k not in SB_UI_2026_PROXIES:
        raise ValueError(f"Unknown SB UI 2026 key '{key}'. Choose from: {list(SB_UI_2026_PROXIES)}")
    return dict(SB_UI_2026_PROXIES[k])


def get_pillar_defaults(pillar: str) -> Dict[str, Any]:
    """Return empirically grounded counterfactual defaults for a Psychology pillar."""
    key = pillar.lower().strip()
    if key not in PSYCHOLOGY_PILLAR_DEFAULTS:
        raise ValueError(f"Unknown psychology pillar '{pillar}'. Choose from: {list(PSYCHOLOGY_PILLAR_DEFAULTS)}")
    return dict(PSYCHOLOGY_PILLAR_DEFAULTS[key])


def default_discount_rate(currency: str, wellby_utility: bool = False) -> float:
    """Return currency-aware social discount rate, or 1.5% for pure WELLBY utility."""
    if wellby_utility:
        return 0.015
    return CURRENCY_DEFAULT_DISCOUNT.get(currency.upper(), 0.035)


def lookup_band_value(score: float, bands: Sequence[Tuple[float, float, float]]) -> float:
    """Look up a numeric score in an arbitrary list of (low, high, value) bands."""
    for low, high, val in bands:
        if low <= score <= high:
            return float(val)
    raise ValueError(f"Score {score} falls outside configured lookup bands")


def swemwbs_lookup_gbp(score: int) -> float:
    """Map an integer SWEMWBS score (7-35) to HACT v1.0 GBP value."""
    if score < 7 or score > 35:
        raise ValueError(f"SWEMWBS score must be between 7 and 35, got {score}")
    return lookup_band_value(float(score), [(float(lo), float(hi), v) for lo, hi, v in SWEMWBS_BANDS_GBP])


def swemwbs_cohort_net_gbp(
    pre_scores: Sequence[int],
    post_scores: Sequence[int],
    deadweight: float = 0.27,
) -> float:
    """Compute net SWEMWBS value across paired individuals, preserving negative shifts."""
    if len(pre_scores) != len(post_scores):
        raise ValueError("pre_scores and post_scores must have equal length")
    gross = sum(swemwbs_lookup_gbp(p2) - swemwbs_lookup_gbp(p1) for p1, p2 in zip(pre_scores, post_scores))
    return gross * (1.0 - deadweight)


def likert_slope_rescale(beta_k: float, k_levels: int, target_levels: int = 11) -> float:
    """HMT (2021) Annex 2 cross-scale Likert slope rescaling: beta_l = beta_k * (l / k)."""
    if k_levels <= 0 or target_levels <= 0:
        raise ValueError("Scale levels must be positive")
    return beta_k * (target_levels / k_levels)


def compensating_surplus(mean_net_income: float, delta_ls: float, beta_y: float = 1.96) -> float:
    """HMT (2021) / Fujiwara (2013) non-marginal wellbeing valuation: M * [1 - exp(-dLS / beta_Y)]."""
    return mean_net_income * (1.0 - math.exp(-delta_ls / beta_y))


def wellby_ppp_transfer(
    wtp_base: float = 13000.0,
    ppp_target: float = 4750.0,
    deflator_base: float = 1.0,
    gdp_cap_target: float = 14650.0,
    gdp_cap_base: float = 49500.0,
    eta: float = 1.3,
) -> float:
    """HM Treasury (2021, p. 57) PPP + income-elasticity WELLBY transfer across countries/years."""
    if deflator_base <= 0 or gdp_cap_base <= 0:
        raise ValueError("Base deflator and GDP/capita must be positive")
    return wtp_base * (ppp_target / deflator_base) * ((gdp_cap_target / gdp_cap_base) ** eta)


def ipcq_presenteeism_cost(
    days_impaired: float,
    efficiency_0_to_10: float,
    hours_per_day: float,
    hourly_wage: float,
) -> float:
    """iPCQ productivity loss from presenteeism."""
    efficiency_clamped = max(0.0, min(10.0, efficiency_0_to_10))
    return days_impaired * (1.0 - efficiency_clamped / 10.0) * hours_per_day * hourly_wage


def _is_improved(pre: float, post: float, spec: ScaleSpec) -> bool:
    if spec.mode == "cutoff" and spec.cutoff is not None:
        if spec.direction == "lower_better":
            return pre >= spec.cutoff and post < spec.cutoff
        return pre <= spec.cutoff and post > spec.cutoff
    delta = (pre - post) if spec.direction == "lower_better" else (post - pre)
    return delta >= spec.mcid


def analyze_cohort_csv(
    csv_path: str,
    scale: ScaleSpec,
    pre_col: str = "pre_score",
    post_col: str = "post_score",
    group_col: Optional[str] = None,
    treatment_label: str = "treatment",
    control_label: str = "control",
) -> Dict[str, Any]:
    """Analyze individual pre-post CSV rows for any built-in or custom ScaleSpec.

    Automatically computes control-group Deadweight when `group_col` is provided.
    """
    treat_pairs: List[Tuple[float, float]] = []
    ctrl_pairs: List[Tuple[float, float]] = []

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            pre = float(row[pre_col])
            post = float(row[post_col])
            if group_col and group_col in row:
                grp = row[group_col].strip().lower()
                if grp == control_label.lower():
                    ctrl_pairs.append((pre, post))
                else:
                    treat_pairs.append((pre, post))
            else:
                treat_pairs.append((pre, post))

    if not treat_pairs:
        raise ValueError("No treatment rows found in CSV")

    n_treat = len(treat_pairs)
    mean_pre = sum(p[0] for p in treat_pairs) / n_treat
    mean_post = sum(p[1] for p in treat_pairs) / n_treat
    mean_gain = (mean_pre - mean_post) if scale.direction == "lower_better" else (mean_post - mean_pre)

    result: Dict[str, Any] = {
        "scale": scale.name,
        "mode": scale.mode,
        "n_treatment": n_treat,
        "n_control": len(ctrl_pairs),
        "mean_pre": round(mean_pre, 3),
        "mean_post": round(mean_post, 3),
        "mean_gain": round(mean_gain, 3),
    }

    if scale.mode == "lookup_bands":
        if not scale.bands:
            raise ValueError("lookup_bands mode requires non-empty bands")
        treat_gross = sum(lookup_band_value(p2, scale.bands) - lookup_band_value(p1, scale.bands) for p1, p2 in treat_pairs)
        result["gross_value_treatment"] = round(treat_gross, 2)
        if ctrl_pairs:
            ctrl_gross = sum(lookup_band_value(p2, scale.bands) - lookup_band_value(p1, scale.bands) for p1, p2 in ctrl_pairs)
            treat_avg = treat_gross / n_treat
            ctrl_avg = ctrl_gross / len(ctrl_pairs)
            dw = min(1.0, max(0.0, ctrl_avg / treat_avg)) if treat_avg > 0 else 0.0
            result["estimated_deadweight"] = round(dw, 4)
        return result

    if scale.mode == "continuous_delta":
        total_delta = sum((p1 - p2) if scale.direction == "lower_better" else (p2 - p1) for p1, p2 in treat_pairs)
        result["quantity_wellby_or_units"] = round(total_delta, 3)
        if ctrl_pairs:
            ctrl_delta = sum((p1 - p2) if scale.direction == "lower_better" else (p2 - p1) for p1, p2 in ctrl_pairs)
            t_avg = total_delta / n_treat
            c_avg = ctrl_delta / len(ctrl_pairs)
            result["estimated_deadweight"] = round(min(1.0, max(0.0, c_avg / t_avg)) if t_avg > 0 else 0.0, 4)
        return result

    n_improved = sum(1 for p1, p2 in treat_pairs if _is_improved(p1, p2, scale))
    treat_rate = n_improved / n_treat
    result["n_improved"] = n_improved
    result["treatment_improvement_rate"] = round(treat_rate, 4)

    if ctrl_pairs:
        c_improved = sum(1 for p1, p2 in ctrl_pairs if _is_improved(p1, p2, scale))
        ctrl_rate = c_improved / len(ctrl_pairs)
        dw = min(1.0, max(0.0, ctrl_rate / treat_rate)) if treat_rate > 0 else 0.0
        result["control_improvement_rate"] = round(ctrl_rate, 4)
        result["estimated_deadweight"] = round(dw, 4)

    return result


@dataclass
class OutcomeItem:
    name: str
    quantity: float
    proxy_value: float
    stakeholder: str = "Beneficiaries"
    instrument: str = ""
    deadweight: float = 0.0
    attribution: float = 0.0
    displacement: float = 0.0
    drop_off: float = 0.0
    horizon_years: Optional[int] = None
    is_negative: bool = False

    def gross_year1(self) -> float:
        raw = abs(self.quantity * self.proxy_value)
        return -raw if (self.is_negative or self.proxy_value < 0) else raw

    def retention_factor(self, mode: RetentionMode = "multiplicative") -> float:
        if mode == "additive":
            return max(0.0, 1.0 - self.deadweight - self.attribution - self.displacement)
        return (1.0 - self.deadweight) * (1.0 - self.attribution) * (1.0 - self.displacement)

    def net_year1(self, mode: RetentionMode = "multiplicative") -> float:
        return self.gross_year1() * self.retention_factor(mode)


@dataclass
class SROIModel:
    name: str
    currency: str
    total_inputs: float
    outcomes: List[OutcomeItem] = field(default_factory=list)
    horizon_years: int = 1
    discount_rate: Optional[float] = None
    retention_mode: RetentionMode = "multiplicative"
    discount_year1: bool = True
    wellby_utility_rate: bool = False
    is_nominal_cashflow: bool = False
    negative_outcomes_checked: bool = False
    tier: int = 1

    def effective_discount_rate(self) -> float:
        if self.discount_rate is not None:
            return self.discount_rate
        return default_discount_rate(self.currency, wellby_utility=self.wellby_utility_rate)


def audit_model(model: SROIModel, result: Optional[Dict[str, Any]] = None) -> List[Dict[str, str]]:
    """Q1 methodological linter: flag double-counting, real-vs-nominal, and Tier-2 traps."""
    warnings: List[Dict[str, str]] = []
    instruments_upper = " ".join((o.instrument + " " + o.name).upper() for o in model.outcomes)

    if "SWEMWBS" in instruments_upper and ("SVB" in instruments_upper or "SOCIAL VALUE BANK" in instruments_upper):
        warnings.append({
            "code": "DOUBLE_COUNT_SWEMWBS_SVB",
            "severity": "HIGH",
            "message": "Never sum SWEMWBS Mental Health Calculator values with HACT SVB values in the same numerator (Friend et al., 2026).",
        })
    if "WELLBY" in instruments_upper and ("QALY" in instruments_upper or "DALY" in instruments_upper):
        warnings.append({
            "code": "DOUBLE_COUNT_WELLBY_QALY",
            "severity": "HIGH",
            "message": "Never sum WELLBY values on top of QALYs/DALYs (HM Treasury, 2021).",
        })

    r = model.effective_discount_rate()
    if model.is_nominal_cashflow and r <= 0.04:
        warnings.append({
            "code": "REAL_VS_NOMINAL_TRAP",
            "severity": "HIGH",
            "message": "Applying a real ~3.5% SRTP to nominal/inflated cash flows overstates 10-20yr SROI by 15-30% (Pathak & Dattani, 2014).",
        })

    has_negative = any(o.is_negative or o.proxy_value < 0 for o in model.outcomes)
    if not has_negative and not model.negative_outcomes_checked:
        warnings.append({
            "code": "MISSING_NEGATIVE_CHECK",
            "severity": "MEDIUM",
            "message": "No negative/unintended outcome recorded. Confirm participants were asked about stress, time loss, or stigma.",
        })

    if result and model.horizon_years == 1 and result.get("sroi_ratio", 1.0) < 1.0 and model.tier == 1:
        warnings.append({
            "code": "YEAR1_HORIZON_BIAS",
            "severity": "MEDIUM",
            "message": "Year-1 ratio < 1.0. For pilots, capacity-building, or basic research, use Tier-2 Outcome Maturity Score (0-100) + 3-Year Forecast.",
        })

    return warnings


def compute_sroi(model: SROIModel) -> Dict[str, Any]:
    """Compute deterministic SROI metrics, annual cash flows, and outcome breakdowns."""
    if model.total_inputs <= 0:
        raise ValueError("total_inputs must be positive")
    if model.horizon_years < 1:
        raise ValueError("horizon_years must be >= 1")

    r = model.effective_discount_rate()
    annual_undiscounted = [0.0 for _ in range(model.horizon_years)]
    annual_pv = [0.0 for _ in range(model.horizon_years)]
    outcome_rows: List[Dict[str, Any]] = []

    for item in model.outcomes:
        h = item.horizon_years if item.horizon_years is not None else model.horizon_years
        h = max(1, min(h, model.horizon_years))
        gross_y1 = item.gross_year1()
        ret = item.retention_factor(model.retention_mode)
        net_y1 = gross_y1 * ret
        item_pv = 0.0

        for yr_idx in range(h):
            decayed = net_y1 * ((1.0 - item.drop_off) ** yr_idx)
            power = (yr_idx + 1) if model.discount_year1 else yr_idx
            pv = decayed / ((1.0 + r) ** power)
            annual_undiscounted[yr_idx] += decayed
            annual_pv[yr_idx] += pv
            item_pv += pv

        outcome_rows.append(
            {
                "name": item.name,
                "stakeholder": item.stakeholder,
                "instrument": item.instrument,
                "gross_year1": round(gross_y1, 2),
                "retention_factor": round(ret, 6),
                "net_year1": round(net_y1, 2),
                "present_value": round(item_pv, 2),
                "is_negative": item.is_negative or item.proxy_value < 0,
            }
        )

    total_pv = sum(annual_pv)
    npv = total_pv - model.total_inputs
    sroi_ratio = total_pv / model.total_inputs
    net_sroi_ratio = npv / model.total_inputs

    cum_pv = 0.0
    payback_year: Optional[int] = None
    for idx, pv in enumerate(annual_pv, start=1):
        cum_pv += pv
        if payback_year is None and cum_pv >= model.total_inputs:
            payback_year = idx

    res: Dict[str, Any] = {
        "name": model.name,
        "currency": model.currency.upper(),
        "total_inputs": round(model.total_inputs, 2),
        "horizon_years": model.horizon_years,
        "discount_rate": r,
        "retention_mode": model.retention_mode,
        "discount_year1": model.discount_year1,
        "total_pv": round(total_pv, 2),
        "npv": round(npv, 2),
        "sroi_ratio": round(sroi_ratio, 4),
        "net_sroi_ratio": round(net_sroi_ratio, 4),
        "payback_year": payback_year,
        "annual_undiscounted": [round(x, 2) for x in annual_undiscounted],
        "annual_pv": [round(x, 2) for x in annual_pv],
        "outcomes": outcome_rows,
    }
    res["audit_warnings"] = audit_model(model, res)
    return res


def run_sensitivity_scenarios(
    model: SROIModel,
    dw_shift: float = 0.15,
    att_shift: float = 0.15,
    dropoff_shift: float = 0.10,
    proxy_factor_low: float = 0.85,
    proxy_factor_high: float = 1.15,
    opt_reduction: float = 0.10,
) -> Dict[str, Any]:
    """Compute Conservative / Base / Optimistic sensitivity scenarios."""

    def _clone_outcomes(
        dw_delta: float,
        att_delta: float,
        drop_delta: float,
        proxy_mult: float,
    ) -> List[OutcomeItem]:
        cloned: List[OutcomeItem] = []
        for o in model.outcomes:
            p_mult = 1.0 if (o.is_negative or o.proxy_value < 0) else proxy_mult
            cloned.append(
                OutcomeItem(
                    name=o.name,
                    stakeholder=o.stakeholder,
                    instrument=o.instrument,
                    quantity=o.quantity,
                    proxy_value=o.proxy_value * p_mult,
                    deadweight=min(0.95, max(0.0, o.deadweight + dw_delta)),
                    attribution=min(0.95, max(0.0, o.attribution + att_delta)),
                    displacement=o.displacement,
                    drop_off=min(0.95, max(0.0, o.drop_off + drop_delta)),
                    horizon_years=o.horizon_years,
                    is_negative=o.is_negative,
                )
            )
        return cloned

    base_res = compute_sroi(model)

    cons_model = SROIModel(
        name=f"{model.name} (Conservative)",
        currency=model.currency,
        total_inputs=model.total_inputs,
        outcomes=_clone_outcomes(dw_shift, att_shift, dropoff_shift, proxy_factor_low),
        horizon_years=model.horizon_years,
        discount_rate=model.discount_rate,
        retention_mode=model.retention_mode,
        discount_year1=model.discount_year1,
        wellby_utility_rate=model.wellby_utility_rate,
        is_nominal_cashflow=model.is_nominal_cashflow,
        negative_outcomes_checked=model.negative_outcomes_checked,
        tier=model.tier,
    )
    cons_res = compute_sroi(cons_model)

    opt_model = SROIModel(
        name=f"{model.name} (Optimistic)",
        currency=model.currency,
        total_inputs=model.total_inputs,
        outcomes=_clone_outcomes(-opt_reduction, -opt_reduction, -opt_reduction, proxy_factor_high),
        horizon_years=model.horizon_years,
        discount_rate=model.discount_rate,
        retention_mode=model.retention_mode,
        discount_year1=model.discount_year1,
        wellby_utility_rate=model.wellby_utility_rate,
        is_nominal_cashflow=model.is_nominal_cashflow,
        negative_outcomes_checked=model.negative_outcomes_checked,
        tier=model.tier,
    )
    opt_res = compute_sroi(opt_model)

    return {
        "conservative": cons_res,
        "base": base_res,
        "optimistic": opt_res,
    }


def tier2_maturity_score(
    evidence_strength: float,
    implementation_readiness: float,
    adoption_potential: float,
) -> Dict[str, Any]:
    """Compute Tier-2 Outcome Maturity Score (0-100) for basic science / humanities pilots."""
    for val, label in [
        (evidence_strength, "evidence_strength"),
        (implementation_readiness, "implementation_readiness"),
        (adoption_potential, "adoption_potential"),
    ]:
        if val < 0 or val > 100:
            raise ValueError(f"{label} must be between 0 and 100")
    score = round((evidence_strength + implementation_readiness + adoption_potential) / 3.0, 1)
    band = "Rendah / Early" if score < 45 else ("Sedang / Developing" if score < 75 else "Tinggi / Ready")
    return {
        "maturity_score": score,
        "band": band,
        "dimensions": {
            "evidence_strength": evidence_strength,
            "implementation_readiness": implementation_readiness,
            "adoption_potential": adoption_potential,
        },
    }


def generate_grant_matrix(pillar: str = "clinical", lang: str = "en") -> str:
    """Generate a ready-to-paste SROI-Ready Grant Proposal Matrix + 3 endline survey items."""
    p = pillar.lower().strip()
    templates = {
        "clinical": ("8-week group CBT / mindfulness", "Clients + Family", "Reduced anxiety/depression", "PHQ-9, GAD-7, SWEMWBS", "Permenkes 3/2023 RSUD tariff / avoided sessions", "Waitlist control (DW) + endline item (ATT)", "3 yrs; 25-30% drop-off"),
        "io": ("Burnout prevention & workflow coaching", "Employees + Hospital/Org", "Reduced burnout & presenteeism", "MBI + iPCQ (4-wk recall)", "BPS Sakernas wage * recovered productive hours", "Comparison unit (DW) + org support item (ATT)", "3 yrs; 25% drop-off"),
        "educational": ("Positive school climate / mentoring", "Students + Teachers", "Improved safety climate & efficacy", "School climate scale / CAAASI-Dem", "Avoided remedial tutoring / training equivalent", "Baseline cohort (DW) + attribution item (ATT)", "3 yrs; 20% drop-off"),
        "community": ("Community social prescribing / archive", "Older adults / Community", "Reduced loneliness & social cohesion", "UCLA Loneliness / DJGLS / SPTK", "Equivalent social group fee / PPP-WELLBY", "Comparison group (DW) + partner co-fund log (ATT)", "3 yrs; 25% drop-off (or Tier-2 Maturity)"),
    }
    row = templates.get(p, templates["clinical"])
    if lang.lower() == "id":
        return "\n".join([
            f"### Matriks Proposal Siap-SROI (Pilar: {p.title()})",
            "",
            "| Aktivitas & Output | Pemangku Kepentingan | Outcome (Perubahan Material) | Instrumen | Proksi Finansial Lokal | Rencana Kontrafaktual (DW & ATT) | Horison & Drop-off |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
            f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} | {row[5]} | {row[6]} |",
            "",
            "**3 Pertanyaan Kontrafaktual Kuesioner Akhir:**",
            "1. *Deadweight:* Jika program ini tidak ada, seberapa besar kemungkinan Anda tetap mencapai perbaikan yang sama? (0%, 25%, 50%, 75%, 100%).",
            "2. *Attribution:* Seberapa besar perubahan ini berasal dari program kami dibanding dukungan lain (keluarga, obat, program lain)? (100%, 75%, 50%, 25%).",
            "3. *Dampak Negatif:* Apakah program ini menimbulkan stres tak terduga, kehilangan waktu/pendapatan, atau gesekan?",
        ])
    return "\n".join([
        f"### SROI-Ready Grant Proposal Matrix (Pillar: {p.title()})",
        "",
        "| Activity & Output | Stakeholder | Outcome (Material Change) | Instrument | Local Financial Proxy | Counterfactual Plan (DW & ATT) | Horizon & Drop-off |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} | {row[5]} | {row[6]} |",
        "",
        "**3 Endline Survey Counterfactual Items:**",
        "1. *Deadweight:* If this program had not existed, how likely is it you would have achieved this same improvement anyway? (0%, 25%, 50%, 75%, 100%).",
        "2. *Attribution:* How much of this change came from our program versus other support (family, medication, other programs)? (100%, 75%, 50%, 25%).",
        "3. *Negative Outcomes:* Did participating cause any unexpected stress, lost time/income, or friction?",
    ])


def recommend_design(
    outcome_type: str,
    study_design: str,
    co_interventions: str = "moderate",
    currency: str = "IDR",
    horizon_years: int = 3,
) -> Dict[str, Any]:
    """Recommend financial proxy source, DW, ATT, drop-off, and discount rate for any study."""
    proxy_map = {
        "clinical_symptom": {
            "proxy_family": "Healthcare Cost Savings / Market Equivalent",
            "idr_source": "Permenkes No. 3/2023 (INA-CBGs F00-F99), RSUD tariff, or SB UI No. 24/2026 (Konseling Psikolog Rp 500rb/K; Terapi Rp 2jt/peserta; Psikolog Klinis Rp 175rb/jam)",
            "intl_source": "NHS/CSRI avoided therapy sessions or HACT SVB mental health threshold",
        },
        "wellbeing_ls": {
            "proxy_family": "Wellbeing Valuation (WELLBY / SWEMWBS)",
            "idr_source": "BPS SPTK / IFLS 0-10 Life Satisfaction calibrated via PPP-WELLBY (~Rp 18.0M/WELLBY)",
            "intl_source": "HM Treasury WELLBY (£13,000 central [£10k-£16k]) or SWEMWBS 12-band lookup",
        },
        "workplace_productivity": {
            "proxy_family": "Productivity & Presenteeism (iPCQ)",
            "idr_source": "BPS Sakernas net monthly wage (~Rp 3.04M/mo) * recovered productive days/hours",
            "intl_source": "iPCQ absenteeism + presenteeism hours * gross hourly wage",
        },
        "educational_learning": {
            "proxy_family": "Educational Attainment / Avoided Tutoring",
            "idr_source": "Avoided remedial tutoring fee, school dropout prevention, or SB UI No. 24/2026 training/mentoring rate",
            "intl_source": "Avoided private tutoring cost or education attainment value proxy",
        },
        "social_community": {
            "proxy_family": "Market Replacement / Participatory Local Proxy",
            "idr_source": "Equivalent annual community/recreational group fee, local training cost, or avoided transport",
            "intl_source": "Concrete service equivalent (e.g. Singing for the Brain / day care; Bosco 2019)",
        },
        "basic_pilot": {
            "proxy_family": "Tier-2 Outcome Maturity (0-100) + Forecast SROI",
            "idr_source": "Do not force Year-1 Rupiah proxies; score Evidence/Readiness/Adoption (0-100) + 3-Yr Forecast",
            "intl_source": "Tier-2 Outcome Maturity Score + 3-Yr Forecast once validated tool is adopted",
        },
    }
    dw_map = {
        "rct_waitlist": (0.20, "Compute directly from control/waitlist recovery rate divided by treatment recovery rate."),
        "pre_post_only": (0.27, "Use published spontaneous remission benchmark (e.g. 27% mental health) or endline DW survey item."),
        "anchored_likert": (0.00, "0% DW when item explicitly asks 'as a result of this program' (Engel et al., 2026)."),
        "dormant_baseline": (0.15, "Low baseline recovery (15%) when target group/market was previously dormant."),
        "non_experimental": (0.35, "Conservative 35% DW for cross-sectional/correlational/observational surveys without a control group (or use Tier 2 Forecast if foundational)."),
    }
    att_map = {
        "standalone": (0.15, "15% ATT when intervention operates largely independently."),
        "moderate": (0.25, "25% ATT when family support, peers, or campus/village programs also contribute."),
        "heavy_co_support": (0.45, "45% ATT when participants concurrently receive medication, therapy, or partner funding."),
    }

    p_info = proxy_map.get(outcome_type, proxy_map["clinical_symptom"])
    dw_val, dw_note = dw_map.get(study_design, dw_map["pre_post_only"])
    att_val, att_note = att_map.get(co_interventions, att_map["moderate"])
    if study_design == "non_experimental" and att_val < 0.35:
        att_val = 0.35
        att_note = f"{att_note} Floored at 35% for non-experimental/cross-sectional survey design."
    r_val = 0.0 if horizon_years <= 1 else default_discount_rate(currency)
    drop_val = 0.0 if horizon_years <= 1 else (0.20 if outcome_type == "social_community" else 0.25)

    return {
        "outcome_type": outcome_type,
        "proxy_family": p_info["proxy_family"],
        "recommended_proxy_source": p_info["idr_source"] if currency.upper() == "IDR" else p_info["intl_source"],
        "deadweight": dw_val,
        "deadweight_rationale": dw_note,
        "attribution": att_val,
        "attribution_rationale": att_note,
        "drop_off": drop_val,
        "discount_rate": r_val,
        "discount_rationale": (
            "0% for <=1 year horizon"
            if horizon_years <= 1
            else f"{r_val*100:.1f}% currency-aware real SRTP ({currency.upper()})"
        ),
    }


def model_from_dict(data: Dict[str, Any]) -> SROIModel:
    outcomes = [OutcomeItem(**o) for o in data.get("outcomes", [])]
    return SROIModel(
        name=data["name"],
        currency=data.get("currency", "IDR"),
        total_inputs=float(data["total_inputs"]),
        outcomes=outcomes,
        horizon_years=int(data.get("horizon_years", 1)),
        discount_rate=float(data["discount_rate"]) if data.get("discount_rate") is not None else None,
        retention_mode=data.get("retention_mode", "multiplicative"),
        discount_year1=bool(data.get("discount_year1", True)),
        wellby_utility_rate=bool(data.get("wellby_utility_rate", False)),
        is_nominal_cashflow=bool(data.get("is_nominal_cashflow", False)),
        negative_outcomes_checked=bool(data.get("negative_outcomes_checked", False)),
        tier=int(data.get("tier", 1)),
    )


def format_markdown(sens: Dict[str, Any]) -> str:
    base = sens["base"]
    cons = sens["conservative"]
    opt = sens["optimistic"]
    cur = base["currency"]
    lines = [
        f"## SROI Calculation Report: {base['name']}",
        "",
        f"- **Currency:** `{cur}` | **Horizon:** {base['horizon_years']} yr(s) | **Discount Rate:** {base['discount_rate']*100:.2f}% | **Retention:** {base['retention_mode']}",
        f"- **Total Inputs:** {cur} {base['total_inputs']:,.2f}",
        "",
        "| Scenario | Present Value | NPV | SROI Ratio | Net SROI |",
        "| :--- | ---: | ---: | ---: | ---: |",
        f"| Conservative | {cur} {cons['total_pv']:,.2f} | {cur} {cons['npv']:,.2f} | **{cons['sroi_ratio']:.2f} : 1** | {cons['net_sroi_ratio']:.2f} : 1 |",
        f"| Base Case | {cur} {base['total_pv']:,.2f} | {cur} {base['npv']:,.2f} | **{base['sroi_ratio']:.2f} : 1** | {base['net_sroi_ratio']:.2f} : 1 |",
        f"| Optimistic | {cur} {opt['total_pv']:,.2f} | {cur} {opt['npv']:,.2f} | **{opt['sroi_ratio']:.2f} : 1** | {opt['net_sroi_ratio']:.2f} : 1 |",
        "",
        "### Outcome Breakdown (Base Case)",
        "",
        "| Outcome | Stakeholder | Gross Yr 1 | Retention | Net Yr 1 | Present Value |",
        "| :--- | :--- | ---: | ---: | ---: | ---: |",
    ]
    for o in base["outcomes"]:
        lines.append(
            f"| {o['name']} | {o['stakeholder']} | {cur} {o['gross_year1']:,.2f} | {o['retention_factor']*100:.1f}% | {cur} {o['net_year1']:,.2f} | {cur} {o['present_value']:,.2f} |"
        )
    if base.get("audit_warnings"):
        lines.extend(["", "### Q1 Methodological Audit Warnings", ""])
        for w in base["audit_warnings"]:
            lines.append(f"- **[{w['severity']}] {w['code']}:** {w['message']}")
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Deterministic SROI Calculator CLI")
    parser.add_argument("--input", "-i", help="Path to JSON model specification")
    parser.add_argument("--format", "-f", choices=["json", "markdown"], default="json", help="Output format")
    parser.add_argument("--sensitivity", action="store_true", help="Include Conservative/Base/Optimistic scenarios")
    parser.add_argument("--csv", help="Optional path to pre/post participant CSV for cohort analysis")
    parser.add_argument("--scale", default="PHQ-9", help="Scale name (built-in or custom)")
    parser.add_argument("--scale-config", help="Path to JSON ScaleSpec for custom scales/indices")
    parser.add_argument("--pre-col", default="pre_score", help="CSV pre-score column")
    parser.add_argument("--post-col", default="post_score", help="CSV post-score column")
    parser.add_argument("--group-col", help="Optional CSV group column (treatment/control)")
    parser.add_argument("--grant-matrix", action="store_true", help="Print SROI-Ready Grant Proposal Matrix")
    parser.add_argument("--pillar", default="clinical", help="Psychology pillar for grant matrix")
    parser.add_argument("--lang", default="en", choices=["en", "id"], help="Language for grant matrix")
    args = parser.parse_args(argv)

    if args.grant_matrix:
        print(generate_grant_matrix(args.pillar, args.lang))
        return 0

    if args.csv:
        if args.scale_config:
            cfg = json.load(open(args.scale_config, "r", encoding="utf-8"))
            bands = [tuple(b) for b in cfg["bands"]] if cfg.get("bands") else None
            spec = ScaleSpec(
                name=cfg["name"],
                direction=cfg.get("direction", "higher_better"),
                mode=cfg.get("mode", "mcid"),
                mcid=float(cfg.get("mcid", 0.0)),
                cutoff=float(cfg["cutoff"]) if cfg.get("cutoff") is not None else None,
                bands=bands,
            )
        else:
            key = args.scale.upper()
            if key not in BUILTIN_SCALES:
                raise SystemExit(f"Unknown built-in scale '{args.scale}'. Use --scale-config JSON for custom scales.")
            spec = BUILTIN_SCALES[key]
        cohort_res = analyze_cohort_csv(
            args.csv,
            spec,
            pre_col=args.pre_col,
            post_col=args.post_col,
            group_col=args.group_col,
        )
        print(json.dumps(cohort_res, indent=2))
        return 0

    if not args.input:
        parser.error("--input is required unless --csv or --grant-matrix is specified")

    with open(args.input, "r", encoding="utf-8") as fh:
        payload = json.load(fh)

    model = model_from_dict(payload)
    if args.format == "markdown" or args.sensitivity:
        result = run_sensitivity_scenarios(model)
    else:
        result = compute_sroi(model)

    if args.format == "markdown":
        print(format_markdown(result))
    else:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
