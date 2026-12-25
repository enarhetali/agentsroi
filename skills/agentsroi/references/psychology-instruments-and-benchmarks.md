# Psychology Instruments, Econometric Equations & International Benchmarks

Grounded in `02_SROI_Psychology_Literature_Benchmarks.md`, `03_Methodology_Walkthrough_Psychology.md`, and `04_Worked_SROI_Computations_All_Cases.md`.

## 1. SWEMWBS 12-Band Lookup (HACT Mental Health Calculator v1.0)
Calculate per individual $i$: $\Delta V_i = [V(\text{Post}_i) - V(\text{Pre}_i)] \times (1 - 0.27\text{ DW})$, preserving negative shifts:
- `7–14: £0` | `15–16: £9,639` | `17–18: £12,255` | `19–20: £17,561` | `21–22: £21,049` | `23–24: £22,944`
- `25–26: £24,225` | `27–28: £24,877` | `29–30: £25,480` | `31–32: £25,856` | `33–34: £26,175` | `35: £26,793`

## 2. WELLBY & Cross-Scale Equations (HM Treasury, 2021; Frijters et al., 2024)
- **Central WELLBY (2019 GBP):** `£13,000` (Lower QALY pivot `£10,000`; Upper income-MRS `£16,000`).
- **Cross-Scale Likert Rescaling ($k$ levels to $l=11$):** $\beta_l = \beta_k \cdot (l / k)$.
- **Compensating Surplus (Non-marginal $|\Delta LS| > 0.5$):** $CS = M [1 - \exp(-\Delta LS / \beta_Y)]$.
- **PPP Income-Elasticity Transfer ($\eta = 1.3$):** $\text{WTP}_t = \text{WTP}_{\text{base}} \cdot (\text{PPP}_t / \text{Deflator}_{\text{base}}) \cdot (\text{Real GDP/cap}_t / \text{Real GDP/cap}_{\text{base}})^{1.3}$.

## 3. International Empirical Benchmarks (Full-Text Audited)
1. **Friend et al. (2026, *Behavioral Sciences* — NHS Staff Mindfulness, $N=39$):**
   - Inputs: £18,081.60 base (£463.63/resp) / £33,889.00 with NHS overheads (£868.95/resp).
   - SWEMWBS (27% DW): **£4.27 : £1** base / **£2.35 : £1** overhead.
   - HACT SVB (52.01% retention): **£12.65 : £1** base / **£6.82 : £1** overhead.
2. **Engel et al. (2026, *Dementia* — BrainTrack App, $N=2,339 \to 17,370$ users, 5-yr hybrid):**
   - Proportional Likert mapping (`0/25/50/75%`), additive counterfactuals (`DW 0%`, `DISP 0.93%`, `ATT 14.46%`), Drop-off 20%, $r = 5.0\%$.
   - Year 1: **1.77 : 1** | 5-Yr Base: **5.07 : 1** (Worst **0.86 : 1** to Best **23.74 : 1**).
3. **Makanjuola et al. (2023, *IJERPH* — Green Social Prescribing, $N=52$):**
   - Inputs: £706/person (17% overhead + 5-yr amortization). Multiplicative retention `0.2243` (`DW 49%`, `ATT 47%`, `DISP 17%`).
   - SVB Conservative: **£4.37 : £1** | SVB Base: **£4.90 : £1** | SWEMWBS: **£5.36 : £1**.
4. **Bosco & Schneider (2019, *Maturitas* — Imagine Arts in 17 Care Homes, $N=267$):**
   - Inputs: £240,567 (cash + in-kind), 4-yr horizon, $r = 3.5\%$. Negative artist outcome `-£777.60`.
   - Core Beneficiaries: **£1.07 : £1** | All Stakeholders: **£1.20 : £1** (12 sensitivity scenarios: **1.02–1.19 : 1**).
5. **Barcelona Loneliness RCT (`PMC13244874`, *Frontiers in Public Health*, 2026 — `10.3389/fpubh.2026.1774155`):**
   - *Friends in Nature* vs. Usual Care RCT using **DJGLS** (De Jong-Gierveld Loneliness Scale), **EQ-5D-5L**, and **ICECAP-A**.
   - **SROI Ratio:** **EUR 1.48 : 1** (sensitivity range **EUR 0.83 to 13.18 : 1**; NPV **EUR 8,585** vs **EUR 8,496** UC).
6. **UK Dru Yoga Wellbeing (`PMC13789719`, *Frontiers in Public Health*, 2026 — `10.3389/fpubh.2026.1972650`):**
   - Mild-to-moderate mental health (`n=59` baseline, `n=41` complete cases), **SWEMWBS** (HACT) + **ONS-4 Life Satisfaction** (**WELLBY**), participant-reported DW/ATT/DISP/Drop-off.
   - **SROI Ratio:** **£3.15 : £1** (SWEMWBS) and **£4.79 : £1** (WELLBY).

## 4. Empirical Counterfactual Defaults by Psychology Pillar (`get_pillar_defaults`)
- **Clinical (`PHQ-9`, `GAD-7`, `WHO-5`, `SWEMWBS`):** `DW 27%`, `ATT 25%`, `DISP 5%`, `Drop-off 25%/yr`.
- **I/O (`MBI`, `iPCQ`, Turnover):** `DW 15%`, `ATT 25%`, `DISP 5%`, `Drop-off 25%/yr`.
- **Educational & Developmental (`School Climate`, `CAAASI-Dem`):** `DW 15%` (`0%` if attribution-anchored Likert), `ATT 20%`, `DISP 1%`, `Drop-off 20%/yr`.
- **Community & Social (`UCLA Loneliness`, `DJGLS`, `SPTK 0–10`):** `DW 20%`, `ATT 25%`, `DISP 0%`, `Drop-off 25%/yr`.
