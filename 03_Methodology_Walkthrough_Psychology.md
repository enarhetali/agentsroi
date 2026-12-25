# Technical SROI Methodology Reference for Psychology & Social Humanities

This technical guide synthesizes the full-text methodological specifications extracted from 16 peer-reviewed articles and official treasury manuals (Nicholls et al., 2012; Krlev et al., 2013; Millar & Hall, 2013; Pathak & Dattani, 2014; Banke-Thomas et al., 2015; Maier et al., 2015; Bosco & Schneider, 2019; Hutchinson et al., 2019; HM Treasury, 2021; Corvo et al., 2022; Kadel et al., 2022; Makanjuola et al., 2023; Frijters et al., 2024; Engel et al., 2026; Friend et al., 2026; Nurlaili et al., 2026; Setio et al., 2026).

---

## 1. Taxonomy & Types of SROI

### A. By Temporal Modality & Evidence Base
1. **Evaluative SROI (*Ex-post / Retrospective*, ~65–67% of studies):** Measures actual realized outcomes using longitudinal pre-post or cohort records (median horizon: 1 year 11 months in Banke-Thomas et al., 2015). Examples: Friend et al. (2026), Makanjuola et al. (2023), Nurlaili et al. (2026).
2. **Forecast SROI (*Ex-ante / Prospective*, ~30–35% of studies):** Predicts social value at proposal or design stage if intended outcomes materialize, anchored in historical benchmarks and published effect sizes (median horizon: 9 years 5 months in Banke-Thomas et al., 2015). Recommended for grant proposals and Tier-2 foundational/psychometric studies.
3. **Hybrid Evaluative–Forecast SROI (~5%+ of studies):** Uses realized empirical data for Year 1 (*evaluative*) and projects multi-year benefit decay using annual *drop-off* and discounting (*forecast*). Examples: Bosco & Schneider (2019: 12-month delivery + 4-year forecast at $r = 3.5\%$) and Engel et al. (2026: 12-month BrainTrack cohort $N=2,339$ + 5-year forecast with $20\%$ drop-off at $r = 5.0\%$).

### B. By Unit of Analysis
1. **Project / Program SROI:** Evaluates a bounded intervention; requires Activity-Based Costing (ABC) allocation of shared organizational overheads (Pathak & Dattani, 2014; Makanjuola et al., 2023 allocated 17% of organizational overhead + 5-year asset amortization).
2. **Organizational SROI:** Evaluates the entire social value footprint of an entity.
3. **Ecosystem / Value-Chain SROI:** Scales SROI across multi-agency networks as a "mediating technology" (Corvo et al., 2022), accounting for the upstream/downstream "supply chain of social action" (Pathak & Dattani, 2014).

### C. By Valuation Architecture & Hybrid Variants (Corvo et al., 2022; Krlev et al., 2013)
* **Wellbeing Valuation / WELLBY-SROI:** Monetizes subjective wellbeing via 0–10 Life Satisfaction (WELLBY), SWEMWBS 12-band lookup (HACT Mental Health Social Value Calculator v1.0), or HACT Social Value Bank (SVB v4.0).
* **Conservative Market-Replacement SROI:** Rejects high stated/wellbeing bank values and prices outcomes strictly using concrete market/service equivalents (Bosco & Schneider, 2019; Nurlaili et al., 2026).
* **Emerging Hybrids (Corvo et al., 2022, $N=284$ studies):** *HIA + SROI* (Health Impact Assessment integration), *SuROI* (Sustainable Return on Investment combining ecological LCA + social value), *Stakeholder Impact Statements* (Mook et al., 2015), *Realist/Complexity SROI*, and *Cost-Differential SROI with Control Groups* (Krlev et al., 2013).

---

## 2. Econometric & Psychometric Valuation Equations (Stage 3)

### A. WELLBY Derivation & Cross-Country PPP Transfer (HM Treasury, 2021; Frijters et al., 2024)
* **Definition:** $1.0\text{ WELLBY} = +1.0$ point on a $0\text{–}10$ evaluative life-satisfaction scale for 1 person for 1 year.
* **Lower Bound (QALY Pivot, 2019 GBP):** Full health averages $8.0$ on 0–10 LS; indifference to death ($LS_0$) is pegged at $1.0$ (HMT 2021):
  $$\text{WTP}_{\text{Low}} = \frac{\text{1 QALY Value}}{8.0 - 1.0} = \frac{£70,158}{7} = £10,023 \approx £10,000$$
* **Upper Bound (Income Marginal Rate of Substitution, Fujiwara 2021):** Using 2019 UK mean net income $M = £30,673$ and causal $\ln(\text{income})$ slope $\beta_{11} = 1.96$ (rescaled from 1–7 BHPS slope $\beta_7 = 1.25$):
  $$\text{WTP}_{\text{High}} = \frac{M}{\beta_{11}} = \frac{£30,673}{1.96} = £15,649 \approx £16,000 \implies \text{Central Value} = £13,000$$
* **Cross-Scale Likert Slope Rescaling ($k$ levels to $l = 11$ levels on 0–10 scale, HMT 2021 Annex 2):**
  $$\beta_l = \beta_k \cdot \frac{l}{k}$$
* **Non-Marginal Wellbeing Changes ($|\Delta LS| > 0.5$) — Compensating Surplus (Fujiwara 2013 / HMT 2021):**
  $$CS = M \left[1 - \exp\left(-\frac{\Delta LS}{\beta_Y}\right)\right]$$
* **Base-Year Uprating & International Income-Elasticity PPP Transfer ($\eta = 1.3$, HMT 2021 p. 57):**
  $$\text{WTP}(\text{WELLBY}_t) = \text{WTP}_{\text{base}} \cdot \frac{\text{Deflator/PPP}_t}{\text{Deflator}_{\text{base}}} \cdot \left(\frac{\text{Real GDP/cap}_t}{\text{Real GDP/cap}_{\text{base}}}\right)^{1.3}$$
  *(Never multiply £13,000 by spot market exchange rates; applying GBP-IDR PPP and real PPP GDP/capita ratio raised to $\eta = 1.3$ calibrates 1.0 WELLBY in Indonesia to approximately Rp 18.0 million/year [range Rp 13.9–22.2 million]).*

### B. SWEMWBS 12-Band Individual Lookup vs. HACT SVB Thresholds (Friend et al., 2026; Makanjuola et al., 2023)
1. **SWEMWBS (Score 7–35) + HACT Mental Health Calculator v1.0 (Trotter & Rallings Adams, 2017):**
   * Lookup bands: `7–14: £0` | `15–16: £9,639` | `17–18: £12,255` | `19–20: £17,561` | `21–22: £21,049` | `23–24: £22,944` | `25–26: £24,225` | `27–28: £24,877` | `29–30: £25,480` | `31–32: £25,856` | `33–34: £26,175` | `35: £26,793`.
   * Calculated **per individual** $i$: $\Delta V_i = [V(\text{Score}_{i,T2}) - V(\text{Score}_{i,T1})] \times (1 - 0.27\text{ DW})$, **preserving negative shifts** for participants whose scores declined.
2. **HACT Social Value Bank (SVB v4.0):** Counts participants crossing discrete thresholds (e.g., relief from depression/anxiety `£36,766`, high confidence `£13,080`, control over life `£12,470`, regular walking $\ge 60$ min/wk `£5,281`, neighbourhood belonging $\ge 10\%$ trust gain `£3,753`), then multiplies by $(1 - \text{DW})(1 - \text{ATT})(1 - \text{DISP})$.
3. **Strict Anti-Double-Counting Rules (HMT 2021; Friend et al., 2026):** Never sum SWEMWBS values with HACT SVB values, and never sum WELLBYs on top of QALYs/DALYs. Non-pecuniary employment wellbeing (`+0.46 LS`) *may* be summed with wage/productivity gains because LS regressions control for income.

### C. Scales Without Clinical Cut-Offs & Workplace Presenteeism
* **Proportional Likert-to-Quantity Mapping (Engel et al., 2026; Courtney & Powell, 2020):** Append an attribution-anchored 4-point item after psychometric scales (`Not at all = 0%`, `Slightly = 25%`, `Moderately = 50%`, `A lot = 75%`); multiply weighted mean % by active user pool to obtain `Quantity of change` (with `DW = 0%` when anchored to *"as a result of the intervention"*).
* **iPCQ Productivity Cost Formula (Friend et al., 2026):**
  $$\text{Presenteeism Cost} = \text{Days impaired} \times \left(1 - \frac{\text{Efficiency}_{0-10}}{10}\right) \times \text{Hours/day} \times \text{Hourly wage}$$

---

## 3. Counterfactual & Discounting Accounting Rules (Stages 4–5)

* **Multiplicative vs. Additive Deductions:** Standard SVI/HACT practice applies multiplicative retention $(1-\text{DW})(1-\text{ATT})(1-\text{DISP})$ (e.g., Makanjuola 2023: $0.51 \times 0.53 \times 0.83 = 0.2243$). Some studies (e.g., Engel et al., 2026) apply additive retention $(1 - \text{DW} - \text{ATT} - \text{DISP})$. Always state the exact algebraic form.
* **Discount Rate Regimes & Pathak & Dattani's (2014) Real-vs-Nominal Pitfall:**
  * **Pure WELLBY utility discount rate ($\rho$):** **1.5%** (excludes wealth growth effect $\eta \cdot g$; Frijters et al., 2024; HMT, 2021).
  * **Real financial SRTP ($r_{\text{real}}$):** **3.5%** (UK Green Book; valid *only* for constant/real-price flows or analyst-monetized *in-kind* social benefits, Maier et al., 2015). Applying 3.5% real SRTP to *nominal* cash flows when CPI = 3.5% (true nominal rate = 7.0%) overstates 10-year SROI by **15%** (£2.30 vs £2.00) and 20-year SROI by **30%** (Pathak & Dattani, 2014, Table I).
  * **National Central Bank / Health Guidelines:** **5.0%** in Australian PBAC (Engel et al., 2026); **6.0%** Bank Indonesia (BI) 2024 benchmark rate in Indonesian educational SROI (Setio et al., 2026).
