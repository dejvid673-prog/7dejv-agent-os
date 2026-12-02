import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import capability_census as c

ROW=r"| op | GET | /test | test | scope | sync | READ | cap | provider | allegro.get\|offers.get | IMPLEMENTED | MOCK_VERIFIED | NO | note |"
ROW2="| op2 | POST | /test | test | scope | sync | WRITE | | | | CONTRACT_VERIFIED | NOT_IMPLEMENTED | NO | note |"
PAGES=[{"tools":[{"name":"allegro.get"}],"nextCursor":"page2"},{"tools":[{"name":"offers.get"},{"name":"allegro.change.preview"}]}]
class CensusTests(unittest.TestCase):
    def test_counts(self):
        r=c.summarize(ROW+"\n"+ROW2,PAGES)
        self.assertEqual(r["api_operations"],2)
        self.assertEqual(r["mcp_total"],3)
        self.assertEqual(r["mcp_prefix_count"],2)
        self.assertEqual(r["mcp_prefix_preview_count"],1)
        self.assertEqual(r["exact_discovered_mappings"],2)
        self.assertEqual(r["api_rows_with_exact_mapping"],1)
        self.assertIsNone(r["actual_model_tokens"])
    def test_delta(self):
        r=c.summarize(ROW,PAGES,baseline={"tools":[{"name":"allegro.get"},{"name":"old"}]})
        self.assertEqual(r["discovery_delta"]["removed"],["old"])
        self.assertEqual(r["discovery_delta"]["unchanged"],1)
    def test_incomplete(self):
        with self.assertRaises(ValueError): c.discovery(PAGES[0])
    def test_cycle(self):
        with self.assertRaises(ValueError): c.discovery([PAGES[0],PAGES[0],PAGES[1]])
    def test_duplicate(self):
        with self.assertRaises(ValueError): c.discovery({"tools":[{"name":"a"},{"name":"a"}]})
    def test_extra(self):
        with self.assertRaises(ValueError): c.discovery([PAGES[1],PAGES[1]])
    def test_bad_inventory(self):
        with self.assertRaises(ValueError): c.inventory("| op | GET | /test |")
    def test_duplicate_api(self):
        with self.assertRaises(ValueError): c.inventory(ROW+"\n"+ROW)
    def test_unknown_cursor(self):
        with self.assertRaises(ValueError): c.discovery({"tools":[],"nextCursor":0})
