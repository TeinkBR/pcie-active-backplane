# Active Silicon FireBird vendor documents

**Product:** AS-FBD-4XCXP6-2PE8  
**Downloaded:** 2026-07-09 (Wave 0 orchestration)

| File | Status | SHA256 (first 16) | Notes |
|------|--------|-------------------|-------|
| `firebird_cxp6_datasheet.pdf` | **OK** (139 KB) | — | Mirror: maxxvision.com |
| `firebird_cxp6_datasheet_alt.pdf` | **OK** (237 KB) | — | Mirror: xinetix.net |
| `firebird_mechanical_overview.pdf` | **FAILED** | HTML error page | Re-download from [product page](https://www.activesilicon.com/products/firebird-coaxpress-frame-grabber-quad-cxp-6/) |
| `firebird_hardware_manual.pdf` | **FAILED** | HTML error page | Same |
| `firebird_quickstart_v2.6.pdf` | **FAILED** | HTML error page | Same |

## Manual download steps

1. Open https://www.activesilicon.com/products/firebird-coaxpress-frame-grabber-quad-cxp-6/
2. Downloads section → Mechanical Overview, Quickstart v2.6, Hardware Manual (if listed)
3. Save into this directory
4. Re-run `martriq-firebird-cxp-spec-auditor` to verify J13 pin table

## Spec facts extracted from OK datasheet

- PCB 168×111 mm; overall 187×111 mm
- +3.3V 400 mA, +12V 920 mA (CEM); PEG up to 68 W PoCXP
- 8-lane Gen2 PCIe; 4× CXP-6 @ 6.25 Gbps

Cross-ref: [`docs/firebird/FIREBIRD_CXP_PINMAP.md`](../../../../docs/firebird/FIREBIRD_CXP_PINMAP.md)
