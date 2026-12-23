# eudr-geojson-mcp

**Zero-Dependency MCP Server & Offline CLI: Technical RFC 7946 / WGS84 GeoJSON Pre-Flight Validator & Indicative Annex I CN-Code Screener (Reg. (EU) 2023/1115 + 2025/2650 + Delegated Reg. 2026/2102)**

[Technical documentation](https://yjb98hrh9b-eng.github.io/eudr-geojson-mcp/) · [MIT license](LICENSE)

> MIT open-source technical documentation and offline demo only. This GitHub Pages site does not host a storefront, process orders, or facilitate payments. AI-assisted automated engineering workflow.

> **Transparent Studio & Regulatory Disclaimer:** Built and maintained by **EUDR GeoOps Automated Studio** (AI-assisted automated engineering workflow). Runs 100% locally offline — supplier coordinates never leave your machine. **Technical geometry pre-flight only:** this tool does **NOT** verify post-31 Dec 2020 deforestation-free satellite imagery, legality of harvest, due diligence adequacy, or guarantee TRACES NT acceptance, legal compliance, or regulatory approval. Auto-repaired polygon rings must always be verified against actual surveyed farm boundaries.

## Primary-Source Timeline & Scope Qualifications
- **30 December 2026:** core application date for **medium and large enterprises** under Regulation (EU) 2023/1115 (as amended by Regulation (EU) 2025/2650).
- **30 June 2027:** deferred application date for **micro and small enterprises** established by 31 Dec 2024 (outside EUTR-covered timber carve-outs).
- **30 December 2027:** deferred date for products **newly added** under Commission Delegated Regulation (EU) 2026/2102 (effective 18 Sep 2026). Note: **cattle hides, skins, and leather (`4101`, `4104`, `4107`) were REMOVED** from Annex I by Delegated Regulation (EU) 2026/2102 and are now flagged accordingly by `check_eudr_cn_code_scope`.
- **Plot geometry rule (Art. 2(28) / Art. 9(1)(d)):** plots **`<= 4 ha`** may use a Point or Polygon; plots **`> 4 ha`** strictly require Polygon geometry.

## Tools Included (MIT)
| Tool | Purpose |
|---|---|
| `compute_plot_hectares` | Computes spherical plot area in hectares and checks the `> 4.0 ha` Polygon mandate |
| `validate_eudr_geojson` | Checks WGS84 bounds, `>=6` decimal precision, ring closure, RFC 7946 CCW winding, consecutive duplicates, and self-intersection |
| `repair_eudr_geojson` | Auto-closes rings, strips consecutive duplicate vertices, and fixes clockwise exterior rings to CCW |
| `check_eudr_cn_code_scope` | Screens 4–8 digit HS/CN codes against core EUDR Annex I commodity groups + `ex`-clause reminders |

## Quick Start (Python 3.10+ Stdlib Only)
```json
{
  "mcpServers": {
    "eudr-geojson-mcp": {
      "command": "python3",
      "args": ["/absolute/path/to/eudr_geojson_mcp.py"]
    }
  }
}
```
```bash
python3 eudr_geojson_mcp.py --self-test
python3 eudr_geojson_mcp.py --validate plot.geojson
python3 eudr_geojson_mcp.py --repair plot.geojson --out fixed.geojson
python3 eudr_geojson_mcp.py --check-cn 18010000
python3 test_eudr.py
```

Includes open-standard Agent Skill: [`skills/eudr-geojson-audit/SKILL.md`](./skills/eudr-geojson-audit/SKILL.md).


This technical check provides no legal advice or certification.
