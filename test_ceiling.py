import itertools
import unittest
from ceiling import box_bounds, variation, burden, lagged_hourly, lagged_variation


class Tests(unittest.TestCase):
    def test_box_optima(self):
        all_boxes=[(a,b) for a in range(4) for b in range(a,4)]
        for box in itertools.product(all_boxes,repeat=4):
            all_paths=itertools.product(*(range(a,b+1) for a,b in box))
            values=[variation(p) for p in all_paths]
            self.assertEqual(box_bounds(box),(min(values),max(values)))

    def test_one_drop_not_inflow(self):
        self.assertEqual(variation([1000,990,990]),0)
        self.assertAlmostEqual(burden(1000),.0007456,places=7)

    def test_exact_lag_for_constant_and_ramp(self):
        self.assertEqual(lagged_hourly([12]*5,1),[12]*5)
        self.assertAlmostEqual(lagged_hourly([0,1],1)[-1],.36787944117144233)
        self.assertEqual(lagged_hourly([0,1],0),[0,1])
        self.assertAlmostEqual(lagged_variation([0,1,0],1),1-__import__("math").log(2-__import__("math").exp(-1)))
        self.assertGreater(lagged_variation([0,1,0],1),variation(lagged_hourly([0,1,0],1)))


if __name__=="__main__":
    unittest.main()
