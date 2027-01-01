"""Automated unit & integration tests for Lab 02: Binary RPC Stub & Hierarchical DNS Zones."""

import unittest

from dns_resolver import DNSNameSystem
from rpc_stub import RPCClientStub, RPCServerStub


class TestLab02CommunicationAndNaming(unittest.TestCase):
    def test_rpc_stub_big_endian_marshaling_end_to_end(self):
        srv = RPCServerStub()
        port = srv.start()
        try:
            cli = RPCClientStub(port=port)
            self.assertEqual(cli.add(1405, 2027), 3432)
            self.assertEqual(cli.add(-50, 12), -38)
            self.assertTrue(cli.register_service("auth.ptithcm", "10.14.5.50", 9000))
            self.assertEqual(cli.lookup_service("auth.ptithcm"), ("10.14.5.50", 9000))
            self.assertIsNone(cli.lookup_service("missing.svc"))
            self.assertGreaterEqual(len(cli.trace_log), 4)
        finally:
            srv.stop()

    def test_dns_iterative_resolution_ns_cname_and_a_records(self):
        dns = DNSNameSystem()
        ip_it, tr_it = dns.resolve_iterative("www.cs.ptithcm.edu.vn")
        self.assertEqual(ip_it, "10.14.5.21")
        self.assertTrue(any("REFERRAL NS" in l for l in tr_it))
        self.assertTrue(any("CNAME" in l for l in tr_it))
        self.assertTrue(any("ANSWER A" in l for l in tr_it))

    def test_dns_recursive_resolution_and_cache_hit(self):
        dns = DNSNameSystem()
        ip_r1, tr_r1 = dns.resolve_recursive("www.cs.ptithcm.edu.vn")
        self.assertEqual(ip_r1, "10.14.5.21")
        self.assertTrue(any("CACHE STORE" in l for l in tr_r1))

        ip_r2, tr_r2 = dns.resolve_recursive("www.cs.ptithcm.edu.vn")
        self.assertEqual(ip_r2, "10.14.5.21")
        self.assertTrue(any("CACHE HIT" in l for l in tr_r2))

    def test_dns_direct_a_alias_and_nxdomain(self):
        dns = DNSNameSystem()
        ip_api, _ = dns.resolve_iterative("api.cs.ptithcm.edu.vn")
        self.assertEqual(ip_api, "10.14.5.22")
        ip_portal, _ = dns.resolve_iterative("portal.ptithcm.edu.vn")
        self.assertEqual(ip_portal, "115.79.35.25")
        ip_bad, _ = dns.resolve_iterative("unknown.cs.ptithcm.edu.vn")
        self.assertIsNone(ip_bad)


if __name__ == "__main__":
    unittest.main()
