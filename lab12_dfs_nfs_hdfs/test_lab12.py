"""Automated unit & integration tests for Lab 12: Distributed File System (NFS/HDFS)."""

import tempfile
import time
import unittest

from dfs_sim import DFSMetadataServer, NFSClient


class TestLab12DFSNFSHDFS(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.server = DFSMetadataServer(self.tmpdir, chunk_size=24, replication_factor=2, logger=lambda _: None)
        self.port = self.server.start()
        self.c1 = NFSClient("CLIENT_1", self.port, cache_ttl_sec=0.2, logger=lambda _: None)
        self.c2 = NFSClient("CLIENT_2", self.port, cache_ttl_sec=0.2, logger=lambda _: None)
        self.c3 = NFSClient("CLIENT_3", self.port, cache_ttl_sec=0.2, logger=lambda _: None)

    def tearDown(self):
        self.server.stop()

    def test_nfs_lookup_and_close_to_open_ttl_invalidation(self):
        fh = self.c1.lookup("/docs/file.txt", initial_content="Version 1 content for NFS test.")
        self.assertTrue(fh.startswith("0x"))
        self.assertEqual(self.c1.open_file(fh), "Version 1 content for NFS test.")

        # Cache hit before TTL expires
        txt, inv = self.c1.read_file(fh)
        self.assertFalse(inv)
        self.assertEqual(txt, "Version 1 content for NFS test.")

        # CLIENT_2 modifies file; after TTL expires, CLIENT_1 invalidates and gets fresh data
        self.c2.write_and_close(fh, "Version 2 updated by CLIENT_2 across multiple chunks!")
        time.sleep(0.25)
        txt2, inv2 = self.c1.read_file(fh)
        self.assertTrue(inv2)
        self.assertEqual(txt2, "Version 2 updated by CLIENT_2 across multiple chunks!")

    def test_hdfs_2x_replication_and_datanode_failure_recovery(self):
        fh = self.c1.lookup("/big/data.bin", initial_content="A" * 80)  # 4 chunks of 24B
        chunks = self.server.fh_metadata[fh]["chunk_ids"]
        self.assertGreaterEqual(len(chunks), 3)
        for cid in chunks:
            self.assertEqual(len(self.server.chunk_locations[cid]), 2)

        # Fail DataNode_2 and verify 2x replication is restored on DataNode_1 & DataNode_3
        self.server.fail_datanode_and_recover("DataNode_2")
        for cid in chunks:
            locs = self.server.chunk_locations[cid]
            self.assertEqual(len(locs), 2)
            self.assertNotIn("DataNode_2", locs)

        # Verify intact read from surviving DataNodes
        self.assertEqual(self.c3.open_file(fh), "A" * 80)


if __name__ == "__main__":
    unittest.main()
