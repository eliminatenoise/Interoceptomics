"""From per-person errors to verdicts and rows (sections 6 to 12), on invented records only."""

import json
import math
import unittest
from pathlib import Path

import numpy as np

from tests_v2.invented_v2 import CELLS, record, records_32
from v2lib import constants as k
from v2lib import results
from v2lib import statistics as st

HERE = Path(__file__).resolve().parent.parent


def spread(center, n=32, seed=0, sd=0.3):
    rng = np.random.default_rng(seed)
    return list(center + rng.normal(0, sd, n))


class AssessableTests(unittest.TestCase):
    def test_rules(self):
        self.assertTrue(results.assessable(record(1, CELLS[0], 0.2, n_common=3000)))
        self.assertFalse(results.assessable(record(1, CELLS[0], 0.2, n_common=2999)))
        self.assertFalse(results.assessable(record(1, CELLS[0], 0.2, excluded="source mismatch")))
        r = record(1, CELLS[0], 0.2)
        r["E"]["C-stale"] = 0.0
        self.assertFalse(results.assessable(r))
        r = record(1, CELLS[0], 0.2)
        r["E"]["M*"] = float("nan")
        self.assertFalse(results.assessable(r))

    def test_needs_32_records(self):
        with self.assertRaises(ValueError):
            results.compute(records_32(spread(0.3))[:31], CELLS)


class VerdictTests(unittest.TestCase):
    def test_strong_effect_is_supported_and_uses_holm(self):
        recs = records_32(spread(0.35, seed=1), spread(0.7, seed=2))
        out = results.compute(recs, CELLS)
        ver = out["verdicts"]
        self.assertEqual(ver["n"], 32)
        L1 = np.array([math.log(r["E"]["R1"] / r["E"]["M*"]) for r in recs])
        L2 = np.array([math.log(r["E"]["C-stale"] / r["E"]["M*"]) for r in recs])
        self.assertAlmostEqual(ver["V1"]["HL"], st.hodges_lehmann(L1), places=12)
        p1, p2 = st.signed_rank_test(L1)["p"], st.signed_rank_test(L2)["p"]
        self.assertEqual((ver["V1"]["p_adjusted"], ver["V2"]["p_adjusted"]), st.holm(p1, p2))
        self.assertEqual(ver["V1"]["label"], "Supported")
        self.assertEqual(ver["V2"]["label"], "Supported")
        self.assertEqual(ver["V2"]["coupling_statement"], "made")

    def test_no_effect_is_inconclusive_and_v2_makes_no_statement(self):
        out = results.compute(records_32(spread(0.0, seed=3), spread(0.0, seed=4)), CELLS)
        self.assertIn(out["verdicts"]["V1"]["label"], ("Inconclusive", "Practically no change"))
        self.assertNotEqual(out["verdicts"]["V2"]["label"], "Supported")
        self.assertTrue(out["verdicts"]["V2"]["coupling_statement"].startswith("none"))

    def test_harm(self):
        out = results.compute(records_32(spread(-0.4, seed=5)), CELLS)
        self.assertEqual(out["verdicts"]["V1"]["label"], "Harmed")

    def test_floor_of_26(self):
        recs = records_32(spread(0.4, seed=6))
        for r in recs[:7]:
            r["n_common"] = 2000
        out = results.compute(recs, CELLS)
        self.assertEqual(out["assessable"], 25)
        self.assertEqual(out["verdicts"]["V1"]["label"], "Not assessable")
        self.assertEqual(out["verdicts"]["V2"]["label"], "Not assessable")
        self.assertIn("fewer than 26", out["simple_sentences"]["V1"])

    def test_two_thirds_rule(self):
        # 21 large positive values and 11 small negative ones: HL large and p small, but 21 of 32
        # positive is one short of two thirds (22); with 22 positive the label is Supported
        for positive, wanted in ((21, "Inconclusive"), (22, "Supported")):
            values = [1.0 + 0.01 * i for i in range(positive)] + [-0.01 - 0.001 * i for i in range(32 - positive)]
            out = results.compute(records_32(values, spread(0.7, seed=11)), CELLS)
            v1 = out["verdicts"]["V1"]
            self.assertEqual(v1["positive"], positive)
            self.assertGreaterEqual(v1["HL"], k.T1)
            self.assertLess(v1["p_adjusted"], 0.05)
            self.assertEqual(v1["label"], wanted)

    def test_interval_wholly_above_is_reported_apart(self):
        out = results.compute(records_32(spread(0.3, seed=7, sd=0.1)), CELLS)
        self.assertIn("interval_wholly_above_threshold", out["verdicts"]["V1"])


class RowTests(unittest.TestCase):
    def setUp(self):
        L1 = spread(0.3, seed=8)
        L1[0], L1[1], L1[2] = -0.5, -0.2, -0.05
        self.recs = records_32(L1)
        self.recs[0]["E"]["R0"] = self.recs[0]["E"]["M*"] * 0.5        # worse than answering zero
        self.recs[5]["E"]["U1"] = None
        self.recs[3]["n_common"] = 5000
        self.out = results.compute(self.recs, CELLS)
        self.L1 = np.array([math.log(r["E"]["R1"] / r["E"]["M*"]) for r in self.recs])

    def test_mandatory_rows(self):
        rows = self.out["mandatory_rows_beside_V1"]
        self.assertEqual(rows["helped_L_above_0"]["count"], int(np.sum(self.L1 > 0)))
        self.assertEqual(rows["at_least_11_percent_worse_L_at_or_below_minus_T1"]["count"], int(np.sum(self.L1 <= -k.T1)))
        self.assertEqual(rows["worse_than_answering_zero_E_Mstar_above_E_R0"]["count"], 1)
        self.assertEqual(rows["errors_L_per_s"]["U1"]["n"], 31)
        self.assertEqual(rows["errors_L_per_s"]["U1"]["not_available"], 1)
        lo, hi = rows["helped_L_above_0"]["interval"]
        self.assertLess(lo, rows["helped_L_above_0"]["share"])
        self.assertGreater(hi, rows["helped_L_above_0"]["share"])

    def test_descriptive_rows(self):
        d = self.out["descriptive_rows"]
        self.assertTrue(d["J1_version_1_statistic"]["label"].startswith("version 1 statistic on version 2's assessable people, no verdict"))
        self.assertIn("about 10% of the time", d["J1_version_1_statistic"]["label"])
        self.assertEqual(d["J1_version_1_statistic"]["n"], 32)
        self.assertIsNotNone(d["J1_version_1_statistic"]["sign_flip_p"])
        self.assertEqual(d["J2_trimmed_mean_of_L"]["trim_each_end"], 6)
        self.assertAlmostEqual(d["J2_trimmed_mean_of_L"]["value"], float(st.trimmed_mean(self.L1)))
        self.assertEqual(d["J3_primary_on_people_with_15000_common_rows"]["n"], 31)
        self.assertEqual(list(d["J3_primary_on_people_with_15000_common_rows"]["people_with_3000_to_14999_common_rows"]), ["103"])
        self.assertEqual(d["J4_two_person_stability"]["without_two_largest_L"]["n"], 30)
        self.assertIn(d["J4_two_person_stability"]["without_two_smallest_L"]["label"], k.LABELS)
        self.assertIsNotNone(d["J5_airflow_swing"]["spearman_rho_L_vs_E_R0"])
        j6 = d["J6_version_1_section_16"]
        self.assertIn("errors_by_group", j6)
        self.assertEqual(set(j6["errors_by_sex"]), {"women", "men"})
        self.assertEqual(j6["errors_by_pressure_step"]["R0"]["no mask pressure"]["people"], 32)
        self.assertEqual(j6["errors_inside_outside_flags"]["shutter"]["R1"]["inside"]["people"], 0)
        self.assertIn("M* (frozen, not refitted)", j6["raw_target_form"])
        self.assertIn("50", j6["horizon_ladder_forecasts"])

    def test_gap_share_not_defined_when_u1_is_not_better(self):
        share = self.out["descriptive_rows"]["J6_version_1_section_16"]["share_of_R1_to_U1_gap_closed_by_Mstar"]
        self.assertIsInstance(share, float)                         # invented U1 (0.35) is better than R1 (0.4)
        recs = records_32(spread(0.3, seed=10), U1=0.45)
        out = results.compute(recs, CELLS)
        self.assertEqual(out["descriptive_rows"]["J6_version_1_section_16"]["share_of_R1_to_U1_gap_closed_by_Mstar"], "not defined")

    def test_no_group_beside_a_person(self):
        text = json.dumps(self.out)
        for cell in CELLS:
            self.assertEqual(text.count(cell), 1, cell)        # once, as a group mean, never per person

    def test_flags(self):
        flags = self.out["flags"]
        self.assertEqual(flags["pipeline_doubt"]["needed"], math.ceil(0.8 * 32))
        self.assertTrue(flags["pipeline_doubt"]["flag"] in (True, False))
        self.assertFalse(flags["schedule_leak"]["flag"])           # C-swap invented worse than R0
        recs = records_32(spread(0.3, seed=9))
        for r in recs:
            r["swap"]["E_C-swap"] = r["swap"]["E_R0"] * 0.5
            r["E"]["U1"] = r["E"]["R0"] * 1.1
        flags = results.compute(recs, CELLS)["flags"]
        self.assertTrue(flags["schedule_leak"]["flag"])
        self.assertTrue(flags["pipeline_doubt"]["flag"])

    def test_simple_sentence(self):
        sentence = self.out["simple_sentences"]["V1"]
        self.assertIn("lower error than two fixed gains", sentence)
        self.assertIn(f"of {self.out['assessable']} people", sentence)


class Version1RuleTests(unittest.TestCase):
    """Version 1's own statistic with its own label under version 1's rule, beside version 2's
    verdicts with equal prominence (section 9)."""

    def test_computed_with_version_1_code_exactly(self):
        from v2lib.v1code import sc1
        recs = records_32(spread(0.3, seed=12), spread(0.7, seed=13))
        out = results.compute(recs, CELLS)
        v1r = out["version_1_rule"]
        self.assertEqual(v1r["n"], 32)
        self.assertEqual(v1r["minimum_common_rows"], 15000)
        d1 = [1 - r["E"]["M*"] / r["E"]["R1"] for r in recs]
        d2 = [1 - r["E"]["M*"] / r["E"]["C-stale"] for r in recs]
        lo, hi, _ = sc1.bootstrap_interval([np.array(d1[4 * c:4 * c + 4]) for c in range(8)])
        p1, p2 = sc1.sign_flip_p(d1), sc1.sign_flip_p(d2)
        a1, a2 = sc1.holm(p1, p2)
        self.assertEqual(v1r["V1"]["mean_d"], float(np.mean(d1)))
        self.assertEqual(v1r["V1"]["interval"], [lo, hi])
        self.assertEqual((v1r["V1"]["sign_flip_p"], v1r["V2"]["sign_flip_p"]), (p1, p2))
        self.assertEqual((v1r["V1"]["p_adjusted"], v1r["V2"]["p_adjusted"]), (a1, a2))
        self.assertEqual(v1r["V1"]["needed"], 22)
        self.assertEqual(v1r["V1"]["label"], sc1.label(float(np.mean(d1)), a1, sum(d > 0 for d in d1), 32, lo, hi, 0.10))
        self.assertEqual(v1r["V1"]["threshold"], 0.10)
        self.assertEqual(v1r["V2"]["threshold"], 0.30)

    def test_people_under_15000_common_rows_are_left_out(self):
        recs = records_32(spread(0.3, seed=14))
        for r in recs[:3]:
            r["n_common"] = 5000
        out = results.compute(recs, CELLS)
        self.assertEqual(out["assessable"], 32)
        self.assertEqual(out["version_1_rule"]["n"], 29)
        self.assertEqual(out["version_1_rule"]["assessable_under_version_2_but_under_15000_common_rows"], 3)
        self.assertEqual(out["version_1_rule"]["V1"]["needed"], 20)

    def test_not_assessable_under_version_1_rule(self):
        recs = records_32(spread(0.4, seed=15, sd=0.1), spread(0.8, seed=16, sd=0.1))
        for r in recs[:7]:
            r["n_common"] = 5000
        out = results.compute(recs, CELLS)
        self.assertEqual(out["verdicts"]["V1"]["label"], "Supported")
        self.assertEqual(out["version_1_rule"]["n"], 25)
        self.assertEqual(out["version_1_rule"]["V1"]["label"], "not assessable")
        self.assertFalse(out["agreement_of_the_two_rules"]["V1"]["agree"])
        self.assertIn("fewer than 26 test people had at least 15,000 usable rows", out["simple_sentences"]["version_1_rule"])
        self.assertTrue(out["simple_sentences"]["first"].startswith("Version 2's rule and version 1's own rule disagree"))

    def test_two_extreme_people_make_the_rules_disagree_and_the_first_sentence_says_so(self):
        values = spread(0.3, seed=17, sd=0.05)
        values[0] = values[1] = -3.0                     # d = 1 - e^3, about -19, for two people
        out = results.compute(records_32(values, spread(0.8, seed=18, sd=0.1)), CELLS)
        self.assertEqual(out["verdicts"]["V1"]["label"], "Supported")
        self.assertLess(out["version_1_rule"]["V1"]["mean_d"], 0.10)
        self.assertNotEqual(out["version_1_rule"]["V1"]["label"], "Supported")
        same = out["agreement_of_the_two_rules"]
        self.assertFalse(same["V1"]["agree"])
        self.assertFalse(same["both_agree"])
        first = out["simple_sentences"]["first"]
        self.assertTrue(first.startswith("Version 2's rule and version 1's own rule disagree"))
        self.assertIn("Supported", first)
        self.assertIn(out["version_1_rule"]["V1"]["label"], first)

    def test_agreeing_rules(self):
        out = results.compute(records_32(spread(0.4, seed=19, sd=0.1), spread(0.8, seed=20, sd=0.1)), CELLS)
        self.assertEqual(out["verdicts"]["V1"]["label"], "Supported")
        self.assertEqual(out["version_1_rule"]["V1"]["label"], "Supported")
        self.assertTrue(out["agreement_of_the_two_rules"]["both_agree"])
        self.assertTrue(out["simple_sentences"]["first"].startswith("Version 2's rule and version 1's own rule agree"))

    def test_equal_prominence_in_the_simple_sentences(self):
        out = results.compute(records_32(spread(0.3, seed=21)), CELLS)
        sentences = out["simple_sentences"]
        self.assertEqual(set(sentences), {"first", "V1", "version_1_rule", "V2", "change_of_question"})
        self.assertTrue(sentences["version_1_rule"].startswith("Under version 1's own rule"))
        self.assertIn("Averaged over 32 people with at least 15,000 usable rows", sentences["version_1_rule"])
        self.assertIn("version 1's rule needs 22", sentences["version_1_rule"])

    def test_the_change_of_question_is_restated_whatever_the_labels(self):
        supported = results.compute(records_32(spread(0.4, seed=19, sd=0.1), spread(0.8, seed=20, sd=0.1)), CELLS)
        recs = records_32(spread(0.4, seed=6))
        for r in recs[:7]:
            r["n_common"] = 2000
        not_assessable = results.compute(recs, CELLS)
        self.assertEqual(not_assessable["verdicts"]["V1"]["label"], "Not assessable")
        for out in (supported, not_assessable):
            sentence = out["simple_sentences"]["change_of_question"]
            self.assertEqual(sentence, results.CHANGE_OF_QUESTION)
        for part in ("different question from version 1's", "on average over people", "for the typical person",
                     "after version 1's results on the fitting people had been seen", "about 12%", "about 26%",
                     "about 27 times in 100", "about 86 times in 100", "not from new evidence"):
            self.assertIn(part, results.CHANGE_OF_QUESTION)

    def test_labels_of_both_rules_are_among_the_known_labels(self):
        out = results.compute(records_32(spread(0.0, seed=22)), CELLS)
        self.assertIn(out["version_1_rule"]["V1"]["label"], ("Supported", "Harmed", "Practically no change",
                                                             "Inconclusive", "not assessable"))
        self.assertIn(out["version_1_rule"]["V1"]["label"], results.VERSION_1_RULE_LEADS)


class ProtocolAgreementTests(unittest.TestCase):
    def test_simple_sentences_match_the_protocol(self):
        path = HERE / "PROTOCOL-V2.json"
        if not path.is_file():
            self.skipTest("PROTOCOL-V2.json not written yet")
        protocol = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(protocol["simple_sentences"]["leads"], results.SIMPLE_LEADS)
        self.assertEqual(protocol["simple_sentences"]["template_V1"], results.TEMPLATE_V1)
        self.assertEqual(protocol["simple_sentences"]["version_1_rule_leads"], results.VERSION_1_RULE_LEADS)
        self.assertEqual(protocol["simple_sentences"]["template_version_1_rule"], results.TEMPLATE_VERSION_1_RULE)
        self.assertEqual(protocol["simple_sentences"]["first_sentence_agree"], results.FIRST_SENTENCE_AGREE)
        self.assertEqual(protocol["simple_sentences"]["first_sentence_disagree"], results.FIRST_SENTENCE_DISAGREE)
        self.assertEqual(protocol["simple_sentences"]["change_of_question"], results.CHANGE_OF_QUESTION)

    def test_numbers_match_the_protocol(self):
        path = HERE / "PROTOCOL-V2.json"
        if not path.is_file():
            self.skipTest("PROTOCOL-V2.json not written yet")
        protocol = json.loads(path.read_text(encoding="utf-8"))
        n = protocol["numbers"]
        self.assertEqual(n["minimum_common_rows_scoring"], k.MIN_COMMON_ROWS_SCORING)
        self.assertEqual(n["verdict_floor"], k.VERDICT_FLOOR)
        self.assertAlmostEqual(n["T1"], k.T1, places=15)
        self.assertAlmostEqual(n["T2"], k.T2, places=15)
        self.assertEqual({int(a): b for a, b in n["k_table"].items()}, k.K_TABLE)
        self.assertEqual(n["R1_gains"], list(k.R1_GAINS))
        self.assertEqual(n["network_fits"], 0)
        self.assertEqual(n["allocation_sha256"], k.ALLOCATION_SHA256)
        self.assertEqual(n["v1_run_sha256"], k.V1_RUN_SHA256)


if __name__ == "__main__":
    unittest.main()
