#!/usr/bin/env python3
"""Unit tests verifying deterministic SROI calculations, extensible custom scales,
Q1 methodological linting, dynamic PPP-WELLBY calibration, and grant matrix output.
"""

import os
import tempfile
import unittest
from sroi_calc import (
    BUILTIN_SCALES,
    OutcomeItem,
    SROIModel,
    ScaleSpec,
    analyze_cohort_csv,
    audit_model,
    compensating_surplus,
    compute_sroi,
    default_discount_rate,
    generate_grant_matrix,
    get_pillar_defaults,
    get_ui_proxy,
    ipcq_presenteeism_cost,
    likert_slope_rescale,
    recommend_design,
    run_sensitivity_scenarios,
    swemwbs_lookup_gbp,
    tier2_maturity_score,
    wellby_ppp_transfer,
)


class TestWorkedCases(unittest.TestCase):
    def test_soel_2026_green_book_and_bi_rate(self):
        """Verify SOEL 2026 (Werianggi-Werabur) exact 3-year PV and ratios."""
        outcomes = [
            OutcomeItem(
                name="Human Capital (16 operators)",
                quantity=16,
                proxy_value=3_000_000,
                deadweight=0.15,
                attribution=0.25,
                displacement=0.0,
                drop_off=0.25,
            ),
            OutcomeItem(
                name="Organizational & Resilience Capital (13 units)",
                quantity=13,
                proxy_value=3_600_000,
                deadweight=0.15,
                attribution=0.25,
                displacement=0.0,
                drop_off=0.25,
            ),
            OutcomeItem(
                name="Institutional Market Capital (10 vendors)",
                quantity=10,
                proxy_value=4_800_000,
                deadweight=0.15,
                attribution=0.25,
                displacement=0.0,
                drop_off=0.25,
            ),
        ]
        m_35 = SROIModel(
            name="SOEL 2026",
            currency="IDR",
            total_inputs=120_000_000,
            outcomes=outcomes,
            horizon_years=3,
            discount_rate=0.035,
            discount_year1=True,
        )
        res_35 = compute_sroi(m_35)
        self.assertAlmostEqual(res_35["total_pv"], 197_879_081.0, delta=2.0)
        self.assertAlmostEqual(res_35["sroi_ratio"], 1.65, places=2)

        m_60 = SROIModel(
            name="SOEL 2026 (BI 6%)",
            currency="IDR",
            total_inputs=120_000_000,
            outcomes=outcomes,
            horizon_years=3,
            discount_rate=0.060,
            discount_year1=True,
        )
        res_60 = compute_sroi(m_60)
        self.assertAlmostEqual(res_60["total_pv"], 189_642_237.0, delta=2.0)
        self.assertAlmostEqual(res_60["sroi_ratio"], 1.58, places=2)

    def test_braintrack_engel_2026_additive_hybrid(self):
        """Verify Engel et al. (2026) BrainTrack App 5-year hybrid additive model."""
        outcomes = [
            OutcomeItem("CAAASI-Dem", 4712, 228, deadweight=0.0, attribution=0.1446, displacement=0.0093, drop_off=0.20),
            OutcomeItem("DKAS", 5244, 199, deadweight=0.0, attribution=0.1446, displacement=0.0093, drop_off=0.20),
            OutcomeItem("DePSS", 4149, 13, deadweight=0.0, attribution=0.1446, displacement=0.0093, drop_off=0.20),
            OutcomeItem("MCLHB-DRR", 5393, 252, deadweight=0.0, attribution=0.1446, displacement=0.0093, drop_off=0.20),
            OutcomeItem("Help-seeking", 2184, 25, deadweight=0.0, attribution=0.1446, displacement=0.0093, drop_off=0.20),
        ]
        m = SROIModel(
            name="BrainTrack App",
            currency="AUD",
            total_inputs=1_872_488,
            outcomes=outcomes,
            horizon_years=5,
            discount_rate=0.05,
            retention_mode="additive",
            discount_year1=False,
        )
        res = compute_sroi(m)
        self.assertAlmostEqual(res["sroi_ratio"], 5.07, delta=0.02)

    def test_nhs_mindfulness_friend_2026_svb(self):
        """Verify Friend et al. (2026) NHS Mindfulness HACT SVB base."""
        outcomes = [
            OutcomeItem("Depression/anxiety relief", 9, 36766, deadweight=0.27, attribution=0.25, displacement=0.05),
            OutcomeItem("High confidence", 4, 13080, deadweight=0.27, attribution=0.25, displacement=0.05),
            OutcomeItem("Control over life", 4, 12470, deadweight=0.27, attribution=0.25, displacement=0.05),
            OutcomeItem("CSRI NHS visit savings", 1, 367.0, deadweight=0.0, attribution=0.0, displacement=0.0),
            OutcomeItem("iPCQ productivity gain", 1, 3084.93, deadweight=0.0, attribution=0.0, displacement=0.0),
        ]
        m = SROIModel(
            name="NHS Mindfulness SVB",
            currency="GBP",
            total_inputs=18081.60,
            outcomes=outcomes,
            horizon_years=1,
            discount_rate=0.0,
        )
        res = compute_sroi(m)
        self.assertAlmostEqual(res["sroi_ratio"], 12.65, places=2)

    def test_bosco_schneider_negative_outcome(self):
        """Verify negative outcomes reduce total PV properly."""
        outcomes = [
            OutcomeItem("Resident wellbeing", 100, 1000, deadweight=0.17, attribution=0.19),
            OutcomeItem("Artist loss of control", 6, -160, deadweight=0.10, attribution=0.10, is_negative=True),
        ]
        m = SROIModel("Imagine Arts", "GBP", 50_000, outcomes, horizon_years=1, discount_rate=0.0)
        res = compute_sroi(m)
        self.assertEqual(res["outcomes"][1]["net_year1"], -777.6)

    def test_currency_defaults_and_helpers(self):
        self.assertAlmostEqual(default_discount_rate("IDR"), 0.061)
        self.assertAlmostEqual(default_discount_rate("GBP"), 0.035)
        self.assertAlmostEqual(default_discount_rate("IDR", wellby_utility=True), 0.015)
        self.assertEqual(swemwbs_lookup_gbp(20), 17561.0)
        self.assertAlmostEqual(likert_slope_rescale(1.25, 7, 11), 1.9642857, places=4)
        self.assertGreater(compensating_surplus(30673, 1.0, 1.96), 12000)
        self.assertAlmostEqual(ipcq_presenteeism_cost(10, 8.0, 8.0, 50_000), 800_000.0)
        mat = tier2_maturity_score(60, 55, 62)
        self.assertEqual(mat["maturity_score"], 59.0)
        self.assertEqual(mat["band"], "Sedang / Developing")

    def test_sensitivity_ordering(self):
        m = SROIModel(
            name="Test Sensitivity",
            currency="IDR",
            total_inputs=35_000_000,
            outcomes=[OutcomeItem("Burnout recovery", 28, 1_800_000, deadweight=0.20, attribution=0.25, drop_off=0.25)],
            horizon_years=3,
        )
        sens = run_sensitivity_scenarios(m)
        self.assertLess(sens["conservative"]["sroi_ratio"], sens["base"]["sroi_ratio"])
        self.assertGreater(sens["optimistic"]["sroi_ratio"], sens["base"]["sroi_ratio"])

    def test_pillar_defaults(self):
        clin = get_pillar_defaults("clinical")
        self.assertEqual(clin["deadweight"], 0.27)
        io = get_pillar_defaults("io")
        self.assertIn("MBI", io["instruments"])

    def test_wellby_ppp_transfer(self):
        # Default Indonesia calibration should land near ~Rp 12.7M - 22M depending on PPP/GDP input
        idr_val = wellby_ppp_transfer(
            wtp_base=13000.0,
            ppp_target=6700.0,
            deflator_base=1.0,
            gdp_cap_target=14650.0,
            gdp_cap_base=49500.0,
            eta=1.3,
        )
        self.assertGreater(idr_val, 15_000_000)
        self.assertLess(idr_val, 22_000_000)

    def test_audit_model_linter(self):
        # Trigger double-counting, real-vs-nominal, missing negative check, and Year-1 horizon bias
        m = SROIModel(
            name="Risky Study",
            currency="GBP",
            total_inputs=50_000,
            outcomes=[
                OutcomeItem("Mental wellbeing", 10, 1000, instrument="SWEMWBS"),
                OutcomeItem("Depression relief", 5, 1000, instrument="HACT SVB"),
            ],
            horizon_years=1,
            discount_rate=0.035,
            is_nominal_cashflow=True,
            negative_outcomes_checked=False,
            tier=1,
        )
        res = compute_sroi(m)
        codes = {w["code"] for w in res["audit_warnings"]}
        self.assertIn("DOUBLE_COUNT_SWEMWBS_SVB", codes)
        self.assertIn("REAL_VS_NOMINAL_TRAP", codes)
        self.assertIn("MISSING_NEGATIVE_CHECK", codes)
        self.assertIn("YEAR1_HORIZON_BIAS", codes)

    def test_csv_cohort_builtin_and_custom_scale(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8", newline="") as tf:
            tf.write("id,group,pre_score,post_score\n")
            tf.write("1,treatment,16,9\n")   # improved (-7 >= 5)
            tf.write("2,treatment,14,8\n")   # improved (-6 >= 5)
            tf.write("3,treatment,12,11\n")  # not improved
            tf.write("4,treatment,18,10\n")  # improved (-8 >= 5)
            tf.write("5,control,15,9\n")     # improved (-6 >= 5)
            tf.write("6,control,14,13\n")    # not improved
            tf.write("7,control,16,15\n")    # not improved
            tf.write("8,control,13,12\n")    # not improved
            csv_path = tf.name

        try:
            # Built-in PHQ-9 with waitlist control deadweight estimation
            phq = analyze_cohort_csv(csv_path, BUILTIN_SCALES["PHQ-9"], group_col="group")
            self.assertEqual(phq["n_treatment"], 4)
            self.assertEqual(phq["n_improved"], 3)
            self.assertAlmostEqual(phq["treatment_improvement_rate"], 0.75)
            self.assertAlmostEqual(phq["control_improvement_rate"], 0.25)
            self.assertAlmostEqual(phq["estimated_deadweight"], 1 / 3, places=3)

            # Custom arbitrary index (e.g., local Resilience Index 0-20 with custom bands)
            custom_spec = ScaleSpec(
                name="Local-Resilience-Index",
                direction="higher_better",
                mode="lookup_bands",
                bands=[(0, 10, 1_000_000), (11, 15, 2_500_000), (16, 20, 4_000_000)],
            )
            custom_res = analyze_cohort_csv(csv_path, custom_spec, group_col="group")
            self.assertEqual(custom_res["scale"], "Local-Resilience-Index")
            self.assertIn("gross_value_treatment", custom_res)
        finally:
            os.remove(csv_path)

    def test_generate_grant_matrix_bilingual(self):
        en_md = generate_grant_matrix("io", "en")
        id_md = generate_grant_matrix("clinical", "id")
        self.assertIn("BPS Sakernas", en_md)
        self.assertIn("Matriks Proposal Siap-SROI", id_md)
        self.assertIn("Permenkes 3/2023", id_md)

    def test_recommend_design_helper(self):
        rec = recommend_design("workplace_productivity", "pre_post_only", "heavy_co_support", "IDR", 3)
        self.assertIn("BPS Sakernas", rec["recommended_proxy_source"])
        self.assertEqual(rec["deadweight"], 0.27)
        self.assertEqual(rec["attribution"], 0.45)
        self.assertAlmostEqual(rec["discount_rate"], 0.061)

        non_exp = recommend_design("wellbeing_ls", "non_experimental", "moderate", "IDR", 3)
        self.assertEqual(non_exp["deadweight"], 0.35)
        self.assertEqual(non_exp["attribution"], 0.35)

    def test_sb_ui_2026_proxies(self):
        c = get_ui_proxy("konselor_psikolog_klinis_jam")
        self.assertEqual(c["amount_idr"], 175_000)
        p = get_ui_proxy("ketua_peneliti_pengabdi_bulan")
        self.assertEqual(p["amount_idr"], 3_600_000)


if __name__ == "__main__":
    unittest.main()
