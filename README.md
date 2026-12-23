# eudr-geojson-mcp

**Zero-Dependency MCP Server & Offline CLI: Technical RFC 7946 / WGS84 GeoJSON Pre-Flight Validator & Indicative Annex I CN-Code Screener (Reg. (EU) 2023/1115 + 2025/2650 + Delegated Reg. 2026/2102)**

[![Storefront](https://img.shields.io/badge/Live%20Browser%20Validator-GitHub%20Pages-10b981)](https://yjb98hrh9b-eng.github.io/eudr-geojson-mcp/)
[![Protocol](https://img.shields.io/badge/MCP-stdio%20JSON--RPC%202.0-7c3aed)](./eudr_geojson_mcp.py)
[![License](https://img.shields.io/badge/License-MIT-blue)](./LICENSE)

> **Transparent Studio & Regulatory Disclaimer:** Built and maintained by **EUDR GeoOps Automated Studio** (AI-assisted automated engineering workflow). Runs 100% locally offline — supplier coordinates never leave your machine. **Technical geometry pre-flight only:** this tool does **NOT** verify post-31 Dec 2020 deforestation-free satellite imagery, legality of harvest, due diligence adequacy, or guarantee TRACES NT acceptance, legal compliance, or regulatory approval. Auto-repaired polygon rings must always be verified against actual surveyed farm boundaries.

## Primary-Source Timeline & Scope Qualifications
- **30 December 2026:** core application date for **medium and large enterprises** under Regulation (EU) 2023/1115 (as amended by Regulation (EU) 2025/2650).
- **30 June 2027:** deferred application date for **micro and small enterprises** established by 31 Dec 2024 (outside EUTR-covered timber carve-outs).
- **30 December 2027:** deferred date for products **newly added** under Commission Delegated Regulation (EU) 2026/2102 (effective 18 Sep 2026). Note: **cattle hides, skins, and leather (`4101`, `4104`, `4107`) were REMOVED** from Annex I by Delegated Regulation (EU) 2026/2102 and are now flagged accordingly by `check_eudr_cn_code_scope`.
- **Plot geometry rule (Art. 2(28) / Art. 9(1)(d)):** plots **`<= 4 ha`** may use a Point or Polygon; plots **`> 4 ha`** strictly require Polygon geometry.

## Tools Included (MIT Open Core)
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

## Express TRACES Pre-Flight Repairs & Pro Packs
Live client-side validator & checkout: **[https://yjb98hrh9b-eng.github.io/eudr-geojson-mcp/](https://yjb98hrh9b-eng.github.io/eudr-geojson-mcp/)**

| SKU | Deliverable | Price (USDT TRC20) | Order |
|---|---|---:|---|
| `EUDR-FIX-09` | **Express TRACES-NT GeoJSON Plot Repair & Technical Diagnostic Report** (custom work after verified USDT payment) | **$9** | [Order $9 Repair](https://github.com/yjb98hrh9b-eng/eudr-geojson-mcp/issues/new?template=01_fix_9.yml) |
| `EUDR-PRO-39` | **EUDR Supplier Batch GeoJSON Auto-Fixer & Formula `.xlsx` DDS Register** | **$39** | [Claim $39 Pro Pack](https://github.com/yjb98hrh9b-eng/eudr-geojson-mcp/issues/new?template=02_pro_39.yml) |
| `EUDR-PIPE-119` | **Multi-Supplier TRACES Pre-Flight Pipeline & Monthly Shipment Audits** | **$119** setup / `$39/mo` | [Order Pipeline](https://github.com/yjb98hrh9b-eng/eudr-geojson-mcp/issues/new?template=03_pipe_119.yml) |

### Official Checkout Rail
- **Asset / Network:** `USDT` on **TRON (`TRC20`)** only | **Contract:** `TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t`
- **Receiving Address:** `TAorvWoGSp28P47ANHbsVFQmMgEgPP4xC4`
