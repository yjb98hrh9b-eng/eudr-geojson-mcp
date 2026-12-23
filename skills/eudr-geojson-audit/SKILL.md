---
name: eudr-geojson-audit
description: Validate and repair WGS84 GeoJSON polygons for EU TRACES NT (EUDR 30 Dec 2026 deadline), check the 4-hectare rule, and screen Annex I HS/CN codes offline.
---

# EUDR TRACES NT GeoJSON Audit Skill

Validate supplier farm/plot GeoJSON geometries and screen HS/CN commodity codes locally with zero external dependencies (Python 3.10+ stdlib).

## Commands

1. **Validate GeoJSON (bounds, `>=6` decimals, `>4 ha` rule, closure, CCW winding, self-intersection):**
   ```bash
   python3 eudr_geojson_mcp.py --validate supplier_plots.geojson
   ```

2. **Auto-repair ring closure, consecutive duplicates, and RFC 7946 counter-clockwise orientation:**
   ```bash
   python3 eudr_geojson_mcp.py --repair supplier_plots.geojson --out fixed_plots.geojson
   ```

3. **Screen HS/CN code against core EUDR Annex I headings:**
   ```bash
   python3 eudr_geojson_mcp.py --check-cn 09012100
   ```

## MCP Configuration
```json
{
  "mcpServers": {
    "eudr-geojson-mcp": {
      "command": "python3",
      "args": ["/path/to/eudr_geojson_mcp.py"]
    }
  }
}
```
