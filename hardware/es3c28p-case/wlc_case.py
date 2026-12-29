"""Pocket serial-console case: Hosyond / LCDWiki ES3C28P 2.8" ESP32-S3 touch board
+ 3.7 V LiPo (603450) + MAX3232 DB9 module (Kiro&Seeu S232TOTTL-MD type) + 20 mm speaker.

Case coordinates (mm): X = width (centered, +X is the right side seen from the
FRONT), Y = length (0 = outer bottom edge, USB-C end), Z = depth (0 = outer face of
the back shell, +Z toward the viewer of the screen).

    python wlc_case.py   -> STL files, PNG previews, report numbers (report.json)

Parts (all exported in PRINT orientation, no supports):
  wlc_back_shell.stl   outer back face on the bed, walls up
  wlc_front_shell.stl  front face (bezel) on the bed, walls up
  wlc_pusher_boot.stl / wlc_pusher_reset.stl   pin pushers, head on the bed, pin up
  wlc_fittest.stl      thin frame, flat on the bed
"""
import json
import math
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, JoinType, Manifold

# ============================ PARAMETERS ============================
OUT = os.path.dirname(os.path.abspath(__file__))

# --- ES3C28P board (official drawing ES3C28P_Size.pdf) ---
PCB_W, PCB_L = 50.0, 86.0
PCB_T = 1.6                  # drawing: 1.60 PCB
STACK_T = 4.3                # glue .5 + LCD 2.3 + glue .5 + TP 1.0 on the front of the PCB
SMD_H = 4.7                  # drawing: 4.70 SMD (MAX) on the back
PCB_CORNER_R = 3.5           # drawing R3.50 x4
HOLES = [(4.0, 4.0), (46.0, 4.0), (4.0, 82.0), (46.0, 82.0)]   # (u from left, v from bottom), front view
HOLE_D, HOLE_PAD_D = 3.2, 5.6
TP_W, TP_L = 50.0, 69.2      # touch glass; top 8.22 from top edge
TP_TOP_FROM_TOP = 8.22
VA_CENTER_V = 46.015         # visible-area centre, from bottom (VA 10.96 from top, 58.05 long)
OPEN_W, OPEN_L = 45.2, 59.45 # bezel window (task: visible touch area)
OPEN_R = 1.0
USB_U, USB_V = 25.0, 0.0     # USB-C centred on the bottom edge (11.56 / 11.57 / 13.43 dims)
BOOT_UV = (13.43, 3.26)      # BOOT button, from right edge in back view = 13.43; centre 3.26 from bottom
RESET_UV = (36.56, 3.26)     # RESET button (11.56 + 11.57 + 13.43 chain)
MIC_UV = (40.0, 82.0)        # 10.00 from back-view left edge, 4.00 from top
# edge connectors (centre positions from the drawing's dimension chains), front-view (u, v):
CONNECTORS = {
    "expansion 4p (IO2/3/14/21)": (50.0, 67.75),
    "I2C 4p":                      (50.0, 49.90),
    "speaker 2p":                  (50.0, 36.35),
    "microSD slot":                (0.0, 50.97),
    "UART 4p":                     (0.0, 35.00),
    "BAT 2p":                      (0.0, 23.18),
}

# --- case ---
WALL = 2.0
CLR = 0.3                    # fit clearance around the board
FRONT_T = 2.0                # front plate (bezel) thickness
GAP_TP = 0.2                 # air gap between touch glass and front plate
LAP_CLR = 0.15               # clearance in the lap joint
LAP_LIP = 0.85               # outer lip of the front shell
LAP_H = 2.0                  # lap height
CASE_R_IN = PCB_CORNER_R + CLR

# --- battery: Qimoo 803040, 3.7 V 1000 mAh, Micro JST 1.25 plug (owner's order, B0FT3C1WRP) ---
# Size from the 803040 code (8 x 30 x 40 mm); the listing text did not state it. Measure on arrival.
BAT_T, BAT_W, BAT_L = 8.0, 30.0, 40.0
BAT_PAD = 1.5                # foam pad + swelling room
BAT_CLR = 0.3
BAT_V0 = 39.5                # battery start, from board bottom edge (clear of the 40 x 28 speaker)

# --- speaker: owner's speaker, 40 x 28 x 10 mm with rounded corners (measured) ---
SPEAKER = True
SPK_W, SPK_L, SPK_T, SPK_R = 40.0, 28.0, 10.0, 4.0  # X size, Y size, thickness, corner radius (radius assumed)
SPK_V = 23.0                 # centre from board bottom edge: clear of the BOOT/RESET tubes and corner posts
SPK_H = 4.0                  # height of the locating frame around it
SPK_CLR = 0.3
SPK_RING_T = 1.2
# legacy round-speaker size, used only for the preview when SPK_W is 0
SPK_D = 20.0

# --- MAX3232 DB9 module (Kiro&Seeu S232TOTTL-MD type). ASSUMED typical values. ---
JACK = "DB9"                 # "DB9" (default) or "RJ45" (non-default option, one jack)
N_PORTS = 1
# Owner measured: board 32 x 29 mm, 17 mm from the bottom of the pins to the top of the DB9 shell,
# DB9 sticks out about 7 mm past the board footprint. The flange is assumed to sit about 1 mm
# past the board edge (a D-sub nose is about 6 mm), so the nose passes through the end wall.
MOD_W = 32.0                 # board width along the DB9 flange (measured)
MOD_BOARD_L = 29.0           # board length (measured)
MOD_FLANGE_PAST = 0.0        # flange face is flush with the board's front edge (owner's side photo)
MOD_L_IN = MOD_BOARD_L + MOD_FLANGE_PAST   # flange face to far board end, inside the case
MOD_TOTAL_H = 17.0           # bottom of pins to top of DB9 shell (measured)
MOD_PCB_T = 1.6
MOD_SHELL_ABOVE_PCB = 12.5   # DB9 flange height above the PCB top (typical)
MOD_PINS_BELOW = MOD_TOTAL_H - MOD_PCB_T - MOD_SHELL_ABOVE_PCB   # about 2.9 mm of pins under the board
MOD_H = MOD_PCB_T + MOD_SHELL_ABOVE_PCB   # PCB bottom to top of shell
MOD_DB9_CENTER = 6.25        # DB9 centre above PCB top (flange 12.5 high / 2)
DB9_CUT_W, DB9_CUT_H = 17.1, 8.8   # D-shell 16.9 x 8.4 + 0.2 clearance (assumed typical)
DB9_SLOPE_DEG = 10.0
# Owner: the D-shell was upside down for the way the module sits, so the wide edge faces the
# front (screen) side. Set to "back" for the other way round.
DB9_WIDE_SIDE = "front"
# The module's hex jack-screw posts (4-40) stand proud of the flange beside the D-shell
# (owner's photo), so the wall holes clear the hex (about 4.8 mm across corners + clearance).
DB9_SCREW_SPACING, DB9_SCREW_D = 24.99, 5.8
# Owner: behind the 2 mm wall the cable plug could not seat. The wall is cut to the module's
# outline (board edge plus DB9 flange) so the module slides forward and its flange face sits
# flush with the outside of the case: full D-shell and hex-post length outside.
DB9_FLUSH = True
MOD_FLANGE_H = 12.5          # flange height above the module board (standard DE-9 flange)
FLUSH_CLR = 0.3              # clearance around the board and flange in the wall cut
# Module mounting holes at the header-end corners (owner's photo; position and size estimated
# from the photo, about 3 mm holes about 2.5 mm in from the edges). M2.5 self-tapping screws.
MOD_HOLE_SPACING = 26.5      # centre to centre across the module (measured)
MOD_HOLE_FROM_FLANGE = 26.3  # DB9 flange face to hole centres (measured)
MOD_HOLE_D_MEAS = 2.8        # module hole size (measured): M2.5 screw passes
# Owner: secure the module with M2.5 heat-set inserts and screws through its two holes.
MOD_INSERT_L = 4.0           # same M2.5 insert as the case (4 mm long, 3.6 mm hole)
MOD_INSERT_HOLE_D = 3.4      # same inserts as the case: knurl 3.4 to 3.5 mm
MOD_POST_OD = 6.4
MOD_POST_FLOOR = 0.8         # solid plastic under the insert bore
# DB9 shell tabs, soldered through large oval pads near the DB9 end (estimated from the
# owner's photo of the board's underside: centres about 12.6 mm either side of the middle,
# about 10.7 mm back from the flange face)
MOD_TAB_X = 12.6
MOD_TAB_FROM_FLANGE = 10.7
MOD_TAB_POCKET_W, MOD_TAB_POCKET_L = 7.2, 6.0   # pocket around each tab stub (stays inside the pad)
MOD_TAB_POCKET_D = 3.5       # stubs are about 2.9 mm
# Owner: a backstop behind the module so plugging in a DB9 cable cannot push it inward.
MOD_BACKSTOP_T = 2.0
MOD_BACKSTOP_ABOVE_PCB = 2.0 # backstop rises this far above the module PCB top
RJ45_CUT_W, RJ45_CUT_H = 12.2, 8.6            # 8P8C plug opening + clearance (non-default)
EXT_SPARE = 3.0              # keeps the case length unchanged now the flange is flush with the board

# --- fasteners ---
INSERT_OD, INSERT_L = 3.45, 4.0     # owner measured knurl 3.4 to 3.5 mm; length assumed 4
# Owner measured the inserts: knurl 3.4 to 3.5 mm. 3.6 mm holes worked but were a little loose.
BOSS_HOLE_D = 3.4                   # hole for the insert (owner: 3.6 worked, wanted a touch tighter)
BOSS_OD = 6.8
BORE_EXTRA = 1.0                    # bore deeper than the insert so it can sink fully
SCREW_CLEAR_D = 2.9                 # M2.5 clearance in the back shell
SCREW_HEAD_D = 5.0
POST_OD = 5.4                       # back shell post (inside the 5.6 pad keep-out)
CSK = True                          # countersink (True) or counterbore (False)
CBORE_DEPTH = 1.8

# --- closure: "screws" = M2.5 screws into heat-set inserts, no clips;
#              "snaps"  = snap clips only, no screws or inserts (pegs locate the board);
#              "both"   = clips plus screws. main() builds every case listed in VARIANTS.
CLOSURE = "both"
VARIANTS = ["screws", "snaps"]
PEG_D, PEG_H = 2.8, 1.4      # snaps case: pegs on the back posts into the 3.2 mm board holes
PLATE_W, PLATE_D = 320.0, 320.0   # Bambu H2D plate area used for the 3MF layout (mm)

# --- snap fit (cantilever fingers on the back shell, windows in the front shell) ---
SNAP_V = [22.0, 64.0]               # finger positions, from board bottom edge, both long sides
FING_W, FING_H, FING_T = 8.0, 5.0, 1.0
HOOK = 0.5
HOOK_W = 6.0
SLIT = 0.8
SLIT_DEPTH_Z = 7.5

# --- buttons ---
BTN_H = 2.0                         # assumed tact switch height above the PCB back face
# --- buttons: "flexure" = compliant tongue in the back wall with a long post (no loose parts);
#               "pusher"  = separate printed pins in guide tubes (first draft)
BTN_MODE = "flexure"
FLEX_W = 5.0                 # tongue width (Y)
FLEX_L = 9.5                 # tongue length from hinge to free end (X, pointing at the case centre)
FLEX_TIP = 2.5               # tongue length past the button centre, at the free end
FLEX_T = 1.0                 # tongue thickness (the back wall is 2.0)
FLEX_SLOT = 0.8              # U-slot width around the tongue
FLEX_POST_D = 3.0            # post diameter
FLEX_POST_BASE_D = 4.6       # post flares to this at the tongue (stiffer root)
FLEX_GAP = 0.8               # post tip to switch gap (owner: 0.2 really close, 0.5 still a hair proud when closed)
FLEX_DIMPLE_D = 2.5          # small locating dimple on the outside of each tongue
PUSH_PIN_D, PUSH_GUIDE_D, PUSH_TUBE_OD = 2.7, 3.0, 5.0
PUSH_HEAD_D, PUSH_HEAD_T, PUSH_CBORE_D, PUSH_TRAVEL = 5.0, 1.0, 5.4, 0.5
PUSH_GAP = 0.2

# --- USB-C ---
USB_CUT_W, USB_CUT_H = 13.0, 7.0    # room for a chunky overmold plug
USB_CENTER_ABOVE_BACK = -1.6        # receptacle centre ~1.6 mm behind the PCB back face

# --- lanyard slot (through the whole case, top-left lane) ---
LAN_SLOT_W, LAN_SLOT_L, LAN_WALL = 5.0, 12.0, 1.5

# --- wire bulge: a raised side panel on the +X (connector) edge, like a hood bulge ---
# The expansion (IO14/21) and I2C plugs go in from the side, so their wires need room between
# the board edge and the wall, then a path up past the mic corner to the MAX3232 header.
BULGE = True
BULGE_W = 1.5                # extra interior width beside the board edge (owner: 1.5 mm is enough for the cable)
BULGE_V0, BULGE_V1 = 39.0, 90.0   # full-width section, from board bottom edge (I2C 49.9, IO 67.75);
                                  # starts at 39 so the light pipe exits through the flat part
BULGE_TAPER = 5.0            # length of each sloped end

# --- light pipe for the RGB LED (GPIO42) on the back of the board ---
# Owner: LED centre 20 mm from the connector-side edge, 45.5 mm from the USB end. The battery
# is right under it, so a printed clear bar runs sideways in the gap between the battery and the
# board and comes out flush in the wire-bulge wall, between the speaker and I2C plugs.
LIGHT_PIPE = False           # owner: printed pipe did not carry enough light; removed (saddle, notch and part)
LED_UV = (30.0, 45.5)        # front view (u from left, v from bottom)
LP_EXIT_V = 43.0             # where the pipe leaves the side wall (speaker plug ~33-40, I2C ~46.5-53)
LP_W, LP_H = 3.0, 2.5        # pipe cross-section
LP_TOP_BELOW_LAP = 0.3       # pipe top this far under the shell seam; the front-shell lip caps it
LP_CLR = 0.15                # pipe to channel clearance per side

# --- misc ---
MIC_HOLE_D, MIC_TUBE_OD = 2.0, 4.6
SD_ACCESS = False                   # microSD covered
FN = 48

# ============================ DERIVED ============================
# The bay under the board must take the battery or the speaker, whichever is deeper.
BAY = SMD_H + max(BAT_T + BAT_PAD, (SPK_T + 0.5) if SPEAKER else 0.0)
LID_T = 2.0
Z_SPLIT = LID_T + BAY                       # PCB back face
Z_PCB_F = Z_SPLIT + PCB_T
Z_TP = Z_PCB_F + STACK_T
Z_PLATE_IN = Z_TP + GAP_TP
Z_TOP = Z_PLATE_IN + FRONT_T
Z_LAP = Z_SPLIT - LAP_H

X_IN = PCB_W / 2 + CLR                      # interior half-width
Y_B0 = WALL + CLR                           # board bottom edge in case Y
Y_BTOP = Y_B0 + PCB_L
EXT = MOD_L_IN + EXT_SPARE
Y_IN0 = WALL
Y_IN1 = Y_BTOP + CLR + EXT
Y_OUT = Y_IN1 + WALL
X_OUT = X_IN + WALL
Z_MID = (LID_T + Z_PLATE_IN) / 2
# DB9 height: centred if possible, but high enough that the module's under-board pins clear the
# back wall by 0.5 mm.
PORT_Z = max(Z_MID,
             LID_T + MOD_PINS_BELOW + 0.5 + MOD_PCB_T + MOD_DB9_CENTER,
             # module posts must be tall enough for an M2.5 heat-set insert
             LID_T + MOD_INSERT_L + MOD_POST_FLOOR + MOD_PCB_T + MOD_DB9_CENTER)


def B(u, v):
    """board (front view u,v) -> case X,Y"""
    return (u - PCB_W / 2, Y_B0 + v)


# ============================ HELPERS ============================
def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(x, y, z0, z1, r, r2=None):
    return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, FN).translate([x, y, z0])


def rrect(w, l, r, cx=0.0, cy=0.0):
    cs = CrossSection.square([w - 2 * r, l - 2 * r], center=True).offset(r, JoinType.Round, 2.0, FN)
    return cs.translate([cx, cy])


def plan(off):
    """Case interior outline grown by off (0 = interior, WALL = outside, lap offsets in between),
    including the wire bulge on the +X side."""
    cs = rrect(2 * (X_IN + off), Y_IN1 - Y_IN0 + 2 * off, CASE_R_IN + off, 0, (Y_IN0 + Y_IN1) / 2)
    if not BULGE:
        return cs
    ya, yb = Y_B0 + BULGE_V0, Y_B0 + BULGE_V1
    xw = X_IN - 1.0
    pts = [(xw, ya - BULGE_TAPER), (X_IN + BULGE_W, ya), (X_IN + BULGE_W, yb), (xw, yb + BULGE_TAPER)]
    b = CrossSection([pts])
    if off > 0:
        b = b.offset(off, JoinType.Round, 2.0, FN)
    return cs + b


def wall_dx(sx, v):
    """how far the +X wall is pushed out at board position v (0 outside the bulge's flat part)"""
    if BULGE and sx > 0 and BULGE_V0 <= v - FING_W / 2 and v + FING_W / 2 <= BULGE_V1:
        return BULGE_W
    return 0.0


def lp_frame():
    """LED point, exit point and heading (deg) of the light pipe in case coordinates"""
    lx, ly = B(*LED_UV)
    ex, ey = X_OUT + (BULGE_W if BULGE else 0.0), Y_B0 + LP_EXIT_V
    return (lx, ly), (ex, ey), math.degrees(math.atan2(ey - ly, ex - lx))


def lp_place(m):
    (lx, ly), _, ang = lp_frame()
    return m.rotate([0, 0, ang]).translate([lx, ly, 0])


def lp_z():
    z1 = Z_LAP - LP_TOP_BELOW_LAP
    return z1 - LP_H, z1


def build_light_pipe(in_case=True):
    """Clear bar: 45 degree mirror face under the LED turns the light along the bar.
    Top face is the longer one, the bottom is chamfered back."""
    z0, z1 = lp_z()
    c = LP_H / 2                                   # mirror centre under the LED centre
    L = 60.0
    pts = [(c, z0), (L, z0), (L, z1), (c - LP_H, z1)]   # counter-clockwise in (s, z)
    bar = lp_place(prism_xz(pts, -LP_W / 2, LP_W / 2))
    _, (ex, ey), _ = lp_frame()
    bar = bar ^ box(-40, ex, -10, Y_OUT + 10, -1, Z_TOP + 1)   # end flush with the outside wall
    if in_case:
        return bar
    # print orientation: lying on its side so the extrusion lines run along the bar
    (lx, ly), _, ang = lp_frame()
    m = bar.translate([-lx, -ly, 0]).rotate([0, 0, -ang]).rotate([90, 0, 0])
    b = m.bounding_box()
    return m.translate([-b[0], -b[1], -b[2]])


def lp_channel_cut():
    """notch through the bulge wall, open at the seam so it prints with no bridge"""
    z0, _ = lp_z()
    w = LP_W / 2 + LP_CLR
    cut = lp_place(box(5.0, 60.0, -w, w, z0 - LP_CLR, Z_LAP + 0.01))
    return cut ^ box(X_IN + (BULGE_W if BULGE else 0.0) - 0.5, X_OUT + 10, -10, Y_OUT + 10, -1, Z_TOP + 1)


def lp_saddle():
    """post from the floor with two cheeks that hold the bar beside the battery"""
    z0, _ = lp_z()
    w = LP_W / 2 + LP_CLR
    (lx, ly), _, ang = lp_frame()
    s0 = (X_IN - 6.5 - lx) / math.cos(math.radians(ang))
    s1 = s0 + 4.0
    m = box(s0, s1, -w - 1.2, w + 1.2, LID_T - 0.01, z0 - LP_CLR)
    m = m + box(s0, s1, w, w + 1.2, z0 - LP_CLR - 0.01, Z_LAP - 0.05)
    m = m + box(s0, s1, -w - 1.2, -w, z0 - LP_CLR - 0.01, Z_LAP - 0.05)
    return lp_place(m)


def slab(cs, z0, z1):
    return Manifold.extrude(cs, z1 - z0).translate([0, 0, z0])


def prism_xz(pts, y0, y1):
    """polygon in (x,z) extruded along Y from y0 to y1"""
    cs = CrossSection([[tuple(p) for p in pts]])
    m = Manifold.extrude(cs, y1 - y0).rotate([90, 0, 0])     # occupies y in [-(y1-y0), 0]
    return m.translate([0, y1, 0])


def teardrop(cx, cz, r, n=24):
    """circle in the (x,z) plane with a 45 degree pointed top, so a horizontal hole prints without a bridge"""
    pts = []
    for k in range(n + 1):
        a = math.radians(135 + 270.0 * k / n)
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    pts.append((cx, cz + r * math.sqrt(2)))
    return pts


def to_tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=False)


# ============================ SHARED CUTTERS ============================
def port_cutter():
    """cut-out in the top end wall for the jack(s); applied to both shells"""
    y0, y1 = Y_IN1 - 0.5, Y_OUT + 0.5
    parts = []
    if JACK == "DB9":
        w, h = DB9_CUT_W, DB9_CUT_H
        t = math.tan(math.radians(DB9_SLOPE_DEG))
        wn = w - 2 * h * t
        zc = PORT_Z
        # D-shell trapezoid. DB9_WIDE_SIDE picks which way the wide edge faces.
        if DB9_WIDE_SIDE == "back":
            pts = [(-w / 2, zc - h / 2), (w / 2, zc - h / 2), (wn / 2, zc + h / 2), (-wn / 2, zc + h / 2)]
        else:
            pts = [(-wn / 2, zc - h / 2), (wn / 2, zc - h / 2), (w / 2, zc + h / 2), (-w / 2, zc + h / 2)]
        parts.append(prism_xz(pts, y0, y1))
        for s in (-1, 1):
            parts.append(prism_xz(teardrop(s * DB9_SCREW_SPACING / 2, PORT_Z, DB9_SCREW_D / 2), y0, y1))
        if DB9_FLUSH:
            pcb_top = PORT_Z - MOD_DB9_CENTER
            pcb_bot = pcb_top - MOD_PCB_T
            parts.append(box(-MOD_W / 2 - FLUSH_CLR, MOD_W / 2 + FLUSH_CLR, y0, y1,
                             pcb_bot - FLUSH_CLR, pcb_top + MOD_FLANGE_H + FLUSH_CLR))
    else:
        n = max(1, min(2, N_PORTS))
        for i in range(n):
            xc = 0.0 if n == 1 else (-1 if i == 0 else 1) * 9.0
            parts.append(box(xc - RJ45_CUT_W / 2, xc + RJ45_CUT_W / 2, y0, y1,
                             PORT_Z - RJ45_CUT_H / 2, PORT_Z + RJ45_CUT_H / 2))
    out = parts[0]
    for p in parts[1:]:
        out = out + p
    return out


def usb_cutter():
    zc = Z_SPLIT + USB_CENTER_ABOVE_BACK
    xu, _ = B(USB_U, 0)
    return box(xu - USB_CUT_W / 2, xu + USB_CUT_W / 2, -1.0, WALL + 0.5, zc - USB_CUT_H / 2, zc + USB_CUT_H / 2)


def lan_center():
    return (-(X_IN - LAN_WALL - LAN_SLOT_W / 2), Y_IN1 - 6.0 - LAN_SLOT_L / 2 - LAN_WALL)


def lanyard_tube(z0, z1):
    cx, cy = lan_center()
    return box(-X_IN, cx + LAN_SLOT_W / 2 + LAN_WALL, cy - LAN_SLOT_L / 2 - LAN_WALL,
               cy + LAN_SLOT_L / 2 + LAN_WALL, z0, z1)


def lanyard_slot():
    cx, cy = lan_center()
    return slab(rrect(LAN_SLOT_W, LAN_SLOT_L, 1.5, cx, cy), -1, Z_TOP + 1)


def board_hole_xy():
    return [B(u, v) for (u, v) in HOLES]


# ============================ BACK SHELL ============================
def flexure_parts(x, y):
    """Tongue region, U-slot cutter, inside thinning cutter and post for one button.
    The tongue runs from its hinge (toward the case centre) to a free end just past the button."""
    d = -1.0 if x > 0 else 1.0                 # direction from the button toward the centre
    x_tip = x - d * FLEX_TIP                   # free end, outboard of the button
    x_hinge = x + d * (FLEX_L - FLEX_TIP)      # hinge line, inboard
    xa, xb = sorted((x_tip, x_hinge))
    y0, y1 = y - FLEX_W / 2, y + FLEX_W / 2
    sl = FLEX_SLOT
    # U-slot: both long sides and the free end, open at the hinge
    if d < 0:   # button on the +X side, free end at larger X
        slot = (box(xa - 0.01, xb + sl, y1, y1 + sl, -1, LID_T + 0.5) +
                box(xa - 0.01, xb + sl, y0 - sl, y0, -1, LID_T + 0.5) +
                box(xb, xb + sl, y0 - sl, y1 + sl, -1, LID_T + 0.5))
    else:       # button on the -X side, free end at smaller X
        slot = (box(xa - sl, xb + 0.01, y1, y1 + sl, -1, LID_T + 0.5) +
                box(xa - sl, xb + 0.01, y0 - sl, y0, -1, LID_T + 0.5) +
                box(xa - sl, xa, y0 - sl, y1 + sl, -1, LID_T + 0.5))
    thin = box(xa, xb, y0, y1, FLEX_T, LID_T + 0.5)          # thin the tongue from the inside
    z_btn = Z_SPLIT - BTN_H
    post = (cyl(x, y, FLEX_T - 0.01, FLEX_T + 1.2, FLEX_POST_BASE_D / 2, FLEX_POST_D / 2) +
            cyl(x, y, FLEX_T + 1.19, z_btn - FLEX_GAP, FLEX_POST_D / 2))
    dimple = cyl(x, y, -1, 0.4, FLEX_DIMPLE_D / 2)            # small dent on the outside face
    return slot, thin, post, dimple


def add_flexures(lid):
    for uv in (BOOT_UV, RESET_UV):
        x, y = B(*uv)
        slot, thin, post, dimple = flexure_parts(x, y)
        lid = lid - slot - thin - dimple
        lid = lid + post
    return lid


def build_flex_test():
    """Test coupon: a 2 mm plate with one flexure and its full-length post, plus a low rim."""
    x, y = 0.0, 0.0
    w, l = 24.0, 18.0
    plate = box(-w / 2, w / 2, -l / 2, l / 2, 0, LID_T)
    rim = box(-w / 2, w / 2, -l / 2, l / 2, 0, LID_T + 3.0) - box(-w / 2 + 1.6, w / 2 - 1.6, -l / 2 + 1.6, l / 2 - 1.6, LID_T - 0.01, LID_T + 4)
    m = plate + rim
    # flexure with its hinge toward -X, as on the +X (RESET) button
    xs = FLEX_L / 2 - FLEX_TIP
    slot, thin, post, dimple = flexure_parts(xs + 0.0001, y)
    return (m - slot - thin - dimple + post).translate([0, 0, 0])


def build_back():
    outer = slab(plan(WALL), 0, Z_LAP)
    interior = plan(0)
    band_o = plan(LAP_CLR + FING_T)
    lid = outer + slab(band_o, Z_LAP - 0.01, Z_SPLIT)
    lid = lid - slab(interior, LID_T, Z_SPLIT + 1)

    # screw posts with countersunk holes
    for (x, y) in board_hole_xy():
        lid = lid + cyl(x, y, LID_T - 0.01, Z_SPLIT, POST_OD / 2)
    for (x, y) in board_hole_xy():
        if CLOSURE in ("screws", "both"):
            lid = lid - cyl(x, y, -1, Z_SPLIT + 1, SCREW_CLEAR_D / 2)
            if CSK:
                r0, r1 = SCREW_HEAD_D / 2 + 0.2, SCREW_CLEAR_D / 2
                lid = lid - cyl(x, y, -0.001, r0 - r1, r0, r1)
            else:
                lid = lid - cyl(x, y, -1, CBORE_DEPTH, SCREW_HEAD_D / 2 + 0.2)
        else:
            # snaps case: a peg locates the board; the front boss clamps it from above
            lid = lid + cyl(x, y, Z_SPLIT - 0.01, Z_SPLIT + PEG_H, PEG_D / 2)

    # battery cradle: four corner brackets
    bx0, bx1 = -BAT_W / 2 - BAT_CLR, BAT_W / 2 + BAT_CLR
    by0, by1 = Y_B0 + BAT_V0 - BAT_CLR, Y_B0 + BAT_V0 + BAT_L + BAT_CLR
    t, leg, hz = 1.2, 10.0, LID_T + 3.5
    for sx in (-1, 1):
        for sy in (-1, 1):
            xc = bx1 if sx > 0 else bx0
            yc = by1 if sy > 0 else by0
            xs = sorted((xc, xc + sx * t))
            ys = sorted((yc, yc + sy * t))
            xl = sorted((xc, xc - sx * leg))
            yl = sorted((yc, yc - sy * leg))
            lid = lid + box(xs[0], xs[1], yl[0], ys[1] if False else max(yl[1], ys[1]), LID_T - 0.01, hz)
            lid = lid + box(xl[0], max(xl[1], xs[1]), ys[0], ys[1], LID_T - 0.01, hz)

    # speaker: rounded-rectangle locating frame + grille in the back wall
    if SPEAKER:
        sx_, sy_ = B(PCB_W / 2, SPK_V)
        hw, hl = SPK_W / 2 + SPK_CLR, SPK_L / 2 + SPK_CLR
        outer = slab(rrect(2 * (hw + SPK_RING_T), 2 * (hl + SPK_RING_T), SPK_R + SPK_RING_T, sx_, sy_),
                     LID_T - 0.01, LID_T + SPK_H)
        inner = slab(rrect(2 * hw, 2 * hl, SPK_R, sx_, sy_), LID_T, LID_T + SPK_H + 1)
        lid = lid + outer - inner
        # grille: 1.8 mm holes on a 3.4 mm grid inside an ellipse over the cone
        ax, ay = SPK_W / 2 - 6.0, SPK_L / 2 - 5.0
        step = 3.4
        nx, ny = int(ax // step), int(ay // step)
        for i in range(-nx, nx + 1):
            for j in range(-ny, ny + 1):
                hx, hy = i * step, j * step + (step / 2 if i % 2 else 0.0)
                if (hx / ax) ** 2 + (hy / ay) ** 2 <= 1.0:
                    lid = lid - cyl(sx_ + hx, sy_ + hy, -1, LID_T + 0.5, 0.9)

    # buttons
    if BTN_MODE == "flexure":
        lid = add_flexures(lid)
    else:
        # button guide tubes + counterbored holes
        for uv in (BOOT_UV, RESET_UV):
            x, y = B(*uv)
            z_btn = Z_SPLIT - BTN_H
            lid = lid + cyl(x, y, LID_T - 0.01, z_btn - PUSH_GAP - 1.0, PUSH_TUBE_OD / 2)
            lid = lid - cyl(x, y, -1, Z_SPLIT, PUSH_GUIDE_D / 2)
            rs = PUSH_CBORE_D / 2
            lid = lid - cyl(x, y, -1, 0.4, rs) - cyl(x, y, 0.4 - 0.001, 0.4 + (rs - PUSH_GUIDE_D / 2), rs, PUSH_GUIDE_D / 2)

    # module cradle (corner stops) at the top end
    mx0, mx1 = -MOD_W / 2 - 0.3, MOD_W / 2 + 0.3
    my1 = (Y_OUT - 0.2) if (JACK == "DB9" and DB9_FLUSH) else (Y_IN1 - 0.2)   # flange face
    my0 = my1 - MOD_L_IN - 0.2
    pcb_top = PORT_Z - MOD_DB9_CENTER
    pcb_bot = pcb_top - MOD_PCB_T
    lid = lid + box(mx0 - 1.2, mx1 + 1.2, my0 - 1.2, my0, LID_T - 0.01, pcb_bot)       # rear rail
    lid = lid + box(mx0 - 1.2, mx0, my0, my1, LID_T - 0.01, pcb_top + 1.0)              # side walls (low)
    lid = lid + box(mx1, mx1 + 1.2, my0, my1, LID_T - 0.01, pcb_top + 1.0)
    for sx in (-1, 1):
        # support pad runs right out to the side wall (no slot between them)
        lid = lid + box(sx * (MOD_W / 2 - 3.0) - 3.0 - (0.31 if sx < 0 else 0), sx * (MOD_W / 2 - 3.0) + 3.0 + (0.31 if sx > 0 else 0),
                        my0, my1, LID_T - 0.01, pcb_bot)
    # pockets for the DB9 shell tabs: their soldered stubs stick down under both side edges
    # (owner's photo) and would hold the board off the pads
    for sx in (-1, 1):
        ty = my1 - MOD_TAB_FROM_FLANGE
        lid = lid - box(sx * MOD_TAB_X - MOD_TAB_POCKET_W / 2, sx * MOD_TAB_X + MOD_TAB_POCKET_W / 2,
                        ty - MOD_TAB_POCKET_L / 2, ty + MOD_TAB_POCKET_L / 2,
                        pcb_bot - MOD_TAB_POCKET_D, pcb_bot + 0.1)
    # heat-set insert posts for the module's two mounting holes (header end corners, from the photo)
    for sx in (-1, 1):
        px, py = sx * MOD_HOLE_SPACING / 2, my1 - MOD_HOLE_FROM_FLANGE
        lid = lid + cyl(px, py, LID_T - 0.01, pcb_bot, MOD_POST_OD / 2)
        lid = lid - cyl(px, py, pcb_bot - MOD_INSERT_L - 0.6, pcb_bot + 0.1, MOD_INSERT_HOLE_D / 2)
    # backstop: full-width wall just behind the module's far edge
    # starts past the main board's edge clearance so it never sits under the main board
    lid = lid + box(mx0 - 1.2, mx1 + 1.2, max(my0 - MOD_BACKSTOP_T, Y_BTOP + CLR), my0, LID_T - 0.01, pcb_top + MOD_BACKSTOP_ABOVE_PCB)

    # lanyard tube
    lid = lid + lanyard_tube(LID_T - 0.01, Z_SPLIT)

    # snap fingers (both long sides)
    for sx in ((-1, 1) if CLOSURE in ("snaps", "both") else ()):
        for v in SNAP_V:
            yc = Y_B0 + v
            XI, XO = X_IN + wall_dx(sx, v), X_OUT + wall_dx(sx, v)
            xi, xo = XI + LAP_CLR * 0 , XI + LAP_CLR + FING_T - LAP_CLR
            xi = XI
            xo = XI + FING_T
            fx0, fx1 = (xi, xo) if sx > 0 else (-xo, -xi)
            lid = lid + box(fx0, fx1, yc - FING_W / 2, yc + FING_W / 2, Z_SPLIT - 0.01, Z_SPLIT + FING_H)
            zh = Z_SPLIT + 3.0
            pts = [(xo - 0.2, zh - HOOK), (xo, zh - HOOK), (xo + HOOK, zh), (xo + HOOK, zh + HOOK),
                   (xo, zh + 2 * HOOK), (xo - 0.2, zh + 2 * HOOK)]
            if sx < 0:
                pts = [(-px, pz) for px, pz in pts][::-1]
            lid = lid + prism_xz(pts, yc - HOOK_W / 2, yc + HOOK_W / 2)
            for sy in (-1, 1):
                y0 = yc + sy * FING_W / 2
                ya, yb = (y0, y0 + SLIT) if sy > 0 else (y0 - SLIT, y0)
                if sx > 0:
                    lid = lid - box(XI - 0.1, XO + 0.1, ya, yb, SLIT_DEPTH_Z, Z_SPLIT + 0.5)
                else:
                    lid = lid - box(-XO - 0.1, -XI + 0.1, ya, yb, SLIT_DEPTH_Z, Z_SPLIT + 0.5)

    if LIGHT_PIPE:
        lid = lid + lp_saddle() - lp_channel_cut()
    lid = lid - port_cutter() - usb_cutter() - lanyard_slot()
    return lid


# ============================ FRONT SHELL ============================
def build_front():
    z_lo = Z_LAP
    outer = slab(plan(WALL), z_lo, Z_TOP)
    interior = plan(0)
    lap_cut = plan(LAP_CLR + FING_T)
    sh = outer - slab(interior, z_lo - 1, Z_PLATE_IN) - slab(lap_cut, z_lo - 1, Z_SPLIT)

    # bezel window
    ox, oy = 0.0, Y_B0 + VA_CENTER_V
    sh = sh - slab(rrect(OPEN_W, OPEN_L, OPEN_R, ox, oy), Z_PLATE_IN - 1, Z_TOP + 1)

    # insert bosses
    for (x, y) in board_hole_xy():
        sh = sh + cyl(x, y, Z_PCB_F, Z_PLATE_IN + 0.01, BOSS_OD / 2)
    for (x, y) in board_hole_xy():
        if CLOSURE in ("screws", "both"):
            sh = sh - cyl(x, y, Z_PCB_F - 1, Z_PCB_F + INSERT_L + BORE_EXTRA, BOSS_HOLE_D / 2)
        else:
            sh = sh - cyl(x, y, Z_PCB_F - 1, Z_SPLIT + PEG_H + 0.5, PEG_D / 2 + 0.3)

    # microphone chimney
    mx, my = B(*MIC_UV)
    sh = sh + cyl(mx, my, Z_PCB_F + 0.2, Z_PLATE_IN + 0.01, MIC_TUBE_OD / 2)
    sh = sh - cyl(mx, my, Z_PCB_F, Z_TOP + 1, MIC_HOLE_D / 2)

    # lanyard tube
    sh = sh + lanyard_tube(Z_SPLIT, Z_PLATE_IN + 0.01)

    # latch recesses and windows
    for sx in ((-1, 1) if CLOSURE in ("snaps", "both") else ()):
        for v in SNAP_V:
            yc = Y_B0 + v
            XI, XO = X_IN + wall_dx(sx, v), X_OUT + wall_dx(sx, v)
            xa, xb = XI - 0.1, XI + FING_T + LAP_CLR
            if sx > 0:
                sh = sh - box(xa, xb, yc - FING_W / 2 - 0.3, yc + FING_W / 2 + 0.3, Z_SPLIT - 0.5, Z_SPLIT + FING_H + 0.3)
            else:
                sh = sh - box(-xb, -xa, yc - FING_W / 2 - 0.3, yc + FING_W / 2 + 0.3, Z_SPLIT - 0.5, Z_SPLIT + FING_H + 0.3)
            zh = Z_SPLIT + 3.0
            xf = XI + FING_T                      # finger outer face
            zfloor = zh + 2 * HOOK + 0.4
            def zc(xl):                              # ceiling follows the 45 degree hook flank
                return zh - HOOK - 0.15 + (xl - xf) + HOOK * 0 + 0.0
            x_a, x_b = xf - 0.1, XO + 0.1
            pts = [(x_a, zc(x_a)), (x_b, zc(x_b)), (x_b, zfloor), (x_a, zfloor)]
            if sx < 0:
                pts = [(-px, pz) for px, pz in pts][::-1]
            sh = sh - prism_xz(pts, yc - HOOK_W / 2 - 0.3, yc + HOOK_W / 2 + 0.3)

    sh = sh - port_cutter() - usb_cutter() - lanyard_slot()
    return sh


# ============================ PUSHERS ============================
def build_pusher():
    z_btn = Z_SPLIT - BTN_H
    tip = z_btn - PUSH_GAP
    rh = PUSH_CBORE_D / 2 - 0.7            # head radius: 0.7 mm radial gap to the seat = 0.7 mm travel
    rp = PUSH_PIN_D / 2
    head = cyl(0, 0, 0, 0.4, rh) + cyl(0, 0, 0.4 - 0.001, 0.4 + (rh - rp), rh, rp)
    pin = cyl(0, 0, 0.4 + (rh - rp) - 0.01, tip, rp)
    return head + pin


# ============================ FIT TEST ============================
def build_fittest():
    wall, h, base = 1.2, 3.0, 1.0
    ri = CASE_R_IN
    w, l = PCB_W + 2 * CLR, PCB_L + 2 * CLR
    cy = l / 2
    ring_o = rrect(w + 2 * wall, l + 2 * wall, ri + wall, 0, cy)
    ring_i = rrect(w, l, ri, 0, cy)
    ft = slab(ring_o - ring_i, 0, h)
    y0 = CLR  # board bottom edge in this local frame
    for (u, v) in HOLES:
        x, y = u - PCB_W / 2, y0 + v
        ft = ft + cyl(x, y, 0, base, 3.6) + cyl(x, y, 0, h + 1.0, (HOLE_D - 0.2) / 2)
        # web from pad to the ring
        sx = 1 if x > 0 else -1
        ft = ft + box(min(x, sx * (w / 2)), max(x, sx * (w / 2)), y - 1.5, y + 1.5, 0, base)
    # USB-C notch + marker bars for the button positions
    ft = ft - box(-USB_CUT_W / 2, USB_CUT_W / 2, -wall - 1, 0.01, base, h + 1)
    for (u, v) in (BOOT_UV, RESET_UV):
        ft = ft + cyl(u - PCB_W / 2, y0 + v, 0, base + 0.6, 1.0)
    return ft


# ============================ CHECKS ============================
def overhang_report(mesh, ang=45.0):
    """faces steeper than `ang` from vertical facing down, excluding the bed face (z == zmin)."""
    n = mesh.face_normals
    a = mesh.area_faces
    zmin = mesh.bounds[0][2]
    zc = mesh.triangles_center[:, 2]
    down = n[:, 2] < -math.sin(math.radians(ang)) - 1e-6
    bed = down & (zc < zmin + 0.01)
    over = down & ~bed
    flat = (n[:, 2] < -0.999) & ~bed
    return {"overhang_area_mm2": round(float(a[over].sum()), 2),
            "of_which_horizontal_mm2": round(float(a[flat].sum()), 2),
            "bed_contact_mm2": round(float(a[bed].sum()), 1)}


def flip_for_print(m):
    """front shell: rotate 180 deg about Y so the front face lies on the bed"""
    return m.rotate([0, 180, 0]).translate([0, 0, Z_TOP])


# ============================ PREVIEWS ============================
def envelopes():
    """dummy solids for the preview: board, battery, MAX3232 module, speaker (case coordinates)"""
    def bx(x0, x1, y0, y1, z0, z1):
        return trimesh.creation.box(extents=[x1 - x0, y1 - y0, z1 - z0],
                                    transform=trimesh.transformations.translation_matrix(
                                        [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]))
    env = {}
    env["board PCB"] = bx(-PCB_W / 2, PCB_W / 2, Y_B0, Y_B0 + PCB_L, Z_SPLIT, Z_PCB_F)
    tp_v0 = PCB_L - TP_TOP_FROM_TOP - TP_L
    env["LCD+touch"] = bx(-TP_W / 2, TP_W / 2, Y_B0 + tp_v0, Y_B0 + tp_v0 + TP_L, Z_PCB_F, Z_TP)
    env["back SMD"] = bx(-PCB_W / 2 + 4, PCB_W / 2 - 4, Y_B0 + 8, Y_B0 + PCB_L - 8, Z_SPLIT - SMD_H, Z_SPLIT)
    env["battery"] = bx(-BAT_W / 2, BAT_W / 2, Y_B0 + BAT_V0, Y_B0 + BAT_V0 + BAT_L,
                        Z_SPLIT - SMD_H - BAT_T, Z_SPLIT - SMD_H)
    pcb_top = PORT_Z - MOD_DB9_CENTER
    fy = (Y_OUT - 0.2) if (JACK == "DB9" and DB9_FLUSH) else (Y_IN1 - 0.2)
    env["MAX3232 module"] = bx(-MOD_W / 2, MOD_W / 2, fy - MOD_L_IN, fy,
                               pcb_top - MOD_PCB_T, pcb_top - MOD_PCB_T + MOD_H)
    if SPEAKER:
        sx_, sy_ = B(PCB_W / 2, SPK_V)
        env["speaker"] = bx(sx_ - SPK_W / 2, sx_ + SPK_W / 2, sy_ - SPK_L / 2, sy_ + SPK_L / 2,
                            LID_T, LID_T + SPK_T)
    return env


def _shade(mesh, light, base):
    n = mesh.face_normals
    lam = np.clip(n @ (np.asarray(light) / np.linalg.norm(light)), 0, 1)
    k = 0.35 + 0.65 * lam
    return np.clip(np.outer(k, base), 0, 1)


def _draw(ax, meshes, elev, azim):
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    az, el = math.radians(azim), math.radians(elev)
    view = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    light = view + np.array([-0.3, 0.2, 0.5])
    for mesh, base, alpha in meshes:
        tris = mesh.triangles
        vis = mesh.face_normals @ view > -0.02
        t = tris[vis]
        cols = _shade(mesh, light, base)[vis]
        depth = (t.mean(axis=1) @ view)
        o = np.argsort(depth)
        pc = Poly3DCollection(t[o], facecolors=np.c_[cols[o], np.full(len(o), alpha)], edgecolors="none")
        ax.add_collection3d(pc)
    ax.view_init(elev=elev, azim=azim)
    ax.set_box_aspect((X_OUT * 2, Y_OUT, Z_TOP))
    ax.set_xlim(-X_OUT, X_OUT); ax.set_ylim(0, Y_OUT); ax.set_zlim(0, Z_TOP)
    ax.set_axis_off()


def render_previews():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    back = to_tm(build_back())
    front = to_tm(build_front())
    env = envelopes()
    fig = plt.figure(figsize=(16, 9), dpi=110)
    ax1 = fig.add_subplot(121, projection="3d")
    _draw(ax1, [(front, np.array([0.30, 0.45, 0.80]), 1.0), (back, np.array([0.85, 0.85, 0.88]), 1.0)], 28, -62)
    ax1.set_title("assembled, front / bezel side (blue = front shell, grey = back shell)")
    ax2 = fig.add_subplot(122, projection="3d")
    _draw(ax2, [(front, np.array([0.30, 0.45, 0.80]), 1.0), (back, np.array([0.85, 0.85, 0.88]), 1.0)], 28, 118)
    ax2.set_title("assembled, back side (DB9 end at the far edge, USB-C end near)")
    fig.suptitle(f"WLC console case  {2*X_OUT:.1f} x {Y_OUT:.1f} x {Z_TOP:.1f} mm", fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "preview_assembled.png"))
    plt.close(fig)

    # cross sections: long section at X = 0 and cross section at Y through the battery
    fig, axs = plt.subplots(1, 2, figsize=(17, 8), dpi=110, gridspec_kw={"width_ratios": [2.4, 1]})
    def sect(mesh, origin, normal):
        p = mesh.section(plane_origin=origin, plane_normal=normal)
        return [] if p is None else p.discrete
    colors = {"front shell": "#3355bb", "back shell": "#555555"}
    envcol = {"board PCB": "#2a9d3a", "LCD+touch": "#111111", "back SMD": "#7fbf7f", "battery": "#e08a00",
              "MAX3232 module": "#aa22aa", "speaker": "#cc2222"}
    ycut = Y_B0 + BAT_V0 + BAT_L / 2
    for ax, (origin, normal, ix) in zip(axs, [([0, 0, 0], [1, 0, 0], (1, 2)), ([0, ycut, 0], [0, 1, 0], (0, 2))]):
        for nm, m in (("front shell", front), ("back shell", back)):
            for poly in sect(m, origin, normal):
                ax.fill(poly[:, ix[0]], poly[:, ix[1]], color=colors[nm], alpha=0.55, lw=0.8, ec=colors[nm])
        for nm, m in env.items():
            for poly in sect(m, origin, normal):
                ax.fill(poly[:, ix[0]], poly[:, ix[1]], color=envcol[nm], alpha=0.35, lw=0.8, ec=envcol[nm], label=nm)
        ax.set_aspect("equal"); ax.grid(alpha=0.2)
        h, l = ax.get_legend_handles_labels()
        d = dict(zip(l, h)); ax.legend(d.values(), d.keys(), fontsize=8, loc="upper right")
    axs[0].set_xlabel("Y (mm), USB-C end at 0, DB9 end at right"); axs[0].set_ylabel("Z (mm), 0 = outer back face")
    axs[0].set_title("section at X = 0 (centre line)")
    axs[1].set_xlabel("X (mm)"); axs[1].set_ylabel("Z (mm)")
    axs[1].set_title(f"section at Y = {ycut:.0f} (through battery)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "preview_section.png"))
    plt.close(fig)


def plate_layout(parts):
    """Place print-ready meshes side by side on the plate, centred, 10 mm apart."""
    gap = 10.0
    placed = []
    widths = [p.extents[0] for _, p in parts]
    total = sum(widths) + gap * (len(parts) - 1)
    x = PLATE_W / 2 - total / 2
    for (name, mesh), w in zip(parts, widths):
        m = mesh.copy()
        b = m.bounds
        m.apply_translation([x - b[0][0], PLATE_D / 2 - (b[0][1] + b[1][1]) / 2, -b[0][2]])
        placed.append((name, m))
        x += w + gap
    return placed


def build_variant(variant):
    global CLOSURE
    CLOSURE = variant
    out = os.path.join(OUT, variant)
    os.makedirs(out, exist_ok=True)
    back = build_back()
    front = build_front()
    fit = build_fittest()
    parts = {
        "back_shell": back,
        "front_shell": flip_for_print(front),
    }
    if BTN_MODE == "pusher":
        boot = build_pusher()
        parts["pusher_boot"] = boot
        parts["pusher_reset"] = boot
    parts["fittest"] = fit
    parts["flex_test"] = build_flex_test()
    if LIGHT_PIPE:
        parts["light_pipe"] = build_light_pipe(in_case=False)
    rep = {"closure": variant}
    meshes = []
    for name, m in parts.items():
        tm = to_tm(m)
        tm.export(os.path.join(out, f"wlc_{variant}_{name}.stl"))
        r = overhang_report(tm)
        r["volume_mm3"] = round(float(tm.volume), 0)
        r["size_mm"] = [round(float(v), 2) for v in tm.extents]
        r["watertight"] = bool(tm.is_watertight)
        rep[name] = r
        meshes.append((name, tm))
    # one 3MF with every part laid out on the plate
    # The fit-test frame is a separate test print, so it stays out of the case 3MF.
    scene = trimesh.Scene()
    for name, m in plate_layout([(n, m) for n, m in meshes if n not in ("fittest", "flex_test")]):
        scene.add_geometry(m, node_name=name, geom_name=name)
    with open(os.path.join(out, f"wlc_case_{variant}.3mf"), "wb") as f:
        f.write(trimesh.exchange.threemf.export_3MF(scene))
    rep["case_outer_mm"] = [round(2 * X_OUT, 2), round(Y_OUT, 2), round(Z_TOP, 2)]
    rep["z_levels"] = {"lid_inner": LID_T, "split_pcb_back": Z_SPLIT, "pcb_front": Z_PCB_F,
                       "tp_front": Z_TP, "plate_inner": Z_PLATE_IN, "top": Z_TOP}
    if variant in ("screws", "both"):
        screw_len = (Z_SPLIT - (1.2 if CSK else CBORE_DEPTH)) + PCB_T + INSERT_L - 0.5
        rep["screw_length_needed_mm"] = round(screw_len, 1)
    with open(os.path.join(out, "report.json"), "w") as f:
        json.dump(rep, f, indent=1)
    return back, front, rep


def main():
    reports = {}
    last = None
    for v in VARIANTS:
        back, front, rep = build_variant(v)
        reports[v] = rep
        last = (back, front)
    with open(os.path.join(OUT, "report.json"), "w") as f:
        json.dump(reports, f, indent=1)
    # previews from the last variant built
    back, front = last
    asm = {"back": to_tm(back), "front": to_tm(front)}
    for k, v in asm.items():
        v.export(os.path.join(OUT, f"_asm_{k}.stl"))
    render_previews()
    for k in ("back", "front"):
        os.remove(os.path.join(OUT, f"_asm_{k}.stl"))
    print(json.dumps(reports, indent=1))


if __name__ == "__main__":
    main()
