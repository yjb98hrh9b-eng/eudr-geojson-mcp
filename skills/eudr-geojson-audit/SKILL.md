---
name: eudr-geojson-audit
description: Technical pre-flight GeoJSON geometry checks for EU TRACES NT (Reg. 2023/1115 + 2025/2650 + 2026/2102), 4-hectare Polygon rule, and indicative Annex I HS/CN screening offline.
---

# EUDR TRACES NT GeoJSON Pre-Flight Skill

Technical geometry validation only — does **NOT** verify satellite deforestation-free status, harvest legality, or guarantee TRACES NT / regulatory approval. Deadlines: 30 Dec 2026 (medium/large), 30 Jun 2027 (micro/small non-EUTR), 30 Dec 2027 (newly added 2026/2102 items). Cattle hides/leather (`4101`, `4104`, `4107`) were removed by Delegated Reg. (EU) 2026/2102. Plots `<= 4 ha` may use Point or Polygon; plots `> 4 ha` strictly require Polygon.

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
