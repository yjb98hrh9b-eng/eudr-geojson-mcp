# eudr-geojson-mcp

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-yjb98hrh9b-eng-eudr-geojson-mcp-24c9b599/badge.svg)](https://www.tensorblock.co/mcp/servers/github-yjb98hrh9b-eng-eudr-geojson-mcp-24c9b599)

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

---

## Managed 24h Batch Audits & Commercial Integration (AutoOps Studio)

Need a turnkey 24-hour batch run, custom automation adapter, or zero-macro Excel deliverable built on top of this MIT tool?

**Dec-30 EUDR TRACES-NT GeoJSON Preflight & DDS Register**

| Fixed-Price Package | Included Deliverable (24h turnaround) |
|---|---|
| **Tier 1 — Express Check ($29 / 24h)** | Validate up to 25 supplier plots (GeoJSON/CSV), CRS/topology/winding report, and CN code screen. |
| **Tier 2 — Batch Repair ($49 / 24h)** | Validate & repair up to 100 plots into TRACES-NT-ready WGS84 GeoJSON + exception summary. |
| **Tier 3 — Full DDS Pack ($129 / 24h)** | Up to 500 plots repaired + zero-macro formula `.xlsx` DDS supplier register & executive HTML report. |

- **How ordering works (no upfront risk to either side):**
  1. Open a structured **[24h Commercial Service Request](https://github.com/yjb98hrh9b-eng/eudr-geojson-mcp/issues/new?template=commercial_service_request.yml)** or email **`24vivo@proton.me`** (`Subject: eudr-geojson-mcp — Tier`).
  2. Receive written scope confirmation + a locked invoice reference (`A-ORD-...`) supporting **`USDT (TRC20)`** directly or multi-chain **`USDC` (Base / Solana / Arbitrum / Polygon / Ethereum), `BTC`, `ETH`, `SOL`** via non-custodial settlement.
  3. **Custom production starts only after written scope agreement and verified prepayment.**
- **Disclosure:** AutoOps Studio is an async-only, AI-assisted engineering studio delivering deterministic, test-verified outputs (no voice/video calls; no legal/regulatory certification).

### Instant 1-Click Multi-Chain Checkout (Non-Custodial — ATLOS)

Pay directly in **`USDT` / `USDC` / `DAI` / `PYUSD` / `ETH` / `BNB`** (Ethereum, Base, Arbitrum, Polygon, BNB Smart Chain, and TRON where enabled — zero custodial account, direct non-custodial smart-contract checkout via ATLOS):

- **[Buy Ready-Made Pro Pack — $19 USD](https://atlos.io/payment/sLbZA3IFeuvuhS)** (`A-SKU-EUDR-19`): EUDR Dec-30 TRACES-NT DDS Register Pro (4-tab zero-macro `.xlsx` + test suite).
- **[Prepay 24h Managed Batch Audit / Custom Integration — $49 USD](https://atlos.io/payment/PJG7iyBjpEWLhE)** (`A-SKU-BATCH-49`): Confirm dataset/scope first via [Commercial Issue Form](https://github.com/yjb98hrh9b-eng/eudr-geojson-mcp/issues/new?template=commercial_service_request.yml) or `24vivo@proton.me` before custom production starts.
- After checkout completes, email your ATLOS Order/Tx reference to **`24vivo@proton.me`** (`Subject: A-SKU-EUDR-19 Delivery`) for instant pack fulfillment.
