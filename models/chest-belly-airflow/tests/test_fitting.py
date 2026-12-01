"""Tests of the arms and the fitting (sections 11 and 12) on invented data only."""

import unittest

import numpy as np

from pipeline import constants as k
from pipeline import features as fe
from pipeline import fitting as ft
from tests.test_features import invented_person


class WeightTests(unittest.TestCase):
    def test_people_weigh_equally(self):
        # person A: 10 rows with y = x; person B: 1,000 rows with y = 3x. With equal person
        # weights the gain is the midpoint of the two per-person gains (equal x variance).
        x_a = np.linspace(-1, 1, 10)[:, None]
        x_b = np.tile(np.linspace(-1, 1, 10), 100)[:, None]
        theta, _ = ft.solve_weighted([(x_a, x_a[:, 0]), (x_b, 3 * x_b[:, 0])])
        self.assertAlmostEqual(theta[0], 2.0)

    def test_offset_not_penalised(self):
        x = np.linspace(-1, 1, 50)[:, None]
        theta, _ = ft.solve_weighted([(x, 5 + 0 * x[:, 0])], penalty=1e9, offset=True)
        self.assertAlmostEqual(theta[-1], 5.0)
        self.assertAlmostEqual(theta[0], 0.0, places=6)

    def test_person_weighted_mean_var(self):
        mean, var = ft.person_weighted_mean_var([np.array([0.0, 0.0]), np.array([2.0] * 8)])
        self.assertAlmostEqual(float(mean), 1.0)
        self.assertAlmostEqual(float(var), 1.0)


class ArmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.people = [invented_person(seed=s, subject=900 + s) for s in (1, 2, 3)]

    def test_two_gains_recover_invented_gains(self):
        people = []
        for p in self.people:
            q = p
            rows = q.common_rows
            q.y = np.full(q.rows.size, np.nan)
            q.y[q.common] = 0.02 * fe.change(q.C, rows) - 0.01 * fe.change(q.B, rows)
            people.append(q)
        gains = ft.fit_two_gains(people).gains
        np.testing.assert_allclose(gains, [0.02, -0.01], atol=1e-9)
        delayed = ft.fit_two_gains(people, delay=5)
        self.assertEqual(delayed.delay, 5)

    def test_person_rule(self):
        p = self.people[0]
        rule = ft.fit_person_rule(p)
        self.assertIsNotNone(rule)
        self.assertGreaterEqual(rule.rows_used, k.U1_MIN_ROWS)
        primary = rule.predict(p)
        raw = rule.predict(p, raw=True)
        np.testing.assert_allclose(raw - primary, rule.offset)

    def test_ridge_penalties(self):
        spec = fe.InputSpec(steps=50, level=False, size=False)
        fits = ft.fit_ridge(self.people, spec)
        self.assertEqual(sorted(fits), sorted(k.A1_PENALTIES))
        self.assertLess(np.abs(fits[1000.0].weights).sum(), np.abs(fits[0.1].weights).sum())
        est = fits[1.0].predict(self.people[0])
        self.assertEqual(est.shape, (self.people[0].n_common,))

    def test_scaler_pools_steps(self):
        spec = fe.InputSpec(steps=25)
        scaler = ft.fit_scaler(self.people, spec)
        self.assertEqual(scaler.tape_mean.shape, (2,))
        self.assertEqual(scaler.block_mean.shape, (11,))


class NetworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.torch = ft.set_threads()
        cls.people = [invented_person(seed=s, subject=900 + s) for s in (1, 2)]

    def test_weight_counts(self):
        torch = self.torch
        a2 = ft.small_network(torch, 111)
        a3 = ft.sequence_network(torch, 2, 11)
        self.assertEqual(sum(v.numel() for v in a2.parameters()), 11_393)
        self.assertEqual(sum(v.numel() for v in a3.parameters()), 5_825)

    def test_numpy_forward_equals_library(self):
        for kind, spec in (("A2", fe.InputSpec(steps=50)), ("A3", fe.InputSpec(steps=125, sequence=True))):
            weights, _, scaler, model = ft.train_network(kind, self.people, spec, 20261128, 5, 64)
            tape, blocks = ft.scaled_inputs(self.people[0], spec, scaler, self.people[0].common_rows[:300])
            self.assertLess(ft.check_export(model, kind, weights, tape, blocks), k.EXPORT_TOLERANCE)

    def test_batches_draw_common_rows_and_match_gather(self):
        torch = self.torch
        spec = fe.InputSpec(steps=25)
        scaler = ft.fit_scaler(self.people, spec)
        source = ft.BatchSource(torch, self.people, spec, scaler)
        gen = torch.Generator().manual_seed(1)
        tape, blocks, y = source.draw(4000, gen)
        self.assertTrue(torch.isfinite(y).all())
        p_draw = torch.randint(0, source.people, (4000,), generator=torch.Generator().manual_seed(1))
        self.assertEqual(tape.shape, (4000, 2, 25))
        counts = np.bincount(p_draw.numpy(), minlength=2)
        self.assertGreater(counts.min(), 1700)          # each person drawn with equal chance
        # rebuild one drawn row with the NumPy gather and compare
        gen2 = torch.Generator().manual_seed(7)
        tape2, blocks2, y2 = source.draw(1, gen2)
        gen3 = torch.Generator().manual_seed(7)
        p = int(torch.randint(0, source.people, (1,), generator=gen3)[0])
        uu = float(torch.rand(1, generator=gen3, dtype=torch.float64)[0])
        j = source.common[p][int(np.floor(uu * source.common[p].size))]
        person = self.people[p]
        ref_tape, ref_blocks = ft.scaled_inputs(person, spec, scaler, np.array([(j + 1) * 4]))
        np.testing.assert_allclose(tape2.numpy()[0], ref_tape[0], rtol=1e-5, atol=1e-5)
        np.testing.assert_allclose(blocks2.numpy()[0], ref_blocks[0], rtol=1e-5, atol=1e-5)
        row = (j + 1) * 4
        self.assertAlmostEqual(float(y2[0]), float(person.y[person.rows == row][0]), places=5)

    def test_slow_fit_stop(self):
        with self.assertRaises(ft.FitTooSlow):
            ft.train_network("A2", self.people, fe.InputSpec(steps=25), 20261128, 10_000, 64, time_limit=0.0)

    def test_network_mean_of_seeds(self):
        spec = fe.InputSpec(steps=25)
        net = ft.fit_network("A2", self.people, spec, (1, 2), 3, 32)
        one = ft.Network("A2", spec, net.scaler, net.weights[:1], (1,), 3, net.seconds[:1])
        two = ft.Network("A2", spec, net.scaler, net.weights[1:], (2,), 3, net.seconds[1:])
        p = self.people[0]
        np.testing.assert_allclose(net.predict(p), (one.predict(p) + two.predict(p)) / 2)


if __name__ == "__main__":
    unittest.main()


class SwapAndZeroTests(unittest.TestCase):
    def test_swap_partner_wraps_in_key_order(self):
        allocation = {"people": [
            {"subject": 3, "role": "test", "key": "b"}, {"subject": 4, "role": "test", "key": "a"},
            {"subject": 5, "role": "test", "key": "c"}, {"subject": 6, "role": "test", "key": "d"},
            {"subject": 7, "role": "fitting", "key": "0"}]}
        cells = {3: "X", 4: "X", 5: "X", 6: "Y", 7: "X"}
        self.assertEqual(ft.swap_partner(allocation, cells, 4), 3)
        self.assertEqual(ft.swap_partner(allocation, cells, 3), 5)
        self.assertEqual(ft.swap_partner(allocation, cells, 5), 4)
        self.assertEqual(ft.swap_partner(allocation, cells, 6), 6)

    def test_swap_estimates_use_partner_inputs_and_own_target(self):
        p, q = invented_person(seed=6, subject=906), invented_person(seed=7, subject=907)
        model = ft.fit_ridge([p, q], fe.InputSpec(steps=50, level=False, size=False))[1.0]
        rows, est, target = ft.swap_estimates(model, p, q)
        self.assertTrue(set(rows.tolist()) <= set(p.common_rows.tolist()) & set(q.common_rows.tolist()))
        np.testing.assert_allclose(est, model.predict(q, rows))
        np.testing.assert_allclose(target, p.y[np.searchsorted(p.rows, rows)])

    def test_own_zero_flow(self):
        from pipeline import reading as rd
        f = rd.flow_own_zero(np.array([8200.0, 8190.0]), np.array([8190.0, 8190.0]), 8190.0, 8190.0)
        self.assertAlmostEqual(f[0], k.K_FLOW * np.sqrt(10 * k.CMH2O_PER_COUNT))
        self.assertEqual(f[1], 0.0)
