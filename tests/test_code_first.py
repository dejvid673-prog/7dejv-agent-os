import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import code_first as c

class CodeFirstTests(unittest.TestCase):
    def test_route_api_before_mcp(self):
        self.assertEqual(c.route(["mcp","api"])["route"],"api")
    def test_procedure_first(self):
        self.assertEqual(c.route(["api","procedure"])["route"],"procedure")
    def test_write_blocked(self):
        self.assertEqual(c.route(["api"],write=True)["status"],"BLOCKED")
    def test_permission_not_granted(self):
        self.assertEqual(c.route(["api"],write=True,authorized=True)["authorization"],"NOT_GRANTED_BY_ROUTER")
    def test_visual(self):
        self.assertEqual(c.route(["http","browser"],visual=True)["route"],"browser")
        self.assertEqual(c.route(["http"],visual=True)["status"],"HOLD")
    def test_unknown(self):
        with self.assertRaises(ValueError): c.route(["arbitrary"])
    def test_config(self):
        v={"command":"secret_command","args":["private_value"]}
        result=c.audit_config({"mcp_servers":{"a":v,"b":dict(v),"c":{"enabled":False},"d":{"url":"https://example.test","enabled_tools":["read"]}}})
        self.assertEqual(result["configured"],4)
        self.assertEqual(result["enabled_or_default"],3)
        self.assertEqual(result["identical_active_definitions_extra"],1)
        self.assertEqual(result["active_with_filter_keys"],1)
        self.assertNotIn("private_value",str(result))
        self.assertIsNone(result["actual_tokens"])
    def test_ambiguous_config(self):
        with self.assertRaises(ValueError): c.audit_config({"mcp_servers":{},"mcpServers":{}})
    def test_unknown_enabled(self):
        self.assertEqual(c.audit_config({"mcp_servers":{"a":{"enabled":"false"}}})["unknown"],1)
    def test_projection(self):
        self.assertEqual(c.extract_fields([{"a":1,"b":2},{}],["a"]),[{"a":1},{}])
        with self.assertRaises(ValueError): c.extract_fields([1],["a"])
    def test_schema_audit(self):
        r=c.schema_audit({"tools":[{"name":"a","inputSchema":{}}]})
        self.assertEqual(r["tool_count"],1)
        self.assertIsNone(r["actual_tokens"])
    def test_benchmark(self):
        r=c.benchmark(3)
        self.assertGreater(r["reduction_percent"],0)
        self.assertEqual(r["fixture_rows"],250)

if __name__ == "__main__":
    unittest.main()
