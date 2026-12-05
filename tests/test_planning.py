import unittest

import numpy as np
import pandas as pd

from analysis_report import quality_caution
from planning import LIMIT, Response, allocation, compare, defaults, horizon, outside


class PlanningTests(unittest.TestCase):
    def test_budget_contract(self):
        for share in (0, 33.3333, 50, 100):
            plan = allocation(10.01, share)
            self.assertEqual(round(sum(plan)*100), 1001)
        np.testing.assert_equal(allocation(.01, 50), [.01, 0])
        np.testing.assert_equal(allocation(0, 100), [0, 0])
        for amount, share in [(np.inf, 50), (0,np.nan), (LIMIT+1,50),(-1,0),(1,101),(1,-1),(.011,50)]:
            with self.assertRaises(ValueError):
                allocation(amount, share)

    def test_history_and_horizon(self):
        history = np.array([[1., 3.], *([[0., 0.]] * 4)])
        self.assertEqual(defaults(history), (0,25,True))
        history[-1] = [9,1]
        self.assertEqual(defaults(history), (10,90,False))
        self.assertEqual(list(horizon(pd.Timestamp("2024-12-30")).day), [6,13,20,27])
        np.testing.assert_equal(outside(history, [36,13]), [False,True])
        self.assertTrue(quality_caution({}))

    def test_paired_horizon_arithmetic(self):
        # Hand-specified contrasting draws, independent of any sampler.
        weights = np.ones((4,1,2,2)) / 4
        response = Response(weights, np.ones((1,2,2)), np.array([[[10,1],[1,10]]]), np.ones(2))
        history = np.ones((4,2))
        zero = allocation(0,50)
        expected = sum(np.tanh(n/8) for n in [3,2,1]) * response.amplitude
        np.testing.assert_allclose(response.total(history,zero),expected)
        a, b = allocation(20,0), allocation(20,100)
        rows = compare(response,history,a,b)
        delta = (response.total(history,b)-response.total(history,a)).sum(axis=-1)
        np.testing.assert_allclose(rows[-1][2], [delta.mean(), *np.quantile(delta,[.05,.95])], atol=1e-12)
        self.assertLess(rows[-1][2][1], 0)
        self.assertGreater(rows[-1][2][2], 0)
        self.assertEqual(compare(response,history,a,a)[-1][2], (0,0,0))
        self.assertEqual(compare(response,history*0,zero,zero)[-1][0], (0,0,0))
        self.assertTrue(np.isfinite(compare(response,history,a,allocation(LIMIT,100))).all())
