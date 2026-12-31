# Case for the CYD U1 project: Hosyond / LCDwiki 4.0 inch ESP32-32E (E32R40T, ST7796), battery and power switch behind it.
# Run:  & "C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe" build_case.py
# Seen from the front: X left to right, Y bottom to top, Z up to the screen. 0,0,0 = inside bottom left corner of the floor.
import math
import os
import FreeCAD as App
import Part, MeshPart
from FreeCAD import Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

# ---------- all from the maker's drawing E32R40T_Size.pdf V1.0, not checked with calipers ----------
PCB = (111.11, 60.88, 1.6)
HOLE_X, HOLE_Y = 3.5, 3.8         # screw holes from the edges, 104.11 x 53.28 apart; 3.2 across
GLASS_X, GLASS_L = 8.2, 94.7      # glass starts here from the antenna (left) end
SEE_X, SEE_L, SEE_Y, SEE_W = 10.92, 83.52, 2.6, 55.68      # lit area
STACK, PARTS = 4.1, 5.1           # glass front to board front; tallest part on the back
SD_X, SD_W = 111.11 - 67.42, 15.0      # from the antenna end
# measured
BATTERY = (54.0, 47.83, 9.78)     # there is 4 mm to spare in length
SW_HOLE, SW_NUT, SW_DEEP = 12.8, 18.7, 26.0             # 12 mm push switch with nut
# ---------------------------------------------------------------------------
WALL, FLOOR, LID, ROUND = 3.0, 3.0, 4.0, 8.0
PILOT, CLEAR, POST = 3.5, 4.5, 9.5            # lid screws 8-32 x 1/2
h = POST / 2
LIP, PLAY = 1.6, 0.2              # lid over the edge of the glass; gap so the lid never presses the touch screen
GX, GY = 1.2, POST + 1.0
IX, IY, IZ = GX + PCB[0] + 1.5, PCB[1] + 2 * GY, 25.5
ZG = IZ + LID - LIP - PLAY        # front of the glass
ZF = ZG - STACK                   # front of the board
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
# battery: foam tape on the floor between low ribs. The switch sits on its left.
BX, BY = 28.6, (IY - BATTERY[1]) / 2
b = b.fuse([box(BX + a, y, -0.5, BX + a + 14, y + 1.6, 4) for a in (6, 38) for y in (BY - 2.3, BY + BATTERY[1] + 0.7)])
b = b.fuse(box(BX - 2.2, BY + 3, -0.5, BX - 0.6, BY + 17, 4))
# switch: top edge
KX, KZ = 19.4, 9.6
b = b.cut(cyl(SW_HOLE / 2, KX, IY - 1, KZ, WALL + 2, V(0, 1, 0)))
# USB-C: right end
UY, UZ = GY + PCB[1] / 2, ZB - 1.6
b = b.cut(box(IX - 1, UY - 6.75, UZ - 4, IX + WALL + 1, UY + 6.75, UZ + 4))
# SD card: finger opening in the bottom edge, up to the lid
sx = GX + SD_X
b = b.cut(box(sx - 12.5, -WALL - 1, 12, sx + 12.5, 1, IZ + 1))
# air slots: top, bottom and by the WiFi chip on the left
for i in range(9):
    b = b.cut(box(37 + i * 7, IY - 1, 5, 39 + i * 7, IY + WALL + 1, 20))
for i in range(6):
    b = b.cut(box(62 + i * 7, -WALL - 1, 5, 64 + i * 7, 1, 20))
for i in range(5):
    b = b.cut(box(-WALL - 1, IY / 2 - 15 + i * 7, 7, 1, IY / 2 - 13 + i * 7, 22))
b = b.removeSplitter()

# ================= LID =================
W0, W1, D0, D1 = GX + SEE_X - 0.7, GX + SEE_X + SEE_L + 0.7, GY + SEE_Y - 0.7, GY + SEE_Y + SEE_W + 0.7


def loop(e, z):
    return Part.makePolygon([V(W0 - e, D0 - e, z), V(W1 + e, D0 - e, z), V(W1 + e, D1 + e, z), V(W0 - e, D1 + e, z), V(W0 - e, D0 - e, z)])


lid = shell(IZ, IZ + LID)
SEAT = IZ + LID - 3.6              # where the screw heads sit, so a 6 mm screw still fills the nut
pocket = box(GX + GLASS_X - 0.4, GY - 0.4, ZF - 1, GX + GLASS_X + GLASS_L + 1.4, GY + PCB[1] + 0.4, IZ + LID - LIP)      # 1.4: the touch cable folds over that end
keep = [box(GX - 1.1, -9, ZF - 1, GX + GLASS_X - 0.4, IY + 9, IZ + 1), box(GX + GLASS_X + GLASS_L + 1.4, -9, ZF - 1, IX - 0.2, IY + 9, IZ + 1)]      # posts stay clear of the glass and the box
lid = lid.fuse([cyl(4.7, x, y, ZF, IZ - ZF + 0.5).common(keep[x > 40]) for x, y in HOLES]).cut(pocket)
lid = lid.cut(box(W0, D0, IZ - 1, W1, D1, IZ + LID + 1)).cut(Part.makeLoft([loop(0, IZ + LID - 1.0), loop(1.0, IZ + LID)], True))
for x, y in HOLES:
    lid = lid.cut(cyl(1.65, x, y, ZF - 1, 8)).cut(cyl(3.3, x, y, SEAT, 5))
    # two thin steps, so the seat prints face down without support
    lid = lid.cut(box(x - 3.3, y - 1.65, SEAT - 0.2, x + 3.3, y + 1.65, SEAT + 0.01).common(cyl(3.3, x, y, SEAT - 1, 3))).cut(box(x - 1.65, y - 1.65, SEAT - 0.4, x + 1.65, y + 1.65, SEAT))
lid = lid.cut(Part.makeCompound([cyl(CLEAR / 2, x, y, IZ - 1, LID + 2) for x, y in SCREWS])).removeSplitter()

# ================= stand-ins for the real parts =================
Y = V(0, 1, 0)
r_glass = box(GX + GLASS_X, GY, ZF + 0.01, GX + GLASS_X + GLASS_L, GY + PCB[1], ZG)
r_pcb = box(GX, GY, ZB, GX + PCB[0], GY + PCB[1], ZF - 0.01)
for x, y in HOLES:
    r_pcb = r_pcb.cut(cyl(1.6, x, y, ZB - 1, 4))
r_parts = box(GX + 9, GY + 0.5, ZB - PARTS, GX + PCB[0] - 9, GY + PCB[1] - 0.5, ZB - 0.01)      # everything on the back, as one block
r_usb = box(GX + PCB[0] - 7, UY - 4.5, ZB - 3.2, GX + PCB[0] + 1.3, UY + 4.5, ZB - 0.01)
r_cable = box(IX - 0.1, UY - 6.25, UZ - 3.5, IX + 25, UY + 6.25, UZ + 3.5)
r_sd = box(sx - 5.5, GY - 1.2, ZB - 1.8, sx + 5.5, GY + 0.4, ZB - 0.6)
r_plug = box(GX + 10, GY + PCB[1], ZB - PARTS, GX + 95, GY + PCB[1] + 6, ZB).fuse(box(GX + 58, GY - 6, ZB - PARTS, GX + 95, GY, ZB))       # room for plugs on both long edges; battery plug is 25.4 from the USB end
r_nyl = Part.makeCompound([cyl(1.45, x, y, SEAT - 6 + 0.01, 6).fuse([cyl(3.0, x, y, SEAT + 0.01, 2.4), cyl(3.18, x, y, ZB - 2.41, 2.4)]) for x, y in HOLES])
r_batt = box(BX, BY, 0.5, BX + BATTERY[0], BY + BATTERY[1], 0.5 + BATTERY[2])
r_sw = cyl(6.2, KX, IY - SW_DEEP, KZ, SW_DEEP + WALL, Y).fuse([cyl(SW_NUT / 2, KX, IY - 4, KZ, 3.99, Y), cyl(7.18, KX, IY + WALL + 0.01, KZ, 1.8, Y), cyl(4.4, KX, IY + WALL, KZ, 5.2, Y)])
r_swwire = cyl(6, KX, IY - SW_DEEP - 10, KZ, 9.9, Y)
refs = [("glass", r_glass), ("board", r_pcb), ("parts", r_parts), ("usb", r_usb), ("usb_cable", r_cable), ("sd", r_sd), ("edge_plugs", r_plug), ("black_screws", r_nyl), ("battery", r_batt), ("switch", r_sw), ("switch_wires", r_swwire)]

# ================= checks =================
rep, bad = [], 0
printed = [("box", b), ("lid", lid)]
allp = printed + refs
rep.append("outside %.1f x %.1f x %.1f mm" % (IX + 2 * WALL, IY + 2 * WALL, IZ + FLOOR + LID))
for n, s in printed:
    ok = s.isValid() and len(s.Solids) == 1
    bad += not ok
    rep.append("%s one good solid: %s" % (n, ok))
MAY = {("parts", "usb")}
for i in range(len(allp)):
    for j in range(i + 1, len(allp)):
        v = allp[i][1].common(allp[j][1]).Volume
        if v > 0.01 and (allp[i][0], allp[j][0]) not in MAY:
            bad += 1
            rep.append("HIT %s / %s %.2f mm3" % (allp[i][0], allp[j][0], v))
fat = box(BX - 0.5, BY - 0.5, 0.5, BX + BATTERY[0] + 4, BY + BATTERY[1] + 0.5, 2.0 + BATTERY[2])
for n, s in (("box", b), ("parts", r_parts), ("switch", r_sw), ("switch_wires", r_swwire)):
    v = fat.common(s).Volume
    bad += v > 0.01
    rep.append("battery 4 mm longer, 1 wider, 1.5 fatter hits %s: %.2f mm3" % (n, v))
rep.append("glass to lid %.2f front, %.2f sides; lid over lit area %.1f mm3" % (r_glass.distToShape(lid)[0], 0.4, box(GX + SEE_X, GY + SEE_Y, ZG, GX + SEE_X + SEE_L, GY + SEE_Y + SEE_W, IZ + LID).common(lid).Volume))
rep.append("board to posts %.2f, battery to parts %.1f, switch to parts %.2f, switch to battery %.1f, switch nut to box %.2f" % (r_pcb.distToShape(b)[0], r_batt.distToShape(r_parts)[0], r_sw.distToShape(r_parts)[0], r_sw.distToShape(r_batt)[0], cyl(SW_NUT / 2, KX, IY - 4, KZ, 3.9, Y).distToShape(b)[0]))
rep.append("black screw: 6 mm one goes %.1f into the 2.4 nut, seat %.1f thick, head sunk %.1f, nuts to back parts %.1f" % (6 - (SEAT - ZB), SEAT - ZF, 3.6 - 2.4, r_nyl.distToShape(r_parts)[0]))
rep.append("SD card end to outside of the box %.1f, usb to outside %.1f" % (GY - 1.2 + WALL, IX + WALL - GX - PCB[0] - 1.3))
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


stl(flat(b), "CYD_U1_4in_Box_print")
stl(flat(lid, 180), "CYD_U1_4in_Lid_print")
for n, s in allp:
    stl(s, "_preview_" + n)
import Import
doc = App.newDocument("CYD_U1_4in_Case")
objs = []
for n, s in printed:
    o = doc.addObject("Part::Feature", n)
    o.Shape = s
    objs.append(o)
doc.recompute()
doc.saveAs(OUT + r"\CYD_U1_4in_Case.FCStd")
Import.export(objs, OUT + r"\CYD_U1_4in_Case.step")
Import.export(objs[:1], OUT + r"\CYD_U1_4in_Box.step")
Import.export(objs[1:], OUT + r"\CYD_U1_4in_Lid.step")
