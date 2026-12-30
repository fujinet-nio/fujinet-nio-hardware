import unittest
import json
import timing as t

class TestPaths(unittest.TestCase):
    def test_lane(self):
        low, high = t.bounds(t.PATHS['UDS or LDS to ANY_LANE'])
        self.assertAlmostEqual(low,3.6)
        self.assertAlmostEqual(high,14.1)

    def test_unknown_min_and_inverted_q(self):
        low, high = t.bounds(t.PATHS['GP44 to XRDY sink disabled'])
        self.assertIsNone(low)
        self.assertAlmostEqual(high,26.6)

    def test_width(self):
        self.assertLess(t.screen(150,1),0)
        self.assertGreater(t.screen(150,2),5.9)
        self.assertAlmostEqual(t.screen(125,1),0.6)

    def test_abort(self):
        for source,maximum in [('BERR',19.4),('RESET',27.6)]:
            self.assertAlmostEqual(t.bounds(t.PATHS[source+' to CYCLE_OK'])[1],maximum)

    def test_drift(self):
        for group,key in [('nets','/ACK_REQ_C'),('parts','U84')]:
            data=json.loads((t.HERE/'reviewed.json').read_text())
            del data[group][key]
            with self.assertRaises(ValueError):
                t.verify(data)
