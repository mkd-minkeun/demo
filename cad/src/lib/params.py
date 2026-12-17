"""Principal dimensions and shared constants for the frigate-class combat support vessel.

All units are millimetres. The coordinate system is:
    +X forward (bow), +Y starboard, +Z up, Z = 0 at the design waterline.
"""

LOA = 132000.0          # length overall
HALF_L = LOA / 2.0
BEAM = 16200.0          # maximum beam, moulded
HALF_B = BEAM / 2.0
DRAFT = 4800.0          # design draft, keel below waterline
DECK_MID = 6700.0       # main deck height at midships (freeboard)
PLATING = 130.0         # shell plating thickness
DECK_PLATE = 90.0       # weather deck plate thickness

# Internal deck levels (z, mm)
Z_INNER_BOTTOM = -4200.0
Z_LOWER_DECK = -2400.0
Z_SECOND_DECK = -600.0
Z_FIRST_DECK = 1600.0
Z_UPPER_DECK = 4200.0

# Superstructure levels (z, mm)
Z_DECKHOUSE = 6300.0
Z_L1_ROOF = 11000.0
Z_L2_ROOF = 14800.0
Z_BRIDGE_FLOOR = 14800.0
Z_BRIDGE_ROOF = 18000.0
Z_MAST_TOP = 28000.0

# Colour palette (display hex)
C_HAZE = "#8E959C"        # haze grey superstructure / above-water hull
C_HAZE_D = "#7C848B"      # shaded haze grey
C_DECK = "#5C6167"        # weather deck non-skid
C_DARK = "#3A3F45"        # dark fittings
C_BLACK = "#1E2126"
C_ANTIFOUL = "#7B3A32"    # underwater anti-fouling
C_GLASS = "#2C3E50"
C_WHITE = "#E4E7EA"
C_RED = "#B03A2E"
C_ORANGE = "#D97B2B"
C_BRONZE = "#9A7B4F"
C_STEEL = "#B8BEC4"
C_YELLOW = "#C9A227"
C_GREEN = "#4F7A5A"
C_BLUE = "#3E5C78"
C_PURPLE = "#6B5378"
C_TEAL = "#3F6F6B"
C_SAND = "#A08A6A"
