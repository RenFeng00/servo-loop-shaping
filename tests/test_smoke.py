import tempfile
import unittest
from pathlib import Path
import numpy as np
from examples.generate_example import generate
from core.data import load, export, math_frf
from core.design import Filter, predict
from core.metrics import analyze

class SmokeTest(unittest.TestCase):
    def test_synthetic_roundtrip_and_prediction(self):
        with tempfile.TemporaryDirectory() as td:
            txt = Path(td)/'sweep.txt'
            csv = Path(td)/'sweep.csv'
            generate(txt)
            ds = load(txt)
            self.assertEqual(len(ds.channels), 16)
            export(ds, csv)
            new = load(csv)
            np.testing.assert_allclose(ds.channels[2].h, new.channels[2].h)
            frf = new.channels[2]
            l,t,s,filt = predict(frf.f, frf.h, 10000, [Filter('Notch',100,20,10)])
            np.testing.assert_allclose(t+s, 1)
            np.testing.assert_allclose(math_frf(frf, None, 'closed').h, frf.h/(1+frf.h))
            self.assertTrue(np.isfinite(analyze(frf.f,l,'open')['ms']))
            self.assertAlmostEqual(abs(Filter('Notch',100,20,10).response(np.array([100.]),10000)[0]), 10**(-10/20), places=8)

    def test_reject_bad_data(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/'bad.txt'
            p.write_text('[DATA]\n1,2\n')
            with self.assertRaises(ValueError):
                load(p)

if __name__ == '__main__':
    unittest.main()
