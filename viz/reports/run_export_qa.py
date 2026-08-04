#!/usr/bin/env python3
"""Hardened schematic export QA gate (content-bbox + PDF MediaBox).

Replaces viewBox-only checks that false-PASS when stroked geometry clips
past the page. Writes viz/reports/export_qa.txt and exits 0 only on PASS.

Does NOT replace KiCad MCP Pro design_review_loop / visual_excellence_loop
(sch_visual_qa, sch_cosmetic_score, run_erc, pcb_visual_qa). This gate is
the post-export adjunct: exported SVG/PDF ink vs paper + brand ban.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

# Publish-repo root: viz/reports/ -> repo
REPO = Path(__file__).resolve().parents[2]
DEFAULT_SHEETS_DIR = REPO / "hardware" / "pcie_active_backplane_x16" / "sheets"
DEFAULT_SVG_DIR = REPO / "viz" / "svg"
DEFAULT_PDF_DIR = REPO / "viz" / "pdf"
DEFAULT_IMG_DIR = REPO / "viz" / "img"
DEFAULT_OUT = REPO / "viz" / "reports" / "export_qa.txt"

MARGIN_MM = 5.0
MIN_CONTENT_FRAC = 0.05  # content bbox area vs paper
# ISO paper sizes in mm (landscape, as used by KiCad sch exports)
PAPER_MM = {
    "A4": (297.0, 210.0),
    "A3": (420.0, 297.0),
    "A2": (594.0, 420.0),
    "A1": (841.0, 594.0),
    "A0": (1189.0, 841.0),
}
# PDF points (1/72") → mm; MediaBox match tolerance
PT_TO_MM = 25.4 / 72.0
PAPER_TOL_MM = 2.0

CUSTOMER_SHEETS = (
    "00_hierarchical_root",
    "10_power_entry",
    "20_pcie_interconnect",
    "25_refclk_hcsl",
    "30_debug_testpoints",
    "41_fmc_expansion",
)

# Gallery-hero brochure (presentation-only; lives under brochure/, not sheets/)
BROCHURE_SHEETS: dict[str, Path] = {
    "50_product_brochure_A1": (
        REPO
        / "hardware"
        / "pcie_active_backplane_x16"
        / "brochure"
        / "50_product_brochure_A1.kicad_sch"
    ),
}

BRAND_BAN = re.compile(
    r"MatriQ|matriq|ADT[\s\-_/]|R33(?:VF)?|FireBird|AXKU15",
    re.IGNORECASE,
)

PATH_CMD_RE = re.compile(
    r"([MmLlHhVvCcSsQqTtAaZz])"
    r"|([-+]?(?:\d+\.\d+|\d+\.|\.\d+|\d+)(?:[eE][-+]?\d+)?)"
)
NUM_RE = re.compile(r"[-+]?(?:\d+\.\d+|\d+\.|\.\d+|\d+)(?:[eE][-+]?\d+)?")


@dataclass
class BBox:
    xmin: float
    ymin: float
    xmax: float
    ymax: float

    @property
    def area(self) -> float:
        return max(0.0, self.xmax - self.xmin) * max(0.0, self.ymax - self.ymin)

    def merge_point(self, x: float, y: float) -> None:
        self.xmin = min(self.xmin, x)
        self.ymin = min(self.ymin, y)
        self.xmax = max(self.xmax, x)
        self.ymax = max(self.ymax, y)

    def merge(self, other: "BBox") -> None:
        self.merge_point(other.xmin, other.ymin)
        self.merge_point(other.xmax, other.ymax)


def _empty_bbox() -> BBox:
    return BBox(float("inf"), float("inf"), float("-inf"), float("-inf"))


def parse_paper_from_sch(sch_path: Path) -> str | None:
    text = sch_path.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'\(paper\s+"([^"]+)"\)', text)
    return m.group(1) if m else None


def paper_dims_mm(paper: str) -> tuple[float, float] | None:
    key = paper.strip().upper()
    # KiCad may use "A4" or "User" — only named ISO sizes are matched
    return PAPER_MM.get(key)


def classify_paper_mm(w_mm: float, h_mm: float) -> str | None:
    # Normalize to landscape for comparison
    a, b = (w_mm, h_mm) if w_mm >= h_mm else (h_mm, w_mm)
    for name, (pw, ph) in PAPER_MM.items():
        if abs(a - pw) <= PAPER_TOL_MM and abs(b - ph) <= PAPER_TOL_MM:
            return name
    return None


def parse_svg_viewbox(svg_text: str) -> tuple[float, float, float, float] | None:
    m = re.search(r'viewBox="([^"]+)"', svg_text)
    if not m:
        return None
    parts = [float(x) for x in m.group(1).split()]
    if len(parts) != 4:
        return None
    return parts[0], parts[1], parts[2], parts[3]


def _path_bbox(d: str) -> BBox | None:
    """Union bbox of SVG path using absolute+relative commands (KiCad uses M/L)."""
    tokens: list[str] = []
    for m in PATH_CMD_RE.finditer(d):
        tokens.append(m.group(0))
    if not tokens:
        return None

    bb = _empty_bbox()
    cx = cy = 0.0
    start_x = start_y = 0.0
    i = 0
    cmd = "M"
    have = False

    def take(n: int) -> list[float]:
        nonlocal i
        out: list[float] = []
        while len(out) < n and i < len(tokens):
            t = tokens[i]
            if re.fullmatch(r"[MmLlHhVvCcSsQqTtAaZz]", t):
                break
            out.append(float(t))
            i += 1
        return out

    while i < len(tokens):
        t = tokens[i]
        if re.fullmatch(r"[MmLlHhVvCcSsQqTtAaZz]", t):
            cmd = t
            i += 1
            if cmd in "Zz":
                cx, cy = start_x, start_y
                continue
        else:
            # implicit command repeat
            if cmd in "Mm":
                cmd = "L" if cmd == "M" else "l"
            elif cmd in "Zz":
                break

        if cmd == "M":
            nums = take(2)
            if len(nums) < 2:
                break
            cx, cy = nums[0], nums[1]
            start_x, start_y = cx, cy
            bb.merge_point(cx, cy)
            have = True
            while True:
                nums = take(2)
                if len(nums) < 2:
                    break
                cx, cy = nums[0], nums[1]
                bb.merge_point(cx, cy)
        elif cmd == "m":
            nums = take(2)
            if len(nums) < 2:
                break
            cx += nums[0]
            cy += nums[1]
            start_x, start_y = cx, cy
            bb.merge_point(cx, cy)
            have = True
            while True:
                nums = take(2)
                if len(nums) < 2:
                    break
                cx += nums[0]
                cy += nums[1]
                bb.merge_point(cx, cy)
        elif cmd == "L":
            while True:
                nums = take(2)
                if len(nums) < 2:
                    break
                cx, cy = nums[0], nums[1]
                bb.merge_point(cx, cy)
                have = True
        elif cmd == "l":
            while True:
                nums = take(2)
                if len(nums) < 2:
                    break
                cx += nums[0]
                cy += nums[1]
                bb.merge_point(cx, cy)
                have = True
        elif cmd == "H":
            while True:
                nums = take(1)
                if len(nums) < 1:
                    break
                cx = nums[0]
                bb.merge_point(cx, cy)
                have = True
        elif cmd == "h":
            while True:
                nums = take(1)
                if len(nums) < 1:
                    break
                cx += nums[0]
                bb.merge_point(cx, cy)
                have = True
        elif cmd == "V":
            while True:
                nums = take(1)
                if len(nums) < 1:
                    break
                cy = nums[0]
                bb.merge_point(cx, cy)
                have = True
        elif cmd == "v":
            while True:
                nums = take(1)
                if len(nums) < 1:
                    break
                cy += nums[0]
                bb.merge_point(cx, cy)
                have = True
        elif cmd in "Cc":
            abs_c = cmd == "C"
            while True:
                nums = take(6)
                if len(nums) < 6:
                    break
                pts = []
                if abs_c:
                    pts = [(nums[0], nums[1]), (nums[2], nums[3]), (nums[4], nums[5])]
                    cx, cy = nums[4], nums[5]
                else:
                    pts = [
                        (cx + nums[0], cy + nums[1]),
                        (cx + nums[2], cy + nums[3]),
                        (cx + nums[4], cy + nums[5]),
                    ]
                    cx, cy = pts[2]
                for px, py in pts:
                    bb.merge_point(px, py)
                have = True
        elif cmd in "SsQqTt":
            # Approximate control/end points only (KiCad sch SVGs are M/L heavy)
            n = 4 if cmd in "SsQq" else 2
            abs_c = cmd.isupper()
            while True:
                nums = take(n)
                if len(nums) < n:
                    break
                if abs_c:
                    for j in range(0, n, 2):
                        bb.merge_point(nums[j], nums[j + 1])
                    cx, cy = nums[-2], nums[-1]
                else:
                    for j in range(0, n, 2):
                        bb.merge_point(cx + nums[j], cy + nums[j + 1])
                    cx += nums[-2]
                    cy += nums[-1]
                have = True
        elif cmd in "Aa":
            abs_c = cmd == "A"
            while True:
                nums = take(7)
                if len(nums) < 7:
                    break
                # Include radii extents roughly via end point (+ radii pad)
                rx, ry = abs(nums[0]), abs(nums[1])
                if abs_c:
                    ex, ey = nums[5], nums[6]
                else:
                    ex, ey = cx + nums[5], cy + nums[6]
                bb.merge_point(ex - rx, ey - ry)
                bb.merge_point(ex + rx, ey + ry)
                cx, cy = ex, ey
                have = True
        else:
            # Unknown — skip one number if present
            if i < len(tokens) and not re.fullmatch(r"[MmLlHhVvCcSsQqTtAaZz]", tokens[i]):
                i += 1

    return bb if have else None


def _is_page_fill_rect(tag: str, paper_w: float | None, paper_h: float | None) -> bool:
    """True for KiCad Eeschema full-page background <rect x=0 y=0 width≈paper …>.

    That fill is not design ink; counting it forces a false content-bbox FAIL at
    the paper origin even when all schematic geometry sits inside the margin.
    """
    if paper_w is None or paper_h is None:
        return False
    xs = re.findall(r'\bx="([^"]+)"', tag)
    ys = re.findall(r'\by="([^"]+)"', tag)
    ws = re.findall(r'\bwidth="([^"]+)"', tag)
    hs = re.findall(r'\bheight="([^"]+)"', tag)
    if not (xs and ys and ws and hs):
        return False
    x, y, w, h = float(xs[0]), float(ys[0]), float(ws[0]), float(hs[0])
    if abs(x) > 0.5 or abs(y) > 0.5:
        return False
    return abs(w - paper_w) <= PAPER_TOL_MM and abs(h - paper_h) <= PAPER_TOL_MM


def svg_content_bbox(svg_text: str) -> BBox | None:
    """Union bbox of drawn geometry (paths, rects, circles, text anchors).

    Excludes the full-page background fill rect (not schematic content).
    """
    union = _empty_bbox()
    found = False
    vb = parse_svg_viewbox(svg_text)
    paper_w = vb[2] if vb else None
    paper_h = vb[3] if vb else None

    for m in re.finditer(r'<path\b[^>]*\bd="([^"]*)"', svg_text):
        pb = _path_bbox(m.group(1))
        if pb:
            union.merge(pb)
            found = True

    for m in re.finditer(r'<rect\b[^>]*>', svg_text):
        tag = m.group(0)
        if _is_page_fill_rect(tag, paper_w, paper_h):
            continue
        xs = re.findall(r'\bx="([^"]+)"', tag)
        ys = re.findall(r'\by="([^"]+)"', tag)
        if xs and ys:
            union.merge_point(float(xs[0]), float(ys[0]))
            found = True
            ws = re.findall(r'\bwidth="([^"]+)"', tag)
            hs = re.findall(r'\bheight="([^"]+)"', tag)
            if ws and hs:
                union.merge_point(float(xs[0]) + float(ws[0]), float(ys[0]) + float(hs[0]))

    for m in re.finditer(
        r'<text\b[^>]*\bx="([^"]+)"[^>]*\by="([^"]+)"',
        svg_text,
    ):
        union.merge_point(float(m.group(1)), float(m.group(2)))
        found = True
    for m in re.finditer(
        r'<text\b[^>]*\by="([^"]+)"[^>]*\bx="([^"]+)"',
        svg_text,
    ):
        union.merge_point(float(m.group(2)), float(m.group(1)))
        found = True

    for m in re.finditer(r'<circle\b[^>]*\bcx="([^"]+)"[^>]*\bcy="([^"]+)"', svg_text):
        union.merge_point(float(m.group(1)), float(m.group(2)))
        found = True

    # polyline / line
    for m in re.finditer(r'<line\b[^>]*>', svg_text):
        tag = m.group(0)
        coords = {
            k: float(v)
            for k, v in re.findall(r'(x[12]|y[12])="([^"]+)"', tag)
        }
        if {"x1", "y1", "x2", "y2"} <= coords.keys():
            union.merge_point(coords["x1"], coords["y1"])
            union.merge_point(coords["x2"], coords["y2"])
            found = True

    return union if found else None


def pdf_mediaboxes_mm(pdf_path: Path) -> list[tuple[float, float]]:
    """Return list of (width_mm, height_mm) from each page MediaBox."""
    data = pdf_path.read_bytes()
    boxes: list[tuple[float, float]] = []
    for m in re.finditer(rb"/MediaBox\s*\[\s*([^\]]+)\]", data):
        nums = [float(x) for x in NUM_RE.findall(m.group(1).decode("latin1"))]
        if len(nums) >= 4:
            x0, y0, x1, y1 = nums[:4]
            w_pt, h_pt = abs(x1 - x0), abs(y1 - y0)
            boxes.append((w_pt * PT_TO_MM, h_pt * PT_TO_MM))
    if boxes:
        return boxes
    # Fallback via pypdf when available
    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(pdf_path))
        for page in reader.pages:
            mb = page.mediabox
            w_pt = float(mb.width)
            h_pt = float(mb.height)
            boxes.append((w_pt * PT_TO_MM, h_pt * PT_TO_MM))
    except Exception:
        pass
    return boxes


def scan_brand(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        text = path.read_bytes().decode("latin1", errors="replace")
    return sorted(set(BRAND_BAN.findall(text)))


def check_customer_svg(
    sheet: str,
    svg_dir: Path,
    sheets_dir: Path,
    margin: float,
    sch_path: Path | None = None,
) -> list[str]:
    lines: list[str] = []
    svg_path = svg_dir / f"{sheet}.svg"
    sch_path = sch_path or (sheets_dir / f"{sheet}.kicad_sch")

    if not svg_path.is_file():
        lines.append(f"FAIL {sheet}.svg missing")
        return lines
    if not sch_path.is_file():
        lines.append(f"FAIL {sheet}.kicad_sch missing (cannot resolve paper)")
        return lines

    size = svg_path.stat().st_size
    if size < 200:
        lines.append(f"FAIL {sheet}.svg empty/near-empty size={size}")
        return lines

    svg_text = svg_path.read_text(encoding="utf-8", errors="replace")
    brand = scan_brand(svg_path)
    if brand:
        lines.append(f"FAIL {sheet}.svg brand-ban hits={brand}")

    paper = parse_paper_from_sch(sch_path) or "?"
    dims = paper_dims_mm(paper)
    vb = parse_svg_viewbox(svg_text)
    bb = svg_content_bbox(svg_text)

    if vb is None:
        lines.append(f"FAIL {sheet}.svg missing viewBox")
        return lines
    _, _, vw, vh = vb

    if dims:
        # viewBox should match sheet paper (soft corroboration; not sufficient alone)
        pw, ph = dims
        if abs(vw - pw) > PAPER_TOL_MM or abs(vh - ph) > PAPER_TOL_MM:
            # allow portrait swap
            if abs(vw - ph) > PAPER_TOL_MM or abs(vh - pw) > PAPER_TOL_MM:
                lines.append(
                    f"FAIL {sheet}.svg viewBox={vw:.3f}x{vh:.3f}mm "
                    f"≠ sch paper {paper} ({pw}x{ph})"
                )

    if bb is None:
        lines.append(f"FAIL {sheet}.svg no drawable geometry")
        return lines

    paper_area = vw * vh
    if paper_area > 0 and bb.area < MIN_CONTENT_FRAC * paper_area:
        lines.append(
            f"FAIL {sheet}.svg near-blank content_area={bb.area:.1f} "
            f"< {MIN_CONTENT_FRAC:.0%} of paper"
        )

    # Content must sit inside paper inset by margin (catches clip-past-page)
    left = bb.xmin
    top = bb.ymin
    right = bb.xmax
    bottom = bb.ymax
    overflows = []
    if left < margin:
        overflows.append(f"L={margin - left:.3f}mm")
    if top < margin:
        overflows.append(f"T={margin - top:.3f}mm")
    if right > vw - margin:
        overflows.append(f"R={right - (vw - margin):.3f}mm")
    if bottom > vh - margin:
        overflows.append(f"B={bottom - (vh - margin):.3f}mm")

    bbox_s = f"[{left:.3f},{top:.3f},{right:.3f},{bottom:.3f}]"
    if overflows:
        lines.append(
            f"FAIL {sheet}.svg content-bbox {bbox_s} outside {paper} "
            f"paper inset {margin:g}mm (overflow {', '.join(overflows)}); "
            f"viewBox={vw:.4f}x{vh:.4f} size={size}"
        )
    else:
        lines.append(
            f"OK {sheet}.svg content-bbox {bbox_s} inside {paper} "
            f"inset {margin:g}mm viewBox={vw:.4f}x{vh:.4f} size={size}"
        )
    return lines


def check_customer_pdf(
    sheet: str,
    pdf_dir: Path,
    sheets_dir: Path,
    also_per_sheet: bool = True,
    sch_path: Path | None = None,
) -> list[str]:
    lines: list[str] = []
    sch_path = sch_path or (sheets_dir / f"{sheet}.kicad_sch")
    paper = parse_paper_from_sch(sch_path) if sch_path.is_file() else None
    if not paper:
        lines.append(f"FAIL {sheet} PDF: cannot read sch paper")
        return lines
    expected = paper_dims_mm(paper)
    if not expected:
        lines.append(f"FAIL {sheet} PDF: unknown paper '{paper}'")
        return lines

    candidates = [pdf_dir / f"{sheet}.pdf"]
    if also_per_sheet:
        candidates.append(pdf_dir / "per_sheet" / f"{sheet}.pdf")
    # Brochure hero alias used by gallery publish
    if sheet == "50_product_brochure_A1":
        candidates.append(pdf_dir / "brochure_product_A1.pdf")

    seen: set[Path] = set()
    for pdf_path in candidates:
        if pdf_path in seen or not pdf_path.is_file():
            continue
        seen.add(pdf_path)
        rel = pdf_path.relative_to(REPO) if pdf_path.is_relative_to(REPO) else pdf_path
        size = pdf_path.stat().st_size
        if size < 200:
            lines.append(f"FAIL {rel} empty/near-empty size={size}")
            continue
        brand = scan_brand(pdf_path)
        if brand:
            lines.append(f"FAIL {rel} brand-ban hits={brand}")

        boxes = pdf_mediaboxes_mm(pdf_path)
        if not boxes:
            lines.append(f"FAIL {rel} no MediaBox parsed size={size}")
            continue
        for idx, (w_mm, h_mm) in enumerate(boxes):
            got = classify_paper_mm(w_mm, h_mm)
            pw, ph = expected
            # Match landscape or portrait orientation of expected paper
            ok = (
                (abs(w_mm - pw) <= PAPER_TOL_MM and abs(h_mm - ph) <= PAPER_TOL_MM)
                or (abs(w_mm - ph) <= PAPER_TOL_MM and abs(h_mm - pw) <= PAPER_TOL_MM)
            )
            page = f"p{idx}" if len(boxes) > 1 else "p0"
            if not ok:
                lines.append(
                    f"FAIL {rel} {page} MediaBox={w_mm:.2f}x{h_mm:.2f}mm "
                    f"(~{got or 'unknown'}) ≠ sch paper {paper} "
                    f"({pw:.0f}x{ph:.0f}mm) — A4-of-A3/wrong-paper catch"
                )
            else:
                lines.append(
                    f"OK {rel} {page} MediaBox={w_mm:.2f}x{h_mm:.2f}mm "
                    f"matches sch paper {paper} size={size}"
                )
    if not seen:
        lines.append(f"FAIL {sheet}.pdf missing under {pdf_dir}")
    return lines


def check_nonempty_renders(img_dir: Path, pdf_dir: Path) -> list[str]:
    lines: list[str] = []
    for folder, label in ((img_dir, "img"), (pdf_dir, "pdf")):
        if not folder.is_dir():
            lines.append(f"FAIL {label}/ directory missing")
            continue
        for path in sorted(folder.iterdir()):
            if not path.is_file():
                continue
            if path.suffix.lower() not in {".png", ".pdf", ".svg"}:
                continue
            # Skip multipage aliases — checked separately for paper sanity note
            if path.name in {"customer_sheets.pdf", "hierarchical_full.pdf"}:
                continue
            size = path.stat().st_size
            if size < 200:
                lines.append(f"FAIL render {path.name} empty size={size}")
            else:
                brand = scan_brand(path) if path.suffix.lower() != ".png" else []
                if brand:
                    lines.append(f"FAIL render {path.name} brand-ban hits={brand}")
                else:
                    lines.append(f"OK render {path.name} size={size}")
    return lines


def check_multipage_aliases(pdf_dir: Path, sheets_dir: Path) -> list[str]:
    """Flag silent A4 dumps masquerading as multi-sheet customer bundles."""
    lines: list[str] = []
    design_papers = {
        parse_paper_from_sch(sheets_dir / f"{s}.kicad_sch")
        for s in CUSTOMER_SHEETS
        if (sheets_dir / f"{s}.kicad_sch").is_file()
    }
    design_has_a3 = "A3" in design_papers
    for name in ("customer_sheets.pdf", "hierarchical_full.pdf"):
        path = pdf_dir / name
        if not path.is_file():
            lines.append(f"FAIL {name} missing")
            continue
        boxes = pdf_mediaboxes_mm(path)
        papers = [classify_paper_mm(w, h) or f"{w:.0f}x{h:.0f}" for w, h in boxes]
        unique = sorted(set(papers))
        # Phase 3 must not ship A4-of-A3 multipage silently
        if design_has_a3 and unique == ["A4"]:
            lines.append(
                f"WARN {name} pages={len(boxes)} paper=A4-only while design has A3 "
                f"sheets — silent A4-of-A3 dump; Phase 3 rename/rebuild "
                f"size={path.stat().st_size}"
            )
        elif len(set(papers)) > 1:
            lines.append(
                f"OK {name} multipage mixed papers={papers} size={path.stat().st_size}"
            )
        else:
            lines.append(
                f"OK {name} pages={len(boxes)} paper={unique[0] if unique else '?'} "
                f"size={path.stat().st_size}"
            )
    return lines


def run(args: argparse.Namespace) -> int:
    lines: list[str] = []
    lines.append(
        "# export QA (content-bbox vs paper inset + PDF MediaBox paper match)"
    )
    lines.append(
        f"# margin={args.margin:g}mm  sheets={args.sheets_dir}"
    )
    lines.append(
        "# complements MCP design_review_loop / visual_excellence_loop "
        "(does not replace sch_visual_qa / run_erc / sch_cosmetic_score)"
    )

    fail = 0
    for sheet in CUSTOMER_SHEETS:
        for line in check_customer_svg(
            sheet, args.svg_dir, args.sheets_dir, args.margin
        ):
            lines.append(line)
            if line.startswith("FAIL"):
                fail += 1
        for line in check_customer_pdf(sheet, args.pdf_dir, args.sheets_dir):
            lines.append(line)
            if line.startswith("FAIL"):
                fail += 1

    # Brochure hero (presentation-only; sch under brochure/)
    for sheet, sch_path in BROCHURE_SHEETS.items():
        for line in check_customer_svg(
            sheet, args.svg_dir, args.sheets_dir, args.margin, sch_path=sch_path
        ):
            lines.append(line)
            if line.startswith("FAIL"):
                fail += 1
        for line in check_customer_pdf(
            sheet, args.pdf_dir, args.sheets_dir, also_per_sheet=False, sch_path=sch_path
        ):
            lines.append(line)
            if line.startswith("FAIL"):
                fail += 1

    for line in check_nonempty_renders(args.img_dir, args.pdf_dir):
        lines.append(line)
        if line.startswith("FAIL"):
            fail += 1

    for line in check_multipage_aliases(args.pdf_dir, args.sheets_dir):
        lines.append(line)
        if line.startswith("FAIL"):
            fail += 1

    # Brand-ban sweep on remaining customer SVGs (child hierarchy stubs)
    for svg in sorted(args.svg_dir.glob("*.svg")):
        if svg.name.startswith("board_") or svg.name.startswith("pcb_"):
            size = svg.stat().st_size
            if size < 100:
                lines.append(f"FAIL {svg.name} empty size={size}")
                fail += 1
            else:
                brand = scan_brand(svg)
                if brand:
                    lines.append(f"FAIL {svg.name} brand-ban hits={brand}")
                    fail += 1
                else:
                    vb = parse_svg_viewbox(
                        svg.read_text(encoding="utf-8", errors="replace")
                    )
                    vb_s = (
                        f"{vb[2]:.4f}x{vb[3]:.4f}" if vb else "no-viewBox"
                    )
                    lines.append(f"OK {svg.name} size={size} viewBox={vb_s}")
            continue
        stem = svg.stem
        if any(stem == s or stem.startswith(s + "-") for s in CUSTOMER_SHEETS):
            if stem not in CUSTOMER_SHEETS:
                # hierarchy child stub SVGs — non-empty + brand only
                size = svg.stat().st_size
                brand = scan_brand(svg)
                if size < 200:
                    lines.append(f"FAIL {svg.name} empty size={size}")
                    fail += 1
                elif brand:
                    lines.append(f"FAIL {svg.name} brand-ban hits={brand}")
                    fail += 1
                else:
                    lines.append(f"OK {svg.name} size={size} (stub/non-primary)")

    if fail:
        lines.append(f"EXPORT_QA FAIL ({fail} failing checks)")
        rc = 1
    else:
        lines.append("EXPORT_QA PASS")
        rc = 0

    out = args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out} rc={rc} fails={fail}")
    return rc


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=REPO)
    p.add_argument("--sheets-dir", type=Path, default=DEFAULT_SHEETS_DIR)
    p.add_argument("--svg-dir", type=Path, default=DEFAULT_SVG_DIR)
    p.add_argument("--pdf-dir", type=Path, default=DEFAULT_PDF_DIR)
    p.add_argument("--img-dir", type=Path, default=DEFAULT_IMG_DIR)
    p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    p.add_argument("--margin", type=float, default=MARGIN_MM)
    args = p.parse_args()
    # Allow --repo to rebase defaults when other paths left default
    if args.repo != REPO:
        if args.sheets_dir == DEFAULT_SHEETS_DIR:
            args.sheets_dir = (
                args.repo
                / "hardware"
                / "pcie_active_backplane_x16"
                / "sheets"
            )
        if args.svg_dir == DEFAULT_SVG_DIR:
            args.svg_dir = args.repo / "viz" / "svg"
        if args.pdf_dir == DEFAULT_PDF_DIR:
            args.pdf_dir = args.repo / "viz" / "pdf"
        if args.img_dir == DEFAULT_IMG_DIR:
            args.img_dir = args.repo / "viz" / "img"
        if args.out == DEFAULT_OUT:
            args.out = args.repo / "viz" / "reports" / "export_qa.txt"
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
