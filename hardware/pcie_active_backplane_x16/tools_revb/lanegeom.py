"""Shared PCIe lane geometry for placement (corridor keep-outs) and routing (route_lanes.py).

Coordinates in mm, KiCad board frame (y down). Slot footprint: origin = A1 column on the peg axis,
x(pin n) = n-1 (n <= 11) or n+1 (n >= 12); odd pins inner rows (|dy| = 1.25), even pins outer rows (3.25);
side A at -y, side B at +y. J2 side B (card TX) faces J3 side A (card RX).

Topology (user decision 2026-12-01): J2 TX -> J3 RX on L1 straight across the gap; J3 TX -> J2 RX on L6 as
nested U-routes, lanes 0-6 around the pin-1 end ("left"), lanes 7-15 around the pin-82 end ("right").
"""
X0 = 30.0
YJ2, YJ3 = 62.0, 62.0 + 40.64
W, G = 0.136, 0.127                 # PCIE_85 from the JLC calculator (JLC061611-3313A)
D = W + G                           # pair centre-to-centre
PITCH = 0.8                         # pair pitch in the corridors (0.4 pair + 0.4 = 3W space)
ESC = 6.0                           # straight escape run between pin field and corridor (meander room; 3.5 mm tried: too short for lane 0 and overflows the clock region)
LEFT = set(range(0, 7))
SLOT_LEFT_END = X0 - 2.85           # slot body ends (Amphenol: 14.50 before the key, 89.00 long)
SLOT_RIGHT_END = X0 - 2.85 + 89.0
PAD_R = 0.55


def px(n):
    return X0 + (n - 1 if n <= 11 else n + 1)


def row_dy(side, n):
    d = 1.25 if n % 2 else 3.25
    return -d if side == 'A' else d


def lane_pins(n):
    """(TX P pin, RX P pin) numbers, card-referenced (N = P + 1)."""
    if n == 0:
        return 14, 16
    if n <= 3:
        return 19 + 4 * (n - 1), 21 + 4 * (n - 1)
    if n <= 7:
        return 33 + 4 * (n - 4), 35 + 4 * (n - 4)
    return 50 + 4 * (n - 8), 52 + 4 * (n - 8)


def corridor_k(n):
    """Nesting index: 0 = innermost (closest to the slots)."""
    return n if n in LEFT else 15 - n


# L6 corridor centre-line coordinates
J3_FIELD_EDGE = YJ3 + 3.25 + PAD_R           # 106.44
J2_FIELD_EDGE = YJ2 - 3.25 - PAD_R           # 58.20
Y_BELOW0 = J3_FIELD_EDGE + ESC + 0.6         # first (innermost) corridor track below J3
Y_ABOVE0 = J2_FIELD_EDGE - ESC - 0.6         # first corridor track above J2
X_LEFT0 = SLOT_LEFT_END - 2.0
X_RIGHT0 = SLOT_RIGHT_END + 2.0


def corridor_rects(margin=0.8):
    """Keep-out rectangles (x0, y0, x1, y1) covering the L6 corridors and escape runs, for THT/via-free placement."""
    kl, kr = len(LEFT) - 1, 15 - len(LEFT)
    y_below_max = Y_BELOW0 + max(kl, kr) * PITCH
    y_above_min = Y_ABOVE0 - max(kl, kr) * PITCH
    xl_min = X_LEFT0 - kl * PITCH
    xr_max = X_RIGHT0 + kr * PITCH
    m = margin
    return [
        (xl_min - m, y_above_min - m, X_LEFT0 + m, y_below_max + m),          # left vertical
        (xr_max + m - (kr * PITCH + 2 * m), y_above_min - m, xr_max + m, y_below_max + m),   # right vertical
        (xl_min - m, J3_FIELD_EDGE, xr_max + m, y_below_max + m),            # below J3 (escapes + corridor)
        (xl_min - m, y_above_min - m, xr_max + m, J2_FIELD_EDGE),            # above J2
    ]
