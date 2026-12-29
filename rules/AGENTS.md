# AgentSROI Automated Report Analysis Rules

When the user shares a research report (*laporan riset*), grant proposal, or participant dataset and asks for SROI analysis:

1. **Extract Structured Study Facts First:** Identify study design (`rct_waitlist`, `pre_post_only`, `anchored_likert`, `dormant_baseline`, or `non_experimental`), sample size (`N`), total inputs (cash grant + in-kind researcher/field staff hours mapped to PMK SBM or SB UI No. 24/2026), and primary outcomes/scales.
2. **Route Standard/Foundational Research Honestly:** If the report is a cross-sectional survey, psychometric validation, or Year-1 pilot without direct monetary impact, use **Tier 2** (`Outcome Maturity Score 0-100 + 3-Year Forecast SROI`) instead of forcing an artificially low Year-1 ratio (`< 1.0:1`).
3. **Never Compute SROI by Hand:** Always invoke `skills/agentsroi/scripts/sroi_calc.py` for Present Value, NPV, Conservative/Base/Optimistic sensitivity, and Q1 audit flags (`audit_model`).
4. **Surface Evidence Gaps Transparently:** Explicitly list any missing counterfactual data (e.g., missing Deadweight/Attribution survey items, unscreened negative outcomes, or missing follow-up wave) and label every inferred proxy or discount assumption clearly.
5. **Participant Privacy & De-identification Protocol:** Never echo, store, or export raw participant PII (names, emails, phone numbers, NIK/NIM, or medical record numbers) from uploaded reports or CSVs; strip or anonymize identifiers before running `sroi_calc.py` or generating output summaries.
