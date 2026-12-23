"""Deterministic offline unit & MCP JSON-RPC tests for eudr-geojson-mcp."""

from __future__ import annotations

import json
import unittest

import eudr_geojson_mcp as eg


class TestEudrGeojsonMcp(unittest.TestCase):
    def test_valid_ccw_plot(self) -> None:
        doc = json.dumps({
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [-1.500001, 6.500001],
                    [-1.499001, 6.500001],
                    [-1.499001, 6.501001],
                    [-1.500001, 6.501001],
                    [-1.500001, 6.500001],
                ]],
            },
        })
        res = eg.validate_eudr_geojson(doc)
        self.assertTrue(res["ok"])
        self.assertTrue(res["valid"])
        self.assertGreater(res["features"][0]["hectares"], 0.5)

    def test_repair_cw_unclosed_duplicate(self) -> None:
        broken = json.dumps({
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [-1.500001, 6.500001],
                    [-1.500001, 6.501001],
                    [-1.500001, 6.501001],
                    [-1.499001, 6.501001],
                    [-1.499001, 6.500001],
                ]],
            },
        })
        rep = eg.repair_eudr_geojson(broken)
        self.assertTrue(rep["ok"])
        self.assertGreaterEqual(len(rep["fixes_applied"]), 3)
        self.assertTrue(rep["validation_after_repair"]["valid"])

    def test_self_intersection_detected(self) -> None:
        bowtie = json.dumps({
            "type": "Polygon",
            "coordinates": [[
                [-1.500001, 6.500001],
                [-1.499001, 6.501001],
                [-1.499001, 6.500001],
                [-1.500001, 6.501001],
                [-1.500001, 6.500001],
            ]],
        })
        res = eg.validate_eudr_geojson(bowtie)
        self.assertFalse(res["valid"])
        self.assertTrue(any("SELF_INTERSECTION" in e for e in res["features"][0]["errors"]))

    def test_precision_and_4ha_point_rule(self) -> None:
        low_prec = json.dumps({"type": "Feature", "properties": {"area_ha": 6.5}, "geometry": {"type": "Point", "coordinates": [-1.5, 6.5]}})
        res = eg.validate_eudr_geojson(low_prec)
        self.assertFalse(res["valid"])
        errs = " ".join(res["features"][0]["errors"])
        self.assertIn("PRECISION_LT_6_DECIMALS", errs)
        self.assertIn("POINT_NOT_ALLOWED_OVER_4_HA", errs)

    def test_cn_code_screening_and_mcp_rpc(self) -> None:
        coffee = eg.check_eudr_cn_code_scope("0901 21 00")
        self.assertTrue(coffee["in_scope_candidate"])
        self.assertEqual(coffee["commodity"], "Coffee")
        elec = eg.check_eudr_cn_code_scope("85423100")
        self.assertFalse(elec["in_scope_candidate"])
        hides = eg.check_eudr_cn_code_scope("41010000")
        self.assertFalse(hides["in_scope_candidate"])
        self.assertTrue(hides["removed_by_delegated_reg_2026_2102"])
        tl = eg.handle_jsonrpc_message({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        assert tl is not None
        self.assertEqual(len(tl["result"]["tools"]), 4)


if __name__ == "__main__":
    unittest.main()
