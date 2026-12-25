---
name: agentsroi
description: "Social Return on Investment (SROI) engine for Psychology & Social Humanities research (English & Bahasa Indonesia). Supports clinical/psychometric scales (PHQ-9, GAD-7, WHO-5, SWEMWBS, ONS-4 WELLBY), educational/developmental, I/O burnout/turnover (MBI, iPCQ), and community/social interventions. Enforces SVI counterfactual math (Deadweight, Attribution, Displacement, Drop-off, NPV discounting), Conservative/Base/Optimistic sensitivity analysis, Indonesian official proxies (PMK SBM, BPS Sakernas, Permenkes 3/2023, SRTP 6.1%), Tier-1 vs Tier-2 university standards, deterministic Python calculation, `agentslr` literature verification, and `antislop` UI/copy hygiene."
license: MIT
---

# agentsroi: Psychology & Social Humanities SROI Engine

## 1. Core Mandate
1. **Never compute SROI math mentally.** Always build a JSON model and run `python scripts/sroi_calc.py --input <model.json> --sensitivity --format markdown` (located alongside this `SKILL.md`) so every ratio, NPV, and sensitivity bound is deterministic and reproducible.
2. **Never invent proxies or effect sizes.** Use verified proxies from `references/indonesian-official-proxies.md`, `references/psychology-instruments-and-benchmarks.md`, or user-supplied empirical data. If a study needs new peer-reviewed psychology benchmarks or proxy citations, chain to **`agentslr`** (Stage 1–4 PRISMA + ARIS 3-layer verification) before assigning numbers.
3. **Never ship AI-slop in SROI reports or web views.** When generating HTML dashboards, proposal matrices, or prose summaries, apply **`antislop`** (`antislop-ui`, `antislop-copywriting`, `antislop-human`, `antislop-layoutmobile`): no em dashes (`—`), no fabricated statistics, WCAG AA contrast, and working interactive controls.

---

## 2. Psychology Research Coverage Across Tiers & Pillars

### Pillar A: Clinical Psychology & Psychometrics
- **Instruments:** PHQ-9, GAD-7, WHO-5, SWEMWBS (7–35), ONS-4 Life Satisfaction (0–10).
- **Valuation Rules:**
  - *SWEMWBS:* Use HACT Mental Health Social Value Calculator v1.0 12-band individual lookup (`swemwbs_cohort_net_gbp` in `scripts/sroi_calc.py`), net of `27%` health deadweight, **preserving negative score shifts**.
  - *WELLBY (0–10 LS):* UK central `£13,000` (`[£10k–£16k]`). For Indonesia, **never** multiply by spot FX; use PPP + income-elasticity ($\eta = 1.3$) calibrated to **~Rp 18.0M / WELLBY** (range Rp 13.9M–22.2M).
  - *Clinical Cost Savings:* Indonesian JKN INA-CBGs (`Permenkes No. 3/2023`, ICD-10 `F00–F99`) or RSUD Psychology Polyclinic tariffs.
  - *Anti-Double-Counting:* Never sum SWEMWBS with HACT SVB, and never sum WELLBYs on top of QALYs/DALYs.

### Pillar B: Educational & Developmental Psychology
- **Instruments:** School climate / safety scales, academic self-efficacy, CAAASI-Dem / literacy scales, proportional Likert mapping (`0% / 25% / 50% / 75%` attributed to intervention).
- **Benchmarks:** Ketapang Leadership (`5.62 : 1` at `6.0%` BI-rate, Setio et al., 2026); Cipinang Marginalized Youth Tutoring (Face-to-face `10.80 : 1` vs Online `5.26 : 1`, Nelson, 2025).

### Pillar C: Industrial / Organizational (I/O) Psychology
- **Instruments:** Maslach Burnout Inventory (MBI), iPCQ (Absenteeism & Presenteeism), turnover intention.
- **Formulas:**
  - `Presenteeism Cost = Days_impaired * (1 - Efficiency_0_10 / 10) * Hours/day * Hourly_wage` (`ipcq_presenteeism_cost`).
  - Wage baseline in Indonesia: **BPS Sakernas** (~Rp 3.04M/month national average, or provincial/education-specific).
  - Note: Non-pecuniary job wellbeing (`+0.46 LS`) *may* be summed with productivity gains because LS regressions control for income.

### Pillar D: Community, Social Psychology & Humanities (Two-Tier University Standard)
- **Tier 1 (Applied / Multi-Year Pengabdian & Clinical):** Report a **3-Year SROI Ratio Range** (Conservative–Base–Optimistic) with explicit Deadweight, Attribution, Displacement, and Drop-off. Example: SOEL 2026 Papua Barat (Year 1 `0.76 : 1` -> 3-Year `1.58 : 1` at 6.0% BI-rate / `1.65 : 1` at 3.5%).
- **Tier 2 (Year-1 Pilots, Basic Psychometrics, & Humanities):** Do **not** force a `>= 1.0` Year-1 ratio (avoids proxy inflation). Report an **Outcome Maturity Score (0–100)** across evidence strength, implementation readiness, and adoption potential (`tier2_maturity_score`), paired with a **3-Year Forecast SROI** path.

---

## 3. SVI Counterfactual & Discounting Protocol

1. **Retention Formula:**
   - Default (SVI / HACT Multiplicative): `Retention = (1 - DW) * (1 - ATT) * (1 - DISP)`
   - Audit Mode (Additive, e.g., Engel et al. 2026 BrainTrack): `Retention = max(0, 1 - DW - ATT - DISP)`
2. **Negative Outcomes:** Always ask about unintended stress, stigma, or lost time/income (`05_Grant_Proposal_SROI_Matrix_Template.md`) and deduct them (`is_negative: true`, e.g., Bosco & Schneider 2019 artist distress `-£777.60`).
3. **Currency-Aware Discount Rates:**
   - `IDR`: **6.1%** (Indonesia SRTP, ADB/Kemenkeu/SII 2026) — preferred over short-term BI-Rate (`6.0%`).
   - `GBP`: **3.5%** (UK Green Book real SRTP).
   - `AUD`: **5.0%** (Australian PBAC).
   - Pure WELLBY utility discount ($\rho$): **1.5%**.
   - *Real-vs-Nominal Check (Pathak & Dattani, 2014):* Never apply a real `3.5%` rate to nominal cash flows inflated by CPI.
4. **Sensitivity Analysis:** Always run `run_sensitivity_scenarios` (Conservative / Base / Optimistic) and report the range, never a single point estimate.

---

## 4. Workflow Execution Steps & Extensible Scale/Data CLI
1. **Scope & Tier Check:** Identify Psychology pillar, Tier 1 (Evaluative/Multi-year) vs Tier 2 (Forecast + Maturity Score), currency, and stakeholders.
2. **Literature & Proxy Verification:** Match instruments and proxies from `references/`. If external peer-reviewed evidence is needed, invoke `agentslr`.
3. **Optional Per-Participant CSV Analysis (Any Built-In or Custom Scale/Index):**
   - Built-in scales (`SWEMWBS`, `PHQ-9`, `GAD-7`, `WHO-5`, `MBI-EE`, `UCLA-LONELINESS`, `ONS-4`, `SPTK`):
     ```bash
     python "<skill_dir>/scripts/sroi_calc.py" --csv cohort.csv --scale PHQ-9 --group-col group
     ```
   - Custom / new variant scale or index (any `direction`: `higher_better`/`lower_better`, any `mode`: `mcid`, `cutoff`, `lookup_bands`, or `continuous_delta`):
     ```bash
     python "<skill_dir>/scripts/sroi_calc.py" --csv cohort.csv --scale-config custom_scale.json --pre-col t1 --post-col t2 --group-col arm
     ```
   - When `--group-col` is supplied, the calculator automatically estimates waitlist/control-group **Deadweight**.
4. **JSON Model, Q1 Linter & Deterministic Run:** Write model JSON and execute:
   ```bash
   python "<skill_dir>/scripts/sroi_calc.py" --input model.json --sensitivity --format markdown
   ```
   - Automatically runs `audit_model` to flag double-counting (`SWEMWBS + SVB`, `WELLBY + QALY/DALY`), Pathak & Dattani's real-vs-nominal discount trap, missing negative outcome checks, and Year-1 horizon bias.
   - Use `wellby_ppp_transfer(...)` in `scripts/sroi_calc.py` for dynamic HM Treasury ($\eta = 1.3$) cross-country WELLBY calibration.
5. **Report & Grant Matrix Generator:** Present the Conservative–Base–Optimistic range, NPV, outcome breakdown, audit warnings, and (for proposals) generate the copy-pasteable 6-column matrix + 3 endline survey items:
   ```bash
   python "<skill_dir>/scripts/sroi_calc.py" --grant-matrix --pillar clinical --lang id
   ```
