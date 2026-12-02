import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/07-sales-marketing/7dejv-offer-analysis-skill/scripts"))
from compare_offers import compare

def offer(key="a",**overrides):
    data={"id":key,"ean":None,"equivalence_group":"verified-grade-A","quantity":"1","unit":"kg",
          "currency":"PLN","price_basis":"gross","price":"25.00","delivery":"10.00"}
    data.update(overrides)
    return data

class OfferTests(unittest.TestCase):
    def test_delivery_and_quantity(self):
        r=compare({"offers":[offer(),offer("b",quantity="25000",unit="g",price="250.00",delivery="25.00")]})
        self.assertEqual(r["offers"][1]["delivered_per_unit"],"11.0000")
        self.assertEqual(r["rankings"][0]["offer_ids"],["b","a"])
    def test_missing_delivery(self):
        r=compare({"offers":[offer(delivery=None),offer("b")]})
        self.assertIsNone(r["offers"][0]["delivered_gross"])
        self.assertEqual(r["offers"][0]["status"],"HOLD")
        self.assertEqual(r["rankings"],[])
    def test_explicit_free_delivery(self):
        r=compare({"offers":[offer(delivery="0.00")]})
        self.assertEqual(r["offers"][0]["delivered_gross"],"25.00")
    def test_no_equivalence(self):
        r=compare({"offers":[offer(equivalence_group=None),offer("b")]})
        self.assertEqual(r["offers"][0]["status"],"HOLD")
        self.assertEqual(r["rankings"],[])
    def test_different_grade(self):
        self.assertEqual(compare({"offers":[offer(),offer("b",equivalence_group="B")]})["rankings"],[])
    def test_different_currency(self):
        self.assertEqual(compare({"offers":[offer(),offer("b",currency="EUR")]})["rankings"],[])
    def test_different_units(self):
        self.assertEqual(compare({"offers":[offer(),offer("b",unit="l")]})["rankings"],[])
    def test_ml_l(self):
        r=compare({"offers":[offer(unit="ml",quantity="500"),offer("b",unit="l",quantity="1")]})
        self.assertEqual(r["rankings"][0]["offer_ids"],["b","a"])
    def test_net_rejected(self):
        with self.assertRaises(ValueError):compare({"offers":[offer(price_basis="net")]})
    def test_zero_quantity(self):
        with self.assertRaises(ValueError):compare({"offers":[offer(quantity="0")]})
    def test_float_rejected(self):
        with self.assertRaises(ValueError):compare({"offers":[offer(price=25.0)]})
    def test_duplicate(self):
        with self.assertRaises(ValueError):compare({"offers":[offer(),offer()]})
    def test_nan_rejected(self):
        with self.assertRaises(ValueError):compare({"offers":[offer(price="NaN")]})
    def test_precision(self):
        with self.assertRaises(ValueError):compare({"offers":[offer(price="2.001")]})
