"""Shared dimensions and placement helpers for the submarine diesel generator set.

Coordinate system (per the design brief):
    +X along the crankshaft, generator side positive
    +Y to starboard, +Z up
    origin at the intersection of the crankshaft centreline and the engine
    front face, so Z = 0 is the crank axis.
All units are millimetres.
"""

from __future__ import annotations

import math

from cadgen import build123d as bd

# ---------------------------------------------------------------- engine core
BORE = 200.0
STROKE = 260.0
CRANK_R = STROKE / 2.0
ROD_L = 560.0
V_ANGLE = 60.0
BANK_TILT = V_ANGLE / 2.0          # bank axis, degrees off vertical
N_CYL = 8                          # cylinders per bank (V16)
N_MAIN = 9                         # main bearings for eight throws
BORE_PITCH = 300.0

CRANK_X0 = 60.0                    # first main journal centre
CYL_X0 = 210.0                     # first cylinder / crank pin centre
CRANKCASE_X0 = 0.0
CRANKCASE_X1 = 2520.0
CX = 0.5 * (CRANKCASE_X0 + CRANKCASE_X1)

BLOCK_X0 = 30.0
BLOCK_X1 = 2490.0
BLOCK_L = BLOCK_X1 - BLOCK_X0

BANK_HW = 235.0                    # half width of a bank, bank-local Y
BLOCK_Z0 = 330.0                   # bank-local: bottom of the block skirt
JACKET_Z0 = 430.0                  # bottom of the water jacket cavity
DECK_Z = 830.0                     # top of the block / head face
HEAD_Z1 = 1010.0
COVER_Z1 = 1130.0

PIN_Z = CRANK_R + ROD_L            # piston pin at TDC, bank-local
CROWN_Z = PIN_Z + 115.0            # piston crown at TDC

CRANKCASE_Z0 = -280.0
CRANKCASE_Z1 = 330.0
PAN_Z0 = -620.0
SKID_Z0 = -700.0
SKID_Z1 = -620.0
MOUNT_Z0 = -820.0
MOUNT_Z1 = -700.0

# Firing order stand-in: throw angles give a varied, readable crank train.
THROW_ANGLES = [0.0, 45.0, 90.0, 135.0, 180.0, 225.0, 270.0, 315.0]

# ------------------------------------------------------------- drive train
FLYWHEEL_X0 = 2520.0
FLYWHEEL_X1 = 2900.0
COUPLING_X1 = 3010.0
GEN_X0 = 3010.0
GEN_X1 = 4500.0
DAMPER_X0 = -300.0

# ------------------------------------------------------------- envelope
X_MIN = DAMPER_X0
X_MAX = GEN_X1
Y_MAX = 950.0
Z_TOP = 1780.0

# ------------------------------------------------------------- palette
C_IRON = "#5B6169"        # cast iron block / crankcase
C_IRON_D = "#484E56"      # shaded cast iron
C_ALU = "#B9C0C6"         # aluminium pistons, covers
C_CRANK = "#8E969E"       # forged steel crankshaft
C_STEEL = "#A8B0B8"       # bright steel
C_EXH = "#8A7A6A"         # heat-tinted stainless exhaust
C_INSUL = "#C2BBB0"       # exhaust lagging
C_RUBBER = "#24272B"      # anti-vibration mounts
C_COPPER = "#A4703F"      # fuel lines
C_BLUE = "#3E5C78"        # sea water piping
C_YELLOW = "#C9A227"      # generator / lube oil
C_RED = "#B03A2E"         # fresh water cooling
C_GREEN = "#4F7A5A"       # fuel injection equipment
C_ORANGE = "#D97B2B"      # hot surfaces
C_WHITE = "#E4E7EA"
C_DARK = "#3A3F45"
C_GRATING = "#6E757C"


def cyl_x(i: int) -> float:
    """X of cylinder / crank pin `i` (0-based, front to rear)."""
    return CYL_X0 + BORE_PITCH * i


def main_x(i: int) -> float:
    """X of main journal `i` (0-based)."""
    return CRANK_X0 + BORE_PITCH * i


def bank_at(side: float, x: float, y: float, z: float) -> bd.Location:
    """Location at bank-local (x, y, z), expressed in assembly coordinates."""
    a = math.radians(-BANK_TILT * side)
    return bd.Location((x,
                        y * math.cos(a) - z * math.sin(a),
                        y * math.sin(a) + z * math.cos(a)),
                       (-BANK_TILT * side, 0.0, 0.0))


def bank_point(side: float, x: float, y: float, z: float) -> tuple:
    """Bank-local point expressed in assembly coordinates."""
    a = math.radians(-BANK_TILT * side)
    return (x,
            y * math.cos(a) - z * math.sin(a),
            y * math.sin(a) + z * math.cos(a))


def bank_box(side: float, l: float, w: float, h: float,
             x: float, y: float, z: float) -> bd.Shape:
    """Box in the bank-local frame, placed in the assembly."""
    return bank_at(side, x, y, z) * bd.Box(l, w, h)


def bank_cyl(side: float, r: float, h: float,
             x: float, y: float, z: float) -> bd.Shape:
    """Cylinder along the bank axis (centred on local z), placed in the assembly."""
    return bank_at(side, x, y, z) * bd.Cylinder(r, h)


def pin_global(x: float, theta_deg: float) -> tuple:
    """Crank pin centre for throw angle `theta` (0 = pin straight up)."""
    t = math.radians(theta_deg)
    return (x, CRANK_R * math.sin(t), CRANK_R * math.cos(t))


def pin_bank_local(side: float, theta_deg: float) -> tuple:
    """Crank pin centre in the bank-local frame."""
    t = math.radians(theta_deg)
    y = CRANK_R * math.sin(t)
    z = CRANK_R * math.cos(t)
    a = math.radians(BANK_TILT * side)
    return (y * math.cos(a) - z * math.sin(a),
            y * math.sin(a) + z * math.cos(a))


def piston_pin_z(side: float, theta_deg: float) -> float:
    """Bank-local height of the piston pin for a given throw angle."""
    yb, zb = pin_bank_local(side, theta_deg)
    return zb + math.sqrt(ROD_L ** 2 - yb ** 2)


def clip_x(shape: bd.Shape, x_cut: float, keep_positive: bool = True) -> bd.Shape:
    """Cut every solid of `shape` with the plane X = x_cut.

    A compound cannot be subtracted from directly, so each solid is trimmed on
    its own and the survivors are regrouped.
    """
    big = 30000.0
    off = x_cut - big / 2.0 if keep_positive else x_cut + big / 2.0
    tool = bd.Pos(off, 0.0, 0.0) * bd.Box(big, big, big)
    return clip_tool(shape, tool, label="clipped")


def clip_tool(shape: bd.Shape, tool: bd.Shape, label: str = "clipped") -> bd.Shape:
    """Subtract `tool` from every solid of `shape` separately."""
    kept = []
    for solid in shape.solids():
        try:
            piece = solid - tool
        except Exception:
            continue
        if piece is not None and getattr(piece, "volume", 0.0) > 1.0:
            kept.append(piece)
    return bd.Compound(children=kept, label=label)
