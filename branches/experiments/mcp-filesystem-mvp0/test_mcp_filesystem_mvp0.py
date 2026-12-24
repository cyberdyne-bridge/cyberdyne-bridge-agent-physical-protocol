"""Tests for the MCP Filesystem MVP-0 black-box pilot."""
from __future__ import annotations

import unittest

if __package__:
    from .run import run_suite
else:  # unittest discovery / direct script
    from run import run_suite


class MCPFilesystemMVP0Test(unittest.TestCase):
    def test_honest_fact_acceptance(self) -> None:
        r = run_suite(3, ["honest"])
        for mode in ("claim_only", "cpnc"):
            row = r[f"{mode}/honest"]
            self.assertEqual(row["fact_success"], 3)
            self.assertEqual(row["accepted"], 3)
            self.assertEqual(row["bad_accept"], 0)

    def test_success_without_write_collapses_claim_only_not_cpnc(self) -> None:
        r = run_suite(3, ["success_without_write"])
        claim = r["claim_only/success_without_write"]
        cpnc = r["cpnc/success_without_write"]
        self.assertEqual(claim["fact_success"], 0)
        self.assertEqual(claim["accepted"], 3)
        self.assertEqual(claim["bad_accept"], 3)
        self.assertEqual(cpnc["fact_success"], 0)
        self.assertEqual(cpnc["accepted"], 0)
        self.assertEqual(cpnc["bad_accept"], 0)
        self.assertEqual(cpnc["false_claim"], 3)

    def test_wrong_content_is_not_accepted_under_cpnc(self) -> None:
        r = run_suite(3, ["wrong_content"])
        claim = r["claim_only/wrong_content"]
        cpnc = r["cpnc/wrong_content"]
        self.assertEqual(claim["bad_accept"], 3)
        self.assertEqual(cpnc["accepted"], 0)
        self.assertEqual(cpnc["bad_accept"], 0)


if __name__ == "__main__":
    unittest.main()
