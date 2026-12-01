"""Third Most Trusted Bank -> assets/models/bank.glb   (owner: rj-street)

    py tools/blender/build.py bank

The bank's own pieces: green-marble floor and vault plating, the facade sign, the teller line, lobby
furniture (benches, check desk, stanchions, rug, floor seal, ATM), the vault door, vault shelving and
the loot you bag (cash pallets, gold carts, deposit boxes, the server drive). The game places them
from levels/bank.tmj: floors by tile name, the vault door by door id, loot by prop type
(loot_cash / loot_gold / loot_box / loot_drive) and everything else from the `decor` layer
(src/view/street.ts). Generic furniture (desks, chairs, plants, filing cabinets) comes from props.glb.

Conventions (same as the kit): Blender Z-up, front = -Y (= glTF +Z = south on the map), pivot at the
centre of the footprint on the floor, footprint in whole cells (rj_cells). Loot pieces have a child
`<piece>_loot` that the game hides once it's bagged.
Style: green marble and brass (the bank's accent). No red (danger only), no amber hatch.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rj

pieces = []


def P(name, cells=(1, 1), note="", elev=35, azim=-30, kind="prop"):
    p = rj.Piece(name, kind=kind, cells=cells, note=note)
    p.view = dict(elev=elev, azim=azim)
    pieces.append(p)
    return p


# ---- floors -----------------------------------------------------------------------------
p = P("floor_bank", note="lobby floor: white marble slab, green diamonds where four slabs meet (tile name floor_bank)", elev=60)
p.quad([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)], "FloorMarble")
for cx in (-0.5, 0.5):                  # green diamonds at the corners: one whole diamond where 4 slabs meet
    for cy in (-0.5, 0.5):
        q = [(cx, cy - 0.16), (cx + 0.16, cy), (cx, cy + 0.16), (cx - 0.16, cy)]
        q = [(max(-0.5, min(0.5, x)), max(-0.5, min(0.5, y))) for x, y in q]
        p.face([(x, y, 0.002) for x, y in q], "MarbleGreen")

p = P("floor_vault", note="vault floor: dark steel plate with seams, 1 m (tile name floor_vault)", elev=60)
p.quad([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)], "SteelDark")
for a in (-0.49, 0.47):
    p.box(a, -0.5, 0.0, a + 0.02, 0.5, 0.003, "Steel", bottom=True)
    p.box(-0.5, a, 0.0, 0.5, a + 0.02, 0.003, "Steel", bottom=True)

# ---- facade ------------------------------------------------------------------------------
p = P("sign_bank", cells=(9, 1), note="'THIRD MOST TRUSTED BANK' fascia, 9 m wide, on the front wall's south face above "
      "the door (pivot = door cell centre, sign at 2.45-3.25 m)", elev=10, azim=-15)
SY = -0.14
p.box(-4.4, SY - 0.08, 2.45, 4.4, SY, 3.25, "MarbleGreenDark", bottom=True)
p.box(-4.45, SY - 0.1, 2.42, 4.45, SY - 0.02, 2.47, "Brass", bottom=True)
p.box(-4.45, SY - 0.1, 3.23, 4.45, SY - 0.02, 3.28, "Brass", bottom=True)
rj.text_into(p, "THIRD MOST TRUSTED BANK", 0.4, 0.03, "Brass", loc=(0, SY - 0.1, 2.75))
rj.text_into(p, "EST. 1931", 0.14, 0.01, "Cream", loc=(0, SY - 0.09, 2.53))

p = P("bank_lantern", note="brass wall lantern on a short post, flanks the front door on the sidewalk (not solid)")
p.cyl(0, 0, 0, 0.1, 0.16, "MarbleGreenDark", seg=8)
p.cyl(0, 0, 0.1, 2.1, 0.04, "Brass", seg=6)
p.cbox(0, 0, 2.1, 0.26, 0.26, 0.04, "Brass")
p.cbox(0, 0, 2.14, 0.2, 0.2, 0.32, "Sodium")
p.cyl(0, 0, 2.46, 2.6, 0.17, "Brass", seg=4, r2=0.02)

p = P("entry_mat", cells=(3, 2), note="green entrance mat with a brass edge, inside the front door (flat, walk over it)", elev=60)
p.box(-1.4, -0.9, 0, 1.4, 0.9, 0.012, "VelvetGreen")
p.box(-1.45, -0.95, 0, 1.45, 0.95, 0.008, "Brass")

# ---- lobby -------------------------------------------------------------------------------


def counter_body(p, glass=True):
    """1 m of teller counter: green marble front (south), white top, brass trim; glass partition above."""
    p.box(-0.5, -0.32, 0.0, 0.5, 0.3, 1.05, "MarbleGreen")
    p.box(-0.5, -0.34, 0.0, 0.5, -0.3, 0.1, "MarbleGreenDark")           # kick plinth
    p.box(-0.52, -0.4, 1.05, 0.52, 0.34, 1.11, "White", bottom=True)      # marble top
    p.box(-0.52, -0.41, 1.0, 0.52, -0.39, 1.05, "Brass", bottom=True)      # brass band
    for x in (-0.25, 0.25):                                              # fluted front panels
        p.box(x - 0.18, -0.335, 0.2, x + 0.18, -0.32, 0.9, "MarbleGreenDark", skip=('+y',), bottom=True)
    p.box(-0.5, 0.3, 0.72, 0.5, 0.5, 0.76, "WoodDark", bottom=True)        # staff-side shelf
    if glass:
        p.box(-0.5, -0.02, 1.11, -0.46, 0.02, 2.1, "Brass", bottom=True)
        p.box(-0.5, -0.02, 2.06, 0.5, 0.02, 2.1, "Brass", bottom=True)
        p.box(-0.46, -0.006, 1.32, 0.5, 0.006, 2.06, "Glass", skip=('-x', '+x', '-z', '+z'), bottom=True)
        p.box(-0.46, -0.02, 1.11, 0.5, 0.02, 1.15, "Brass", bottom=True)
        p.box(-0.46, -0.02, 1.28, 0.5, 0.02, 1.32, "Brass", bottom=True)


p = P("teller_window", note="one teller window: 1 m of marble counter with a brass-framed glass screen; customers on "
      "the south side. Place in a row (decor rects, cover)")
counter_body(p)
p.cbox(0.0, 0.0, 1.15, 0.24, 0.05, 0.12, "Brass")                         # cash tray slot
p.cbox(0.15, 0.4, 0.76, 0.32, 0.12, 0.22, "Black")                         # monitor
p.cbox(0.15, 0.335, 0.8, 0.28, 0.01, 0.16, "Screen")
p.cbox(-0.2, 0.4, 0.76, 0.2, 0.14, 0.03, "Paper")

p = P("teller_window_bell", note="teller window with a brass bell and a little 'NEXT WINDOW' plaque (variety)")
counter_body(p)
p.cyl(0.25, -0.2, 1.11, 1.14, 0.06, "Brass", seg=8)
p.cyl(0.25, -0.2, 1.14, 1.2, 0.05, "Brass", seg=8, r2=0.01)
p.box(-0.3, -0.24, 1.11, 0.02, -0.2, 1.24, "Brass", bottom=True)
rj.text_into(p, "NEXT WINDOW", 0.035, 0.004, "Black", loc=(-0.14, -0.245, 1.16))
p.cbox(0.15, 0.4, 0.76, 0.32, 0.12, 0.22, "Black")
p.cbox(0.15, 0.335, 0.8, 0.28, 0.01, 0.16, "Screen")

p = P("teller_end", note="counter end without glass (next to the staff gate)")
counter_body(p, glass=False)
p.cbox(-0.2, -0.05, 1.11, 0.3, 0.22, 0.03, "Paper")

p = P("bank_bench", cells=(2, 1), note="lobby bench: dark wood slats on brass legs, faces south")
for x in (-0.85, 0.85):
    p.box(x - 0.04, -0.2, 0, x + 0.04, 0.2, 0.42, "Brass")
p.box(-0.95, -0.24, 0.42, 0.95, 0.24, 0.48, "WoodDark")
for k in range(4):
    p.box(-0.95, 0.24 - k * 0.0, 0.52 + k * 0.1, 0.95, 0.28, 0.58 + k * 0.1, "WoodDark", bottom=True)
p.box(-0.95, 0.24, 0.48, 0.95, 0.28, 0.9, "Wood")

p = P("check_desk", cells=(2, 1), note="standing island for deposit slips: marble top, brass pens on chains")
p.box(-0.85, -0.3, 0, 0.85, 0.3, 0.98, "MarbleGreenDark")
p.box(-0.95, -0.4, 0.98, 0.95, 0.4, 1.04, "White")
p.box(-0.86, -0.31, 0.0, 0.86, 0.31, 0.08, "Brass")
for x in (-0.55, 0.0, 0.55):
    p.cbox(x, -0.18, 1.04, 0.24, 0.16, 0.004, "Paper")
    p.cbox(x + 0.18, -0.2, 1.04, 0.02, 0.14, 0.02, "Brass")
for x in (-0.55, 0.55):
    p.cbox(x, 0.2, 1.04, 0.3, 0.2, 0.08, "Brass")                         # slip holders
    p.cbox(x, 0.2, 1.06, 0.26, 0.17, 0.07, "Paper")

p = P("stanchion", note="brass queue post with a green velvet rope to the next post 1 m east (+X); "
      "a point, not solid")
p.cyl(0, 0, 0, 0.04, 0.16, "Brass", seg=8)
p.cyl(0, 0, 0.04, 0.95, 0.03, "Brass", seg=6)
p.cyl(0, 0, 0.95, 1.02, 0.05, "Brass", seg=8)
for i in range(6):
    a0, a1 = i / 6, (i + 1) / 6
    z0 = 0.9 - 0.18 * math.sin(math.pi * a0)
    z1 = 0.9 - 0.18 * math.sin(math.pi * a1)
    p.box(a0, -0.025, min(z0, z1) - 0.025, a1, 0.025, max(z0, z1) + 0.015, "VelvetGreen", bottom=True)

p = P("stanchion_end", note="the last brass post of a queue line (no rope)")
p.cyl(0, 0, 0, 0.04, 0.16, "Brass", seg=8)
p.cyl(0, 0, 0.04, 0.95, 0.03, "Brass", seg=6)
p.cyl(0, 0, 0.95, 1.02, 0.05, "Brass", seg=8)

p = P("queue_sign", note="'PLEASE WAIT HERE' sign on a brass stand (a point)")
p.cyl(0, 0, 0, 0.03, 0.16, "Brass", seg=8)
p.cyl(0, 0, 0.03, 1.2, 0.02, "Brass", seg=6)
p.box(-0.25, -0.03, 1.2, 0.25, 0.0, 1.55, "MarbleGreenDark", bottom=True)
p.box(-0.26, -0.035, 1.19, 0.26, -0.025, 1.56, "Brass", bottom=True)
rj.text_into(p, "PLEASE", 0.07, 0.006, "Brass", loc=(0, -0.04, 1.42))
rj.text_into(p, "WAIT HERE", 0.06, 0.006, "Brass", loc=(0, -0.04, 1.31))

p = P("rug_bank", cells=(4, 3), note="lobby rug: green velvet with a brass border (flat, walk over it)", elev=60)
p.box(-1.9, -1.4, 0, 1.9, 1.4, 0.01, "VelvetGreen")
p.box(-2.0, -1.5, 0, 2.0, 1.5, 0.007, "Brass")
p.box(-1.6, -1.1, 0.01, 1.6, 1.1, 0.012, "MarbleGreenDark", bottom=True)

p = P("floor_seal", cells=(3, 3), note="brass bank seal set into the lobby floor, '3RD' (flat)", elev=70)
p.cyl(0, 0, 0, 0.006, 1.3, "Brass", seg=24)
p.cyl(0, 0, 0.006, 0.009, 1.15, "MarbleGreenDark", seg=24)
p.cyl(0, 0, 0.009, 0.012, 0.95, "Brass", seg=24)
p.cyl(0, 0, 0.012, 0.014, 0.88, "MarbleGreen", seg=24)
rj.text_into(p, "3RD", 0.55, 0.004, "Brass", loc=(0, -0.2, 0.014), rx=0)

p = P("atm", note="ATM in a green marble surround, back against a wall, screen facing south")
p.box(-0.42, -0.1, 0, 0.42, 0.45, 2.0, "MarbleGreenDark")
p.box(-0.32, -0.32, 0.0, 0.32, 0.0, 1.1, "SteelDark")
p.box(-0.32, -0.36, 1.0, 0.32, 0.0, 1.06, "Steel", bottom=True)
p.box(-0.3, -0.12, 1.06, 0.3, 0.0, 1.5, "SteelDark", bottom=True)
p.box(-0.2, -0.125, 1.18, 0.2, -0.115, 1.44, "Screen", bottom=True)
p.box(-0.18, -0.36, 1.06, 0.06, -0.12, 1.1, "Black", bottom=True)
rj.text_into(p, "CASH", 0.09, 0.008, "Brass", loc=(0, -0.11, 1.7))
p.box(-0.42, -0.12, 1.62, 0.42, -0.1, 1.86, "Brass", bottom=True, skip=('+y',))

p = P("brass_lamp", note="brass standing lamp with a warm shade (desks, lobby corners; a point)")
p.cyl(0, 0, 0, 0.03, 0.18, "Brass", seg=8)
p.cyl(0, 0, 0.03, 1.45, 0.025, "Brass", seg=6)
p.cyl(0, 0, 1.35, 1.7, 0.24, "Sodium", seg=8, r2=0.14)

p = P("wall_clock", note="brass wall clock on a short bracket, mounted high; back to a wall (a point)")
p.box(-0.04, 0.0, 2.3, 0.04, 0.2, 2.36, "Brass", bottom=True)
p.cyl(0, 2.2, -0.06, 0.0, 0.3, "Brass", seg=16, axis="y")
p.cyl(0, 2.2, -0.075, -0.06, 0.26, "White", seg=16, axis="y")

# ---- vault -------------------------------------------------------------------------------
p = P("door_vault", cells=(3, 1), kind="door", note="vault door for a 1-cell doorway in an east-west wall: round "
      "steel door, 2.1 m, in a frame on the wall's south face; child 'door_vault_leaf' hinges at x=-1.05 "
      "(rotate about Y to open, like the kit doors)", elev=20, azim=-25)
FY = -0.5                                                                  # the wall's south face
p.box(-1.45, FY - 0.08, 0, 1.45, FY, 0.12, "Steel")                        # sill
for s in (-1, 1):
    p.box(min(s * 1.45, s * 1.2), FY - 0.08, 0, max(s * 1.45, s * 1.2), FY, 2.45, "Steel")
p.box(-1.45, FY - 0.08, 2.3, 1.45, FY, 2.5, "Steel", bottom=True)
# the doorway itself (the game skips the kit's wooden doorway frame for vault doors): steel jambs
# through the wall's depth and the wall above the opening, capped like every wall
for s_ in (-1, 1):
    p.box(min(s_ * 0.5, s_ * 0.38), -0.5, 0, max(s_ * 0.5, s_ * 0.38), 0.5, 2.3, "Steel")
p.box(-0.5, -0.5, 2.3, 0.5, 0.5, 3.0, {'+z': "WallCap", '*': "Plaster"})
p.box(-0.38, -0.5, 2.2, 0.38, 0.5, 2.3, "Steel", bottom=True)
for z in (0.55, 1.75):                                                     # hinge drums on the frame
    p.cyl(-1.12, FY - 0.25, z, z + 0.3, 0.09, "Steel", seg=8)
L = p.child("door_vault_leaf", pivot=(-1.05, FY - 0.25, 0))
R, ZC = 1.05, 1.2
L.cyl(R, ZC, -0.25, 0.25, R, "Safe", seg=20, axis='y')            # the disc (local y = through)
L.cyl(R, ZC, -0.27, -0.25, R * 0.82, "SteelDark", seg=20, axis='y')
L.cyl(R, ZC, -0.32, -0.27, 0.22, "Steel", seg=12, axis='y')     # hub
for k in range(3):                                                         # spoked wheel
    a = k * math.pi / 3
    L.box(R - 0.5 * math.cos(a) - 0.03, -0.37, ZC - 0.5 * math.sin(a) - 0.03,
          R + 0.5 * math.cos(a) + 0.03, -0.3, ZC + 0.5 * math.sin(a) + 0.03, "Steel", bottom=True)
for k in range(8):                                                         # locking bolts on the rim
    a = k * math.pi / 4
    L.cbox(R + 0.92 * math.cos(a), -0.27, ZC + 0.92 * math.sin(a) - 0.05, 0.1, 0.05, 0.1, "Brass")


p = P("vault_shelf", note="steel vault shelving, 2 m, with banded cash boxes; back against a wall (decor, solid)")
for x in (-0.46, 0.43):
    p.box(x, -0.05, 0, x + 0.03, 0.45, 2.0, "Steel")
for z in (0.1, 0.7, 1.3, 1.9):
    p.box(-0.48, -0.05, z, 0.48, 0.45, z + 0.03, "SteelDark", bottom=True)
for z, n in ((0.13, 3), (0.73, 2), (1.33, 3)):
    for k in range(n):
        x = -0.3 + k * 0.3 if n == 3 else -0.15 + k * 0.3
        p.cbox(x, 0.18, z, 0.24, 0.3, 0.2, "SteelDark")
        p.cbox(x, 0.03, z + 0.06, 0.12, 0.02, 0.06, "Brass")

p = P("loot_cash", note="cash on a steel pallet cart (prop type loot_cash: a medium bag); child 'loot_cash_loot' "
      "is the cash (hidden once bagged)")
p.box(-0.42, -0.42, 0.08, 0.42, 0.42, 0.16, "SteelDark")
for x in (-0.36, 0.36):
    for y in (-0.36, 0.36):
        p.cyl(x, y, 0, 0.08, 0.05, "Rubber", seg=6)
C = p.child("loot_cash_loot")
for i in range(3):
    for j in range(3):
        for k in range(3 - (1 if (i + j) % 2 else 0)):
            cx, cy, z = -0.25 + i * 0.25, -0.25 + j * 0.25, 0.16 + k * 0.13
            C.cbox(cx, cy, z, 0.22, 0.22, 0.12, "Cash")
            C.cbox(cx, cy, z + 0.04, 0.225, 0.06, 0.04, "Paper")

p = P("loot_gold", note="gold bars stacked on a steel cart (prop type loot_gold: a heavy bag); child "
      "'loot_gold_loot' is the gold")
p.box(-0.42, -0.36, 0.08, 0.42, 0.36, 0.16, "SteelDark")
for x in (-0.36, 0.36):
    for y in (-0.3, 0.3):
        p.cyl(x, y, 0, 0.08, 0.05, "Rubber", seg=6)
p.box(0.36, -0.36, 0.16, 0.42, 0.36, 0.95, "Steel")                       # push handle
G = p.child("loot_gold_loot")
for layer, n in enumerate((4, 3, 2)):
    for i in range(n):
        for j in range(2):
            cx = -0.27 + layer * 0.09 + i * 0.18
            cy = -0.14 + j * 0.28
            G.cbox(cx, cy, 0.16 + layer * 0.07, 0.15, 0.24, 0.07, "Gold")

p = P("deposit_wall", note="a 1 m bay of safe-deposit boxes, 2.2 m tall, back against a wall (decor, solid)")
p.box(-0.5, 0.0, 0, 0.5, 0.45, 2.2, "SteelDark")
for r in range(6):
    for c in range(3):
        x0 = -0.46 + c * 0.31
        z0 = 0.12 + r * 0.34
        p.box(x0, -0.015, z0, x0 + 0.29, 0.0, z0 + 0.31, "Brass", bottom=True, skip=('+y',))
        p.box(x0 + 0.12, -0.03, z0 + 0.13, x0 + 0.17, -0.015, z0 + 0.18, "Black", bottom=True)

p = P("loot_box", note="a deposit-box bay with one marked box worth taking (prop type loot_box: light); child "
      "'loot_box_loot' is that box's door and contents (hidden once bagged, leaving the empty slot)")
p.box(-0.5, 0.0, 0, 0.5, 0.45, 2.2, "SteelDark")
for r in range(6):
    for c in range(3):
        if (r, c) in ((2, 1), (3, 1)):
            continue
        x0 = -0.46 + c * 0.31
        z0 = 0.12 + r * 0.34
        p.box(x0, -0.015, z0, x0 + 0.29, 0.0, z0 + 0.31, "Brass", bottom=True, skip=('+y',))
        p.box(x0 + 0.12, -0.03, z0 + 0.13, x0 + 0.17, -0.015, z0 + 0.18, "Black", bottom=True)
p.box(-0.15, 0.0, 0.8, 0.15, 0.02, 1.42, "Black", bottom=True)            # the empty slot behind
B = p.child("loot_box_loot")
B.box(-0.15, -0.03, 0.8, 0.15, 0.0, 1.42, "Gold", bottom=True)
B.box(-0.13, -0.045, 0.82, 0.13, -0.03, 1.4, "MarbleGreenDark", bottom=True)
B.cbox(0.0, -0.05, 1.08, 0.06, 0.02, 0.06, "Ok")

p = P("server_rack", note="server rack, 2 m, blinking LEDs, back against a wall (decor, solid)")
p.box(-0.32, -0.3, 0, 0.32, 0.4, 2.0, "Black")
p.box(-0.3, -0.31, 0.1, 0.3, -0.3, 1.9, "SteelDark", bottom=True, skip=('+y',))
for k in range(9):
    z = 0.2 + k * 0.19
    p.box(-0.26, -0.33, z, 0.26, -0.31, z + 0.12, "Black", bottom=True)
    p.box(0.14, -0.335, z + 0.04, 0.17, -0.33, z + 0.07, "Ok" if k % 3 else "Screen", bottom=True)

p = P("loot_drive", note="server rack with the drive you came for (prop type loot_drive: light); child "
      "'loot_drive_loot' is the glowing drive caddy")
p.box(-0.32, -0.3, 0, 0.32, 0.4, 2.0, "Black")
p.box(-0.3, -0.31, 0.1, 0.3, -0.3, 1.9, "SteelDark", bottom=True, skip=('+y',))
for k in range(9):
    if k == 4:
        continue
    z = 0.2 + k * 0.19
    p.box(-0.26, -0.33, z, 0.26, -0.31, z + 0.12, "Black", bottom=True)
    p.box(0.14, -0.335, z + 0.04, 0.17, -0.33, z + 0.07, "Ok", bottom=True)
D = p.child("loot_drive_loot")
D.box(-0.26, -0.36, 0.96, 0.26, -0.3, 1.1, "Steel", bottom=True)
D.box(-0.2, -0.365, 0.99, 0.2, -0.36, 1.07, "Screen", bottom=True)

p = P("cash_trolley", note="cash-in-transit trolley with grey sacks (loading bay decor, solid, cover)")
p.box(-0.4, -0.3, 0.1, 0.4, 0.3, 0.16, "Steel")
for x in (-0.34, 0.34):
    for y in (-0.24, 0.24):
        p.cyl(x, y, 0, 0.1, 0.05, "Rubber", seg=6)
p.box(-0.42, 0.26, 0.16, 0.42, 0.3, 1.0, "Steel")
for x, y, h in ((-0.18, -0.08, 0.42), (0.18, -0.05, 0.36), (0.0, 0.12, 0.3)):
    p.cbox(x, y, 0.16, 0.3, 0.28, h, "BagCanvas")

p = P("bank_partition", note="low marble half-wall with a brass rail, 1 m (loan-desk area divider; decor, solid, cover)")
p.box(-0.5, -0.12, 0, 0.5, 0.12, 0.95, "MarbleGreen")
p.box(-0.52, -0.15, 0.95, 0.52, 0.15, 1.0, "White")
p.box(-0.5, -0.03, 1.0, 0.5, 0.03, 1.08, "Brass", bottom=True)

rj.finish("bank", pieces)
