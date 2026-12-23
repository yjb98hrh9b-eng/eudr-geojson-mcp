#!/usr/bin/env python3
"""eudr-geojson-mcp: Zero-dependency EUDR TRACES NT GeoJSON validator/repairer & CN screener.

Checks:
- WGS84 longitude [-180, 180] and latitude [-90, 90] bounds
- >= 6 decimal places precision on coordinate values
- Spherical polygon area in hectares (> 4.0 ha requires Polygon, not Point)
- Closed exterior ring, RFC 7946 counter-clockwise exterior winding, consecutive duplicate vertices
- 2D segment self-intersection detection
- Core EUDR Annex I HS/CN commodity code screening
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import re
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any

SERVER_NAME = "eudr-geojson-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2024-11-05"
EARTH_RADIUS_M = 6378137.0

EUDR_REMOVED_BY_2026_2102: dict[str, str] = {
    "4101": "Raw hides and skins of bovine animals — REMOVED from EUDR Annex I by Commission Delegated Regulation (EU) 2026/2102.",
    "4104": "Tanned or crust hides and skins of bovine animals — REMOVED from EUDR Annex I by Commission Delegated Regulation (EU) 2026/2102.",
    "4107": "Leather further prepared after tanning or crusting — REMOVED from EUDR Annex I by Commission Delegated Regulation (EU) 2026/2102.",
}

EUDR_ANNEX_I_PREFIXES: dict[str, tuple[str, str]] = {
    "0102": ("Cattle", "Live bovine animals (check Annex I exclusions)"),
    "0201": ("Cattle", "Meat of bovine animals, fresh or chilled"),
    "0202": ("Cattle", "Meat of bovine animals, frozen"),
    "1801": ("Cocoa", "Cocoa beans, whole or broken"),
    "1802": ("Cocoa", "Cocoa shells, husks, skins and waste"),
    "1803": ("Cocoa", "Cocoa paste"),
    "1804": ("Cocoa", "Cocoa butter, fat and oil"),
    "1805": ("Cocoa", "Cocoa powder"),
    "1806": ("Cocoa", "Chocolate and other food preparations containing cocoa"),
    "0901": ("Coffee", "Coffee, whether or not roasted or decaffeinated"),
    "1511": ("Oil Palm", "Palm oil and its fractions"),
    "1513": ("Oil Palm", "Palm kernel or babassu oil and fractions (check ex note)"),
    "4001": ("Rubber", "Natural rubber, balata, gutta-percha"),
    "4005": ("Rubber", "Compounded rubber, unvulcanised"),
    "4006": ("Rubber", "Other forms of unvulcanised rubber"),
    "4007": ("Rubber", "Vulcanised rubber thread and cord"),
    "4008": ("Rubber", "Plates, sheets, strip, rods of vulcanised rubber"),
    "4010": ("Rubber", "Conveyor or transmission belts of vulcanised rubber"),
    "4011": ("Rubber", "New pneumatic tyres, of rubber"),
    "4012": ("Rubber", "Retreaded or used pneumatic tyres"),
    "4013": ("Rubber", "Inner tubes, of rubber"),
    "4015": ("Rubber", "Articles of apparel and accessories of vulcanised rubber"),
    "4016": ("Rubber", "Other articles of vulcanised rubber"),
    "4017": ("Rubber", "Hard rubber"),
    "1201": ("Soya", "Soya beans, whether or not broken"),
    "1208": ("Soya", "Soya bean flour and meal (ex 1208 10)"),
    "1507": ("Soya", "Soya-bean oil and its fractions"),
    "2304": ("Soya", "Oilcake and other solid residues from soya-bean oil"),
}


def _signed_ring_area_rad2(ring: list[list[float]]) -> float:
    """Positive for CCW (RFC 7946 exterior), negative for CW using spherical excess approximation."""
    n = len(ring)
    if n < 3:
        return 0.0
    total = 0.0
    for i in range(n - 1):
        lon1, lat1 = math.radians(ring[i][0]), math.radians(ring[i][1])
        lon2, lat2 = math.radians(ring[i + 1][0]), math.radians(ring[i + 1][1])
        total += (lon2 - lon1) * (2.0 + math.sin(lat1) + math.sin(lat2))
    return -total * 0.5


def compute_plot_hectares(coordinates: list[list[float]]) -> dict[str, Any]:
    """Compute polygon area in hectares from a GeoJSON exterior [lon, lat] ring."""
    if not isinstance(coordinates, list) or len(coordinates) < 3:
        return {"ok": False, "error": "Ring must contain at least 3 [lon, lat] points."}
    ring = [list(pt[:2]) for pt in coordinates]
    if ring[0] != ring[-1]:
        ring.append(ring[0])
    area_m2 = abs(_signed_ring_area_rad2(ring)) * (EARTH_RADIUS_M ** 2)
    ha = area_m2 / 10000.0
    return {
        "ok": True,
        "hectares": round(ha, 4),
        "area_m2": round(area_m2, 2),
        "requires_polygon": ha > 4.0,
    }


def _decimal_places(val: Any) -> int:
    s = format(Decimal(str(val)), "f")
    if "." not in s:
        return 0
    return len(s.split(".", 1)[1].rstrip("0"))


def _orient(a: list[float], b: list[float], c: list[float]) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _on_seg(a: list[float], b: list[float], c: list[float]) -> bool:
    return min(a[0], c[0]) <= b[0] <= max(a[0], c[0]) and min(a[1], c[1]) <= b[1] <= max(a[1], c[1])


def _segments_intersect(p1: list[float], p2: list[float], q1: list[float], q2: list[float]) -> bool:
    o1, o2 = _orient(p1, p2, q1), _orient(p1, p2, q2)
    o3, o4 = _orient(q1, q2, p1), _orient(q1, q2, p2)
    if (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0):
        return True
    if o1 == 0 and _on_seg(p1, q1, p2):
        return True
    if o2 == 0 and _on_seg(p1, q2, p2):
        return True
    if o3 == 0 and _on_seg(q1, p1, q2):
        return True
    if o4 == 0 and _on_seg(q1, p2, q2):
        return True
    return False


def _has_self_intersection(ring: list[list[float]]) -> bool:
    m = len(ring) - 1
    if m < 4:
        return False
    for i in range(m):
        for j in range(i + 1, m):
            if j == i + 1 or (i == 0 and j == m - 1):
                continue
            if _segments_intersect(ring[i], ring[i + 1], ring[j], ring[j + 1]):
                return True
    return False


def _load_geojson(geojson_str_or_path: str) -> dict[str, Any]:
    raw = str(geojson_str_or_path).strip()
    if raw.startswith("{"):
        return json.loads(raw)
    p = Path(raw).expanduser()
    if p.exists() and p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return json.loads(raw)


def _iter_features(doc: dict[str, Any]) -> list[dict[str, Any]]:
    t = doc.get("type")
    if t == "FeatureCollection":
        return list(doc.get("features") or [])
    if t == "Feature":
        return [doc]
    if t in {"Point", "Polygon", "MultiPolygon"}:
        return [{"type": "Feature", "properties": {}, "geometry": doc}]
    return []


def _check_coord(pt: Any, label: str, errors: list[str]) -> None:
    if not isinstance(pt, list) or len(pt) < 2:
        errors.append(f"{label}: coordinate must be [lon, lat].")
        return
    lon, lat = pt[0], pt[1]
    if not isinstance(lon, (int, float)) or not isinstance(lat, (int, float)):
        errors.append(f"{label}: non-numeric coordinate.")
        return
    if not (-180.0 <= lon <= 180.0) or not (-90.0 <= lat <= 90.0):
        errors.append(f"{label}: WGS84 out of bounds [{lon}, {lat}].")
    if _decimal_places(lon) < 6 or _decimal_places(lat) < 6:
        errors.append(f"{label}: PRECISION_LT_6_DECIMALS ([{lon}, {lat}]).")


def _validate_ring(ring: list[list[float]], label: str, errors: list[str], warnings: list[str]) -> float:
    if len(ring) < 4:
        errors.append(f"{label}: ring has fewer than 4 vertices.")
        return 0.0
    for idx, pt in enumerate(ring):
        _check_coord(pt, f"{label}[{idx}]", errors)
    if ring[0][:2] != ring[-1][:2]:
        errors.append(f"{label}: UNCLOSED_RING (first vertex != last vertex).")
    for i in range(len(ring) - 1):
        if ring[i][:2] == ring[i + 1][:2]:
            warnings.append(f"{label}: DUPLICATE_CONSECUTIVE_VERTEX at index {i}.")
    closed = ring if ring[0][:2] == ring[-1][:2] else ring + [ring[0]]
    signed = _signed_ring_area_rad2(closed)
    if signed < 0:
        warnings.append(f"{label}: CLOCKWISE_EXTERIOR_WINDING (RFC 7946 requires counter-clockwise).")
    if _has_self_intersection(closed):
        errors.append(f"{label}: SELF_INTERSECTION detected.")
    return abs(signed) * (EARTH_RADIUS_M ** 2) / 10000.0


def validate_eudr_geojson(geojson_str_or_path: str) -> dict[str, Any]:
    """Validate GeoJSON against core EUDR TRACES NT geometry and precision rules."""
    try:
        doc = _load_geojson(geojson_str_or_path)
    except Exception as exc:
        return {"ok": False, "valid": False, "error": f"INVALID_JSON: {exc}"}
    feats = _iter_features(doc)
    if not feats:
        return {"ok": False, "valid": False, "error": "NO_SUPPORTED_FEATURES"}

    results = []
    total_err = 0
    total_warn = 0
    for idx, feat in enumerate(feats):
        geom = feat.get("geometry") or {}
        props = feat.get("properties") or {}
        gtype = geom.get("type")
        errors: list[str] = []
        warnings: list[str] = []
        ha = 0.0
        if gtype == "Point":
            _check_coord(geom.get("coordinates"), f"feat[{idx}]", errors)
            declared_ha = props.get("area_ha") or props.get("hectares") or 0
            try:
                ha = float(declared_ha)
            except Exception:
                ha = 0.0
            if ha > 4.0:
                errors.append(f"feat[{idx}]: POINT_NOT_ALLOWED_OVER_4_HA ({ha} ha requires Polygon).")
        elif gtype == "Polygon":
            rings = geom.get("coordinates") or []
            if not rings:
                errors.append(f"feat[{idx}]: EMPTY_POLYGON.")
            else:
                ha = _validate_ring(rings[0], f"feat[{idx}].exterior", errors, warnings)
        elif gtype == "MultiPolygon":
            polys = geom.get("coordinates") or []
            for p_i, rings in enumerate(polys):
                if rings:
                    ha += _validate_ring(rings[0], f"feat[{idx}].poly[{p_i}].exterior", errors, warnings)
        else:
            errors.append(f"feat[{idx}]: UNSUPPORTED_GEOMETRY_TYPE ({gtype}).")
        total_err += len(errors)
        total_warn += len(warnings)
        results.append({
            "index": idx,
            "geometry_type": gtype,
            "hectares": round(ha, 4),
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
        })
    return {
        "ok": True,
        "valid": total_err == 0 and total_warn == 0,
        "traces_structural_pass": total_err == 0,
        "feature_count": len(feats),
        "error_count": total_err,
        "warning_count": total_warn,
        "features": results,
    }


def _repair_ring(ring: list[list[float]], fixes: list[str], label: str) -> list[list[float]]:
    out: list[list[float]] = []
    for pt in ring:
        if out and out[-1][:2] == pt[:2]:
            fixes.append(f"{label}: removed consecutive duplicate vertex {pt[:2]}")
            continue
        out.append(pt)
    if out and out[0][:2] != out[-1][:2]:
        out.append(list(out[0]))
        fixes.append(f"{label}: closed unclosed ring")
    if len(out) >= 4 and _signed_ring_area_rad2(out) < 0:
        out.reverse()
        fixes.append(f"{label}: reversed clockwise exterior ring to RFC 7946 counter-clockwise")
    return out


def repair_eudr_geojson(geojson_str_or_path: str, output_path: str | None = None) -> dict[str, Any]:
    """Deterministically repair ring closure, duplicate vertices, and winding order."""
    try:
        doc = copy.deepcopy(_load_geojson(geojson_str_or_path))
    except Exception as exc:
        return {"ok": False, "error": f"INVALID_JSON: {exc}"}
    fixes: list[str] = []
    feats = _iter_features(doc)
    for idx, feat in enumerate(feats):
        geom = feat.get("geometry") or {}
        if geom.get("type") == "Polygon" and geom.get("coordinates"):
            geom["coordinates"][0] = _repair_ring(geom["coordinates"][0], fixes, f"feat[{idx}]")
        elif geom.get("type") == "MultiPolygon" and geom.get("coordinates"):
            for p_i, rings in enumerate(geom["coordinates"]):
                if rings:
                    rings[0] = _repair_ring(rings[0], fixes, f"feat[{idx}].poly[{p_i}]")
    repaired_txt = json.dumps(doc, indent=2)
    validation = validate_eudr_geojson(repaired_txt)
    if output_path:
        outp = Path(output_path).expanduser()
        outp.parent.mkdir(parents=True, exist_ok=True)
        outp.write_text(repaired_txt + "\n", encoding="utf-8")
    return {
        "ok": True,
        "fixes_applied": fixes,
        "remaining_manual_errors": validation.get("error_count", 0),
        "validation_after_repair": validation,
        "repaired_geojson": doc,
        "saved_to": str(Path(output_path).expanduser()) if output_path else None,
    }


def check_eudr_cn_code_scope(cn_code: str) -> dict[str, Any]:
    """Indicatively screen a 4-8 digit HS/CN code against core EUDR Annex I headings (post-2026/2102)."""
    digits = re.sub(r"\D", "", str(cn_code or ""))
    if len(digits) < 4:
        return {"ok": False, "error": "Provide at least a 4-digit HS/CN heading."}
    h4 = digits[:4]
    h2 = digits[:2]
    disc = (
        "Indicative pre-screen only (not legal advice or compliance certification). "
        "Cannot evaluate mandatory 8-digit CN ex-clauses, 100% recycled exemptions, "
        "or newly added Delegated Reg. (EU) 2026/2102 derivatives (deferred to 30 Dec 2027). "
        "Verify current EUR-Lex consolidated Annex I before filing."
    )
    if h4 in EUDR_REMOVED_BY_2026_2102:
        return {
            "ok": True,
            "cn_code": digits,
            "in_scope_candidate": False,
            "removed_by_delegated_reg_2026_2102": True,
            "commodity": None,
            "note": EUDR_REMOVED_BY_2026_2102[h4],
            "disclaimer": disc,
        }
    if h4 in EUDR_ANNEX_I_PREFIXES:
        comm, note = EUDR_ANNEX_I_PREFIXES[h4]
        return {"ok": True, "cn_code": digits, "in_scope_candidate": True, "removed_by_delegated_reg_2026_2102": False, "commodity": comm, "note": note, "disclaimer": disc}
    if h2 in {"44", "47", "48", "49"}:
        return {"ok": True, "cn_code": digits, "in_scope_candidate": True, "removed_by_delegated_reg_2026_2102": False, "commodity": "Wood / Paper", "note": "Check Annex I ex-exclusions (e.g., bamboo, rattan, 100% recycled paper; verify exact 8-digit CN).", "disclaimer": disc}
    if h4 == "9401" or h4 == "9403":
        return {"ok": True, "cn_code": digits, "in_scope_candidate": True, "removed_by_delegated_reg_2026_2102": False, "commodity": "Wood (Seats/Furniture)", "note": "Only wooden seats/furniture (ex-clause applies; non-wood materials excluded).", "disclaimer": disc}
    return {"ok": True, "cn_code": digits, "in_scope_candidate": False, "removed_by_delegated_reg_2026_2102": False, "commodity": None, "note": "Not matched in core EUDR Annex I headings list (check 2026/2102 newly added derivatives separately).", "disclaimer": disc}


TOOLS_SCHEMA = [
    {
        "name": "compute_plot_hectares",
        "description": "Compute spherical polygon area in hectares from a GeoJSON [lon, lat] exterior ring and check the 4-hectare Polygon requirement.",
        "inputSchema": {"type": "object", "properties": {"coordinates": {"type": "array"}}, "required": ["coordinates"]},
    },
    {
        "name": "validate_eudr_geojson",
        "description": "Validate GeoJSON against WGS84 bounds, >=6 decimal precision, >4 ha polygon rule, ring closure, RFC 7946 CCW winding, and self-intersection.",
        "inputSchema": {"type": "object", "properties": {"geojson_str_or_path": {"type": "string"}}, "required": ["geojson_str_or_path"]},
    },
    {
        "name": "repair_eudr_geojson",
        "description": "Auto-close unclosed rings, strip duplicate consecutive vertices, and orient exterior rings counter-clockwise for RFC 7946 / TRACES NT.",
        "inputSchema": {"type": "object", "properties": {"geojson_str_or_path": {"type": "string"}, "output_path": {"type": "string"}}, "required": ["geojson_str_or_path"]},
    },
    {
        "name": "check_eudr_cn_code_scope",
        "description": "Screen a 4-8 digit HS/CN code against core EUDR Annex I commodity groups (cattle, cocoa, coffee, oil palm, rubber, soya, wood/paper).",
        "inputSchema": {"type": "object", "properties": {"cn_code": {"type": "string"}}, "required": ["cn_code"]},
    },
]


def handle_jsonrpc_message(msg: dict[str, Any]) -> dict[str, Any] | None:
    method, mid, p = msg.get("method"), msg.get("id"), msg.get("params") or {}
    if method == "notifications/initialized" or mid is None:
        return None
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": p.get("protocolVersion") or PROTOCOL_VERSION, "capabilities": {"tools": {}}, "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION}}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS_SCHEMA}}
    if method == "tools/call":
        name, args = str(p.get("name") or ""), p.get("arguments") or {}
        try:
            if name == "compute_plot_hectares":
                data = compute_plot_hectares(args["coordinates"])
            elif name == "validate_eudr_geojson":
                data = validate_eudr_geojson(args["geojson_str_or_path"])
            elif name == "repair_eudr_geojson":
                data = repair_eudr_geojson(args["geojson_str_or_path"], args.get("output_path"))
            elif name == "check_eudr_cn_code_scope":
                data = check_eudr_cn_code_scope(args["cn_code"])
            else:
                raise ValueError(f"Unknown tool: {name}")
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": json.dumps(data, indent=2)}], "isError": data.get("ok") is False}}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": str(exc)}], "isError": True}}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> None:
    ap = argparse.ArgumentParser(description="EUDR GeoJSON Validator & Repairer MCP + CLI")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--validate")
    ap.add_argument("--repair")
    ap.add_argument("--out")
    ap.add_argument("--check-cn")
    args = ap.parse_args()
    if args.self_test:
        sample = json.dumps({"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [[[-1.500001, 6.500001], [-1.499001, 6.500001], [-1.499001, 6.501001], [-1.500001, 6.501001], [-1.500001, 6.500001]]]}})
        r = validate_eudr_geojson(sample)
        print(json.dumps({"self_test_ok": r["valid"], "hectares": r["features"][0]["hectares"]}, indent=2))
        sys.exit(0 if r["valid"] else 1)
    if args.validate:
        r = validate_eudr_geojson(args.validate)
        print(json.dumps(r, indent=2))
        sys.exit(0 if r.get("valid") else 1)
    if args.repair:
        r = repair_eudr_geojson(args.repair, args.out)
        print(json.dumps(r, indent=2))
        sys.exit(0 if r.get("ok") else 1)
    if args.check_cn:
        r = check_eudr_cn_code_scope(args.check_cn)
        print(json.dumps(r, indent=2))
        sys.exit(0 if r.get("ok") else 1)
    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError as exc:
            print(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}), flush=True)
            continue
        resp = handle_jsonrpc_message(msg)
        if resp is not None:
            print(json.dumps(resp), flush=True)


if __name__ == "__main__":
    main()
