import csv
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"))
from run import parse_result
from analyze import summarize

class Tooling(unittest.TestCase):
    def test_valid(self):
        result=parse_result('BENCHMARK_RESULT {"solver_seconds":1.1,"iterations":10,"relative_residual":1e-9,"max_abs_error":1e-10}')
        self.assertEqual(result["iterations"],10)
    def test_missing(self):
        with self.assertRaises(ValueError):parse_result("unstructured solver log")
    def test_duplicate(self):
        with self.assertRaises(ValueError):parse_result("BENCHMARK_RESULT {}\nBENCHMARK_RESULT {}")
    def test_invalid(self):
        with self.assertRaises(ValueError):parse_result('BENCHMARK_RESULT {"solver_seconds":-1,"iterations":1,"relative_residual":0,"max_abs_error":0}')
    def test_regex(self):
        result=parse_result("seconds=1.25 iter=10 residual=1e-9 error=1e-10",r"seconds=(?P<solver_seconds>\S+) iter=(?P<iterations>\S+) residual=(?P<relative_residual>\S+) error=(?P<max_abs_error>\S+)")
        self.assertEqual(result["solver_seconds"],1.25)
    def test_summary(self):
        fields="data_origin case configuration backend localities threads status solver_seconds relative_residual max_abs_error".split()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"test.csv"
            with p.open("w",newline="") as f:
                w=csv.writer(f);w.writerow(fields)
                w.writerow(["SYNTHETIC_FIXTURE","a","b","hpx",2,1,"PASS",2,1e-9,1e-10])
                w.writerow(["SYNTHETIC_FIXTURE","a","b","hpx",2,1,"PASS",4,1e-9,1e-10])
                w.writerow(["SYNTHETIC_FIXTURE","a","b","hpx",2,1,"TIMEOUT","","",""])
            result=summarize(p)[0]
            self.assertEqual(result["median_seconds"],3)
            self.assertEqual(result["failed"],1)
if __name__=="__main__":unittest.main()
