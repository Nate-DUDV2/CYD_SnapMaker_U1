# Case for the CYD U1 project: Sunton / DIYmalls 5 inch ESP32-8048S050C, power switch behind it, SD card in the bottom edge, USB-C on the left.
# Run:  & "C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe" build_case.py
# Seen from the front: X left to right, Y bottom to top, Z up to the screen. 0,0,0 = inside bottom left corner of the floor.
import math
import os
import FreeCAD as App
import Part, MeshPart
from FreeCAD import Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

# ---------- seller's drawing: board 137 x 84, glass 121 x 76, holes 3.5 in and 3.2 across; the rest from their photos. Not checked with calipers ----------
PCB = (137.0, 84.0, 1.6)
HOLE_X, HOLE_Y = 3.5, 3.5         # screw holes from the edges, 130 x 77 apart
GLASS_X, GLASS_L, GLASS_Y, GLASS_W = 8.0, 121.0, 4.4, 76.0
SEE_X, SEE_L, SEE_Y, SEE_W = 14.5, 108.0, 12.5, 64.8      # lit area, its place read from a photo
STACK, REAL, PARTS = 6.2, 5.3, 6.0      # glass front to board front: most there is room for / same as the 7 inch; tallest part on the back
SD_X = 85.1                       # from the USB end, bottom edge
USB_Y, PWR_Y = 42.0, 23.3                               # left edge, from the bottom
SW_HOLE, SW_NUT, SW_DEEP = 12.8, 18.7, 26.0             # 12 mm push switch with nut
# ---------------------------------------------------------------------------
WALL, FLOOR, LID, ROUND = 3.0, 3.0, 4.0, 8.0
PILOT, CLEAR, POST = 3.5, 4.5, 9.5            # lid screws 8-32 x 1/2
h = POST / 2
LIP, PLAY = 1.6, 0.2              # lid over the edge of the glass; gap so the lid never presses the touch screen
GX, GY = 1.2, POST + 1.7
IX, IY, IZ = GX + PCB[0] + 1.2, PCB[1] + 2 * GY, 25.5
ZF = IZ + LID - LIP - PLAY - STACK
ZG = ZF + REAL                    # front of the glass
ZB = ZF - PCB[2]                  # back of the board


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, x, y, z, hh, ax=V(0, 0, 1)):
    return Part.makeCylinder(r, hh, V(x, y, z), ax)


def shell(z0, z1):
    s = box(-WALL, -WALL, z0, IX + WALL, IY + WALL, z1)
    return s.makeFillet(ROUND, [e for e in s.Edges if abs(e.Vertexes[0].Z - e.Vertexes[1].Z) > 1])


SCREWS = [(x, y) for x in (h, IX - h) for y in (h, IY - h)]
HOLES = [(GX + x, GY + y) for x in (HOLE_X, PCB[0] - HOLE_X) for y in (HOLE_Y, PCB[1] - HOLE_Y)]

# ================= BOX =================
b = shell(-FLOOR, IZ).cut(box(0, 0, 0, IX, IY, IZ + 1))
for x, y in SCREWS:
    b = b.fuse(box(-0.5 if x < 20 else x - h, -0.5 if y < 20 else y - h, -0.5, x + h if x < 20 else IX + 0.5, y + h if y < 20 else IY + 0.5, IZ))
b = b.cut(Part.makeCompound([cyl(PILOT / 2, x, y, IZ - 11, 11.1) for x, y in SCREWS]))
# switch: left end, above the USB-C, where the board only has small parts
KY, KZ = GY + 68.5, 9.6
b = b.cut(cyl(SW_HOLE / 2, -WALL - 1, KY, KZ, WALL + 2, V(1, 0, 0)))
# 5 V wire in, for the switch, and an opening right at the 5 V plug so its wires can bend
WY = GY + 23.3
b = b.cut(cyl(3.0, -WALL - 1, WY, 6.5, WALL + 2, V(1, 0, 0))).cut(box(-WALL - 1, GY + PWR_Y - 6, ZB - 6, 1, GY + PWR_Y + 6, ZB + 0.5))
# USB-C: left end
UY, UZ = GY + USB_Y, ZB - 1.6
b = b.cut(box(-WALL - 1, UY - 6.75, UZ - 4, 1, UY + 6.75, UZ + 4))
# SD card: finger opening in the bottom edge, up to the lid
sx = GX + SD_X
b = b.cut(box(sx - 12.5, -WALL - 1, 12, sx + 12.5, 1, IZ + 1))
# air slots: top, bottom and by the WiFi chip on the right
for i in range(12):
    b = b.cut(box(IX / 2 - 45 + i * 8, IY - 1, 5, IX / 2 - 43 + i * 8, IY + WALL + 1, 20))
for x in [18 + i * 8 for i in range(7)] + [106, 114, 122]:
    b = b.cut(box(x, -WALL - 1, 5, x + 2, 1, 20))
for i in range(7):
    b = b.cut(box(IX - 1, IY / 2 - 25 + i * 8, 7, IX + WALL + 1, IY / 2 - 23 + i * 8, 22))
b = b.removeSplitter()

# ================= LID =================
W0, W1, D0, D1 = GX + SEE_X - 1.3, GX + SEE_X + SEE_L + 1.3, GY + SEE_Y - 1.3, GY + SEE_Y + SEE_W + 1.3


def loop(e, z):
    return Part.makePolygon([V(W0 - e, D0 - e, z), V(W1 + e, D0 - e, z), V(W1 + e, D1 + e, z), V(W0 - e, D1 + e, z), V(W0 - e, D0 - e, z)])


lid = shell(IZ, IZ + LID)
SEAT = ZF + 2.2                   # where the screw heads sit, so a 6 mm screw still fills the nut
pocket = box(GX + GLASS_X - 0.5, GY + GLASS_Y - 1, ZF - 1, GX + GLASS_X + GLASS_L + 0.5, GY + GLASS_Y + GLASS_W + 1, IZ + LID - LIP)
CX0, CX1 = GX + 102, GX + 128     # the touch cable folds over the bottom edge here
pocket = pocket.fuse(box(CX0, GY - 5, ZF - 1, CX1, GY + 10, IZ + LID - LIP))
keep = [box(0.3, -9, ZF - 1, GX + GLASS_X - 0.5, IY + 9, IZ + 1), box(GX + GLASS_X + GLASS_L + 0.5, -9, ZF - 1, IX - 0.3, IY + 9, IZ + 1)]      # posts stay clear of the glass and the box
lid = lid.fuse([cyl(4.7, x, y, ZF, IZ - ZF + 0.5).common(keep[x > 40]) for x, y in HOLES]).cut(pocket)
lid = lid.cut(box(W0, D0, IZ - 1, W1, D1, IZ + LID + 1)).cut(Part.makeLoft([loop(0, IZ + LID - 1.0), loop(1.0, IZ + LID)], True))
for x, y in HOLES:
    lid = lid.cut(cyl(1.8, x, y, ZF - 1, 12)).cut(cyl(3.3, x, y, SEAT, 12))
    # two thin steps, so the seat prints face down without support
    lid = lid.cut(box(x - 3.3, y - 1.8, SEAT - 0.2, x + 3.3, y + 1.8, SEAT + 0.01).common(cyl(3.3, x, y, SEAT - 1, 3))).cut(box(x - 1.8, y - 1.8, SEAT - 0.4, x + 1.8, y + 1.8, SEAT))
lid = lid.cut(Part.makeCompound([cyl(CLEAR / 2, x, y, IZ - 1, LID + 2) for x, y in SCREWS])).removeSplitter()

# ================= stand-ins for the real parts =================
X = V(1, 0, 0)
r_glass = box(GX + GLASS_X, GY + GLASS_Y, ZF + 0.01, GX + GLASS_X + GLASS_L, GY + GLASS_Y + GLASS_W, ZG)
r_tcable = box(GX + 106.5, GY - 1.5, ZB - 1, GX + 123.5, GY + GLASS_Y - 0.01, ZG - 1)
r_pcb = box(GX, GY, ZB, GX + PCB[0], GY + PCB[1], ZF - 0.01).cut(box(GX + 105.5, GY - 1, ZB - 1, GX + 124.5, GY + GLASS_Y, ZF + 1))
for x, y in HOLES:
    r_pcb = r_pcb.cut(cyl(1.6, x, y, ZB - 1, 4))
r_parts = box(GX + 9, GY + 8, ZB - PARTS, GX + PCB[0] - 0.5, GY + PCB[1] - 9, ZB - 0.01).cut(box(0, GY + 58, 0, GX + 45, IY, IZ)).fuse(box(GX + 9, GY + 57.9, ZB - 2.5, GX + 45, GY + PCB[1] - 9, ZB - 0.01))      # everything on the back, as one block; only small parts by the switch
r_parts = r_parts.fuse(box(GX + 9, GY + 0.5, ZB - PARTS, GX + 104, GY + 20, ZB - 0.01))
r_pwr = box(-2, GY + PWR_Y - 5, ZB - 4.5, GX + 9, GY + PWR_Y + 5, ZB - 0.01)
r_usb = box(GX - 0.5, UY - 4.5, ZB - 3.2, GX + 7, UY + 4.5, ZB - 0.01)
r_cable = box(-25, UY - 6.25, UZ - 3.5, 0.5, UY + 6.25, UZ + 3.5)
r_sd = box(sx - 5.5, GY - 1.2, ZB - 1.8, sx + 5.5, GY + 0.4, ZB - 0.6)
r_plug = box(GX + 9, GY - 8, ZB - PARTS, GX + 72, GY, ZB)       # room for plugs on the bottom edge
r_nyl = Part.makeCompound([cyl(1.45, x, y, SEAT - 6 + 0.01, 6).fuse([cyl(3.0, x, y, SEAT + 0.01, 2.4), cyl(3.18, x, y, ZB - 2.41, 2.4)]) for x, y in HOLES])
r_sw = cyl(6.2, -WALL, KY, KZ, SW_DEEP + WALL, X).fuse([cyl(SW_NUT / 2, 0.01, KY, KZ, 3.99, X), cyl(7.18, -WALL - 1.81, KY, KZ, 1.8, X), cyl(4.4, -WALL - 5.2, KY, KZ, 5.2, X)])
r_swwire = cyl(6, SW_DEEP + 0.1, KY, KZ, 9.9, X)
r_wire = cyl(2.5, -20, WY, 6.5, 30, X)
refs = [("glass", r_glass), ("touch_cable", r_tcable), ("board", r_pcb), ("parts", r_parts), ("usb", r_usb), ("usb_cable", r_cable), ("sd", r_sd), ("edge_plugs", r_plug), ("power_plug", r_pwr), ("black_screws", r_nyl), ("switch", r_sw), ("switch_wires", r_swwire), ("wire_in", r_wire)]

# ================= checks =================
rep, bad = [], 0
printed = [("box", b), ("lid", lid)]
allp = printed + refs
rep.append("outside %.1f x %.1f x %.1f mm" % (IX + 2 * WALL, IY + 2 * WALL, IZ + FLOOR + LID))
for n, s in printed:
    ok = s.isValid() and len(s.Solids) == 1
    bad += not ok
    rep.append("%s one good solid: %s" % (n, ok))
MAY = {("parts", "usb"), ("touch_cable", "parts"), ("parts", "sd"), ("parts", "power_plug")}
for i in range(len(allp)):
    for j in range(i + 1, len(allp)):
        v = allp[i][1].common(allp[j][1]).Volume
        if v > 0.01 and (allp[i][0], allp[j][0]) not in MAY:
            bad += 1
            rep.append("HIT %s / %s %.2f mm3" % (allp[i][0], allp[j][0], v))
thick = box(GX + GLASS_X, GY + GLASS_Y, ZF, GX + GLASS_X + GLASS_L, GY + GLASS_Y + GLASS_W, ZF + STACK)
bad += thick.common(lid).Volume > 0.01
rep.append("glass to lid %.2f front, thickest glass it takes %.1f: clear %s" % (IZ + LID - LIP - ZG, STACK, thick.common(lid).Volume < 0.01))
lit = box(GX + SEE_X, GY + SEE_Y, ZF, GX + SEE_X + SEE_L, GY + SEE_Y + SEE_W, IZ + LID + 1).common(lid).Volume
bad += lit > 0.01
rep.append("lid over the lit area %.2f mm3; lid over the glass edge: left %.1f right %.1f top %.1f bottom %.1f" % (lit, W0 - GX - GLASS_X, GX + GLASS_X + GLASS_L - W1, GY + GLASS_Y + GLASS_W - D1, D0 - GY - GLASS_Y))
rep.append("board to box %.2f, lid to box posts %.2f, switch to board %.2f, switch to parts %.1f, switch to usb cable %.1f, switch to wire hole %.1f" % (r_pcb.distToShape(b)[0], lid.common(box(-9, -9, 0, 999, 999, IZ - 0.5)).distToShape(b)[0], r_sw.distToShape(r_pcb)[0], r_sw.distToShape(r_parts)[0], r_sw.distToShape(r_cable)[0], r_sw.distToShape(r_wire)[0]))
rep.append("black screw: 6 mm one goes %.1f into the 2.4 nut; free height behind the board parts %.1f" % (6 - (SEAT - ZB), ZB - PARTS))
rep.append("SD card end to outside of the box %.1f, usb to outside %.1f" % (GY - 1.2 + WALL, GX - 0.5 + WALL))
rep.append("PROBLEMS: %d" % bad)
open(OUT + r"\build_report.txt", "w").write("\n".join(rep) + "\n")


def stl(s, name):
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.05, AngularDeflection=0.2, Relative=False).write(OUT + "\\" + name + ".stl")


def flat(s, turn=0):
    s = s.copy()
    if turn:
        s.rotate(V(0, 0, 0), V(1, 0, 0), turn)
    bb = s.BoundBox
    s.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    return s


stl(flat(b), "CYD_U1_5in_Box_print")
stl(flat(lid, 180), "CYD_U1_5in_Lid_print")
for n, s in allp:
    stl(s, "_preview_" + n)
import Import
doc = App.newDocument("CYD_U1_5in_Case")
objs = []
for n, s in printed:
    o = doc.addObject("Part::Feature", n)
    o.Shape = s
    objs.append(o)
doc.recompute()
doc.saveAs(OUT + r"\CYD_U1_5in_Case.FCStd")
Import.export(objs, OUT + r"\CYD_U1_5in_Case.step")
Import.export(objs[:1], OUT + r"\CYD_U1_5in_Box.step")
Import.export(objs[1:], OUT + r"\CYD_U1_5in_Lid.step")
