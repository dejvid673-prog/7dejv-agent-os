import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"candidates/skills/10-finance/7dejv-contribution-margin-reconciliation/scripts"))
from contribution import calculate

def line(**changes):
    x={"account":"a","order":"o","line":"1","currency":"PLN","tax_basis":"gross_nonrecoverable_vat",
       "recognized_revenue":"100.00","costs":{"cogs":"40.00","marketplace_fees":"10.00","packaging":"5.00","logistics":"15.00","other_variable":"0.00"}}
    x.update(changes);return x
def calc(*rows):
    return calculate({"currency":"PLN","tax_basis":"gross_nonrecoverable_vat","lines":list(rows)})
class ContributionTests(unittest.TestCase):
    def test_complete(self):
        r=calc(line());self.assertEqual(r["contribution"],"30.00");self.assertEqual(r["margin_pct"],"30.00")
    def test_missing(self):
        x=line();x["costs"]["logistics"]=None
        r=calc(x);self.assertIsNone(r["contribution"]);self.assertEqual(r["partial_contribution"],"45.00");self.assertEqual(r["status"],"HOLD")
    def test_zero_revenue(self):
        r=calc(line(recognized_revenue="0"));self.assertIsNone(r["margin_pct"]);self.assertEqual(r["contribution"],"-70.00")
    def test_duplicate(self):
        with self.assertRaises(ValueError):calc(line(),line())
    def test_account_partition(self):
        self.assertEqual(calc(line(),line(account="b"))["contribution"],"60.00")
    def test_mixed_currency(self):
        with self.assertRaises(ValueError):calc(line(currency="EUR"))
    def test_mixed_basis(self):
        with self.assertRaises(ValueError):calc(line(tax_basis="net_excluding_recoverable_vat"))
    def test_absent_cost(self):
        x=line();del x["costs"]["other_variable"]
        with self.assertRaises(ValueError):calc(x)
    def test_nan(self):
        with self.assertRaises(ValueError):calc(line(recognized_revenue="NaN"))
    def test_float(self):
        with self.assertRaises(ValueError):calc(line(recognized_revenue=100.0))
    def test_refund_basis(self):
        r=calc(line(recognized_revenue="-10.00"));self.assertEqual(r["contribution"],"-80.00");self.assertIsNone(r["margin_pct"])
