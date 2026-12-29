# AgentSROI: Psychology & Social Humanities SROI Engine

Deterministic Social Return on Investment (SROI) calculator, Antigravity plugin & agent skill, and bilingual (`EN` / `ID`) interactive web toolkit for Psychology and Social Humanities research.

## Quick Playbook (Did Not Attend the Talk? Start Here)

You do **not** need an economics background, Python, or a paid AI subscription to use AgentSROI. Choose the path that fits what you have:

| What You Have | Best Way to Start | Time Needed |
| :--- | :--- | :--- |
| **Just exploring or have budget + outcome numbers** | Open the **[Live Web Toolkit](https://enarhetali.github.io/agentsroi/)** -> read **Start Here** -> use **1. Calculator & Helper** (click **4-Step Proxy Helper** if unsure about `DW`, `ATT`, or Indonesian proxies). | 3 min |
| **A research report (`.pdf`, `.docx`, `.txt`) without Antigravity** | Open the **[Live Web Toolkit](https://enarhetali.github.io/agentsroi/)** -> **2. Report Reader & Cohort CSV** -> upload or paste your report -> click **Scan Report & Build Prompt** -> **Copy SROI Prompt** and paste into ChatGPT, Gemini, or Claude. | 3 min |
| **Pre/Post participant scores (`.csv`)** | Open **2. Report Reader & Cohort CSV** -> upload `pre_score,post_score` (and optional `group=treatment\|control`) -> click **Apply Cohort to Calculator**. | 2 min |
| **A full *laporan riset* or grant proposal inside Antigravity** | Install this repo as a free Antigravity plugin (`git clone` below), drop your PDF/DOCX into chat, and ask: *"Analyze this laporan riset and compute its Conservative, Base, and Optimistic SROI."* | 2 min |

### Which Tier Should You Pick? (Standard Research vs. Active Interventions)

- **Tier 1 (Multi-Year Evaluative SROI):** Use when your study runs an active intervention (therapy, training, community program, matching fund) with measurable participant change and defensible monetary proxies. Computes Year 1..N Present Value, NPV, and SROI Ratio.
- **Tier 2 (Outcome Maturity Score 0-100 + 3-Year Forecast):** Built for **standard academic research grants** (cross-sectional surveys, scale validation, foundational studies, Year-1 pilots) where outputs are knowledge or instruments rather than immediate Rupiah savings. Prevents a misleading `< 1.0:1` Year-1 ratio.

## What Is Included

1. **Antigravity Skill (`skills/agentsroi/`)**
   - Grounded in Social Value International (SVI) counterfactual principles, HM Treasury Green Book / WELLBY (2021), HACT Mental Health Social Value Calculator v1.0 (SWEMWBS 12-band lookup), and Indonesian official proxies (PMK SBM, BPS Sakernas, Permenkes No. 3/2023, BPS SPTK, SRTP 6.1%).
   - Covers Clinical Psychology (`PHQ-9`, `GAD-7`, `WHO-5`, `SWEMWBS`, `ONS-4`), Industrial/Organizational Psychology (`MBI`, `iPCQ`), Educational/Developmental Psychology, and Community/Social Humanities (Tier 1 multi-year SROI vs. Tier 2 Outcome Maturity Score 0-100 + Forecast SROI).
   - Pairs with `agentslr` for peer-reviewed literature verification and `antislop` for accessible UI and prose hygiene.

2. **Zero-Dependency Python SROI Calculator (`skills/agentsroi/scripts/sroi_calc.py`)**
   - SVI multiplicative retention (`(1 - DW)(1 - ATT)(1 - DISP)`) and additive audit mode (e.g., Engel et al., 2026 BrainTrack).
   - Currency-aware discount defaults (`6.1%` IDR SRTP, `3.5%` GBP Green Book, `5.0%` AUD PBAC, `1.5%` pure WELLBY utility).
   - Conservative / Base / Optimistic sensitivity scenarios and negative outcome deductions.
   - Extensible per-participant pre/post CSV analyzer (`--csv`, `--scale`, `--scale-config`) supporting any built-in or custom scale/index and waitlist-control Deadweight estimation.
   - Q1 methodological linter (`audit_model`) checking for double-counting (`SWEMWBS + SVB`, `WELLBY + QALY/DALY`), real-vs-nominal discounting traps, missing negative outcome checks, and Year-1 horizon bias.
   - Dynamic HM Treasury ($\eta = 1.3$) PPP-WELLBY transfer function (`wellby_ppp_transfer`) and bilingual Grant Proposal Matrix generator (`--grant-matrix`).

3. **Bilingual GitHub Pages Web Demo (`docs/index.html`)**
   - Zero-build static site ready for GitHub Pages (`Deploy from branch -> main -> /docs`).
   - Includes 8 worked empirical & mini-lab presets, Psychology Pillar empirical auto-defaults, Tier 1 / Tier 2 toggle, live Q1 Audit Checks, Pre/Post CSV & Custom Scale Analyzer, Dark/Light themes, and JSON export.

4. **Workshop & Technical Reference Notes (`01_` to `06_`)**
   - `01_Workshop_Slides_and_Notes.md`
   - `02_SROI_Psychology_Literature_Benchmarks.md`
   - `03_Methodology_Walkthrough_Psychology.md`
   - `04_Worked_SROI_Computations_All_Cases.md`
   - `05_Grant_Proposal_SROI_Matrix_Template.md`
   - `06_Indonesian_SROI_Cases_and_Official_Proxies.md`

## Quick Start

### Run the Unit Tests (13 Verified Tests)

```bash
python -m unittest discover -s skills/agentsroi/scripts -p "test_*.py" -v
```

### Run the Python CLI

```bash
# Calculate sensitivity report from a JSON model
python skills/agentsroi/scripts/sroi_calc.py --input model.json --sensitivity --format markdown

# Analyze a pre/post participant CSV with waitlist control Deadweight
python skills/agentsroi/scripts/sroi_calc.py --csv cohort.csv --scale PHQ-9 --group-col group

# Analyze any custom scale/index via JSON config
python skills/agentsroi/scripts/sroi_calc.py --csv cohort.csv --scale-config custom_scale.json --group-col group

# Generate a copy-pasteable Grant Proposal Matrix + 3 endline survey items
python skills/agentsroi/scripts/sroi_calc.py --grant-matrix --pillar clinical --lang id
```

### Install as an Antigravity Plugin (Recommended)

This repository is packaged as an Antigravity plugin (`plugin.json`, `rules/AGENTS.md`, `assets/logo.svg`, and `skills/agentsroi/`). Once installed and enabled, sharing any *laporan riset* (PDF, DOCX, or text) automatically triggers the structured SROI extraction, Tier 1 / Tier 2 routing, Indonesian official proxy mapping, and deterministic Python calculation:

- **Via Git Clone (works on Windows/macOS/Linux without `agy` CLI):**
  ```powershell
  git clone https://github.com/enarhetali/agentsroi.git "$env:USERPROFILE\.gemini\config\plugins\agentsroi"
  ```
  *(On macOS/Linux: `git clone https://github.com/enarhetali/agentsroi.git ~/.gemini/config/plugins/agentsroi`)*
- **Via Antigravity CLI (if `agy` is on your PATH):**
  ```bash
  agy plugin install https://github.com/enarhetali/agentsroi
  ```

### Publish the Interactive Demo on GitHub Pages

1. Push this repository to GitHub.
2. Open **Settings > Pages**.
3. Under **Build and deployment**, select **Deploy from a branch**, branch `main`, folder `/docs`, and click **Save**.
