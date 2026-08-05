# Pipeline v3 release notes

**Product:** TeinkBR PCIe Active Backplane Gen3×16  
**Pipeline:** `docs_pipeline_microtasks_v3`  
**Date:** 2026-08-05  
**Commit:** `9f233762cc988455304da1542d071fcdf19b7cd3`

## Gates

| Gate | Result |
|------|--------|
| Hero parity (`parity_report.md`) | **PASS** |
| Hierarchical ERC (`00_hierarchical_root.kicad_sch`) | **0 violations** |
| Export QA (`viz/reports/run_export_qa.py`) | **EXPORT_QA PASS** |
| Invented QSFP / DDR / FPGA fabric | **None** |

## Industrial Visual Score (IVS)

From `docs/pipeline/visual_metrics.json` (weights: topology 40% / grouping 30% / annotation 20% / whitespace 10%):

| Sheet | Role | IVS | MCP cosmetic |
|-------|------|-----|--------------|
| 10 | Power entry | **88.0** | 100 |
| 20 | PCIe interconnect | **90.2** | 100 |
| 25 | REFCLK HCSL | **86.1** | 100 |

## Gallery package

```
gallery/
  00_cover/teinkbr_architecture_overview.svg   # architecture hero
  engineering/sheet10_power.svg
  engineering/sheet20_pcie.svg
  engineering/sheet25_refclk.svg
  commercial/teinkbr_product_architecture.svg
  README.md
```

PNG mirrors refreshed: `gallery/img/teinkbr_architecture_overview.png`, `sch_10_power.png`, `sch_20_pcie.png`, `sch_25_refclk.png`.  
`sch_00_root` demoted to hierarchy navigation in gallery README.

## SoT mapping

Hero blocks → sheets 10 / 20 / 25 only (TeinkBR-real): HOST/RC (J2), PCIe Gen3×16, EP (J3), Power (J1/J4), REFCLK (Y1), PERST#.

## Artifacts

- Semantics / importance / manifest: `docs/pipeline/{sheet_semantics,importance,architecture_manifest}.yaml`
- Brochure copy: `docs/pipeline/brochure_text.md`
- Sheet reviews: `docs/pipeline/sheet{10,20,25}_review.md`
- Parity: `docs/pipeline/parity_report.md`
