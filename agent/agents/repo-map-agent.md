---
name: repo-map-agent
description: >-
  Pipeline v3 agent 0. Index TeinkBR publish-repo roots into
  docs/pipeline/repo_inventory.yaml. No CAD edits.
---

# Repo Map Agent

## Responsibility

Build a complete inventory of customer sheets, docs, viz, gallery, and agent assets for the TeinkBR PCIe Active Backplane publish repo.

## Product lock

TeinkBR powered dual-slot PCIe CEM Gen3×16 active backplane only. **Do not** invent QSFP/DDR/FPGA fabric paths.

## Inputs (≤20)

- Repo roots: `hardware/`, `docs/`, `viz/`, `gallery/`, `agent/`, `.cursor/`
- Sheet IDs of interest: `00`, `10`, `20`, `25`, `30`, `41`

## Outputs

- `docs/pipeline/repo_inventory.yaml`

## Pass criteria

- All listed customer sheets indexed with paths
- `docs/`, `viz/`, `gallery/`, `agent/` trees present in inventory
- No CAD layout edits

## Out of scope

Sheet layout, semantics interpretation, gallery packaging, commit/push
