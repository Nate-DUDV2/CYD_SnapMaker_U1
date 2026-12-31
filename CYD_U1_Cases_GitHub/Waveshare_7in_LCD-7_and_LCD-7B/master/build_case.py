# Case for the CYD U1 project: Waveshare ESP32-S3-Touch-LCD-7 and LCD-7B (same glass, holes and plugs), flat battery and power switch behind it.
# Run:  & "C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe" build_case.py
# Seen from the front with the touch cable at the bottom: X left to right, Y bottom to top, Z up to the screen. 0,0,0 = inside bottom left corner of the floor.
import math
import os
import FreeCAD as App
import Part, MeshPart
from FreeCAD import Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

# ---------- Waveshare's drawings for both boards; not checked with calipers. "photo" = scaled off the drawing's photo ----------
GLASS = (192.96, 110.76)
VIEW, VIEW_LEFT, VIEW_TOP, ROOM = (154.88, 86.72), 19.04, 11.00, 0.8     # lit area
LCD = (15.5, 5.7, 181.3, 103.9)   # the metal back of the screen, from the left and bottom of the glass (photo)
BOARD = (41.7, 30.1, 147.5, 103.2)      # the green or blue board on it (photo)
STANDS = [(x, y) for x in (34.8, 161.0) for y in (23.7, 89.4)]      # M3 standoffs, 126.20 x 65.65 apart
USB = (52.2, 67.8)                # the two USB-C, up from the bottom of the glass, on the left side of the board (photo)
SD_X, SD_Y = 60.0, 30.1           # SD card middle and the edge it comes out of, faces down (photo)
DEEP = 18.0                       # glass front to the tallest spot on the back: room left for it, NOT measured
BATTERY = (91.08, 60.0, 5.87)     # flat 4000 mAh
SW_HOLE, SW_NUT, SW_DEEP = 12.8, 18.7, 26.0             # 12 mm push switch with nut
# ---------------------------------------------------------------------------
WALL, FLOOR, LID, ROUND = 3.0, 3.0, 4.0, 8.0
PILOT, CLEAR, POST = 3.5, 4.5, 9.5            # lid screws 8-32 x 1/2
GAP, SINK, HOLD = 1.2, 1.6, 4.2   # around the glass, glass into the lid, glass front to the holding posts (glass + foam)
h = POST / 2
GX, GY = GAP, GAP + POST
IX, IY, IZ = GLASS[0] + 2 * GAP, GLASS[1] + 2 * (GAP + POST), 27.0
TOP = GY + GLASS[1]
ZG = IZ + SINK                    # front of the glass


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, x, y, z, hh, ax=V(0, 0, 1)):
    return Part.makeCylinder(r, hh, V(x, y, z), ax)


def shell(z0, z1):
    s = box(-WALL, -WALL, z0, IX + WALL, IY + WALL, z1)
    return s.makeFillet(ROUND, [e for e in s.Edges if abs(e.Vertexes[0].Z - e.Vertexes[1].Z) > 1])


SCREWS = [(x, y) for x in (h, IX / 2, IX - h) for y in (h, IY - h)]

# ================= BOX =================
b = shell(-FLOOR, IZ).cut(box(0, 0, 0, IX, IY, IZ + 1))
for x, y in SCREWS:
    x0 = -0.5 if x < 9 else x - h
    x1 = IX + 0.5 if x > IX - 9 else x + h
    b = b.fuse(box(x0, -0.5, -0.5, x1, POST, IZ) if y < 20 else box(x0, IY - POST, -0.5, x1, IY + 0.5, IZ))
b = b.cut(Part.makeCompound([cyl(PILOT / 2, x, y, IZ - 11, 11.1) for x, y in SCREWS]))
# four posts behind the ends of the glass, where it sticks out past the metal: foam on top, the lid presses the glass onto it
for x0, x1, y0, y1 in ((-0.5, GX + 9, 25.5, 37.5), (-0.5, GX + 9, 84, 100), (GX + GLASS[0] - 8, IX + 0.5, 10, 28), (GX + GLASS[0] - 8, IX + 0.5, 82, 100)):
    b = b.fuse(box(x0, GY + y0, -0.5, x1, GY + y1, ZG - HOLD))
# battery: foam tape on the floor between low ribs
BX, BY = GX + 82, (IY - BATTERY[1]) / 2
b = b.fuse([box(BX - 2.4, IY / 2 - 26, -0.5, BX - 0.6, IY / 2 - 8, 4), box(BX - 2.4, IY / 2 + 8, -0.5, BX - 0.6, IY / 2 + 26, 4)])
b = b.fuse([box(BX + a, y, -0.5, BX + a + 14, y + 1.6, 4) for a in (25, 52) for y in (BY - 2.6, BY + BATTERY[1] + 1.0)])
# switch: left end, low
KY, KZ = GY + 13.5, 10.5
b = b.cut(cyl(SW_HOLE / 2, -WALL - 1, KY, KZ, WALL + 2, V(1, 0, 0)))
# USB-C: the sockets sit about 42 mm in from the edge of the glass, so one big opening on the left, up to the lid
b = b.cut(box(-WALL - 1, GY + USB[0] - 9.5, 5, 1, GY + USB[1] + 9.5, IZ + 1))
# SD card: it faces down in the middle of the back, so a finger hole through the back
sx, sy = GX + SD_X, GY + SD_Y
b = b.cut(box(sx - 15, sy - 25, -FLOOR - 1, sx + 15, sy + 7, 0.01))
# air slots: top, bottom and right
for i in range(20):
    x = 22 + i * 8
    if abs(x + 1 - IX / 2) > h + 1.5:
        b = b.cut(box(x, IY - 1, 7.5, x + 2, IY + WALL + 1, 22)).cut(box(x, -WALL - 1, 5, x + 2, 1, 20))
for i in range(6):
    b = b.cut(box(IX - 1, IY / 2 - 21 + i * 8, 7, IX + WALL + 1, IY / 2 - 19 + i * 8, 22))
b = b.removeSplitter()

# ================= LID =================
W0, W1 = GX + VIEW_LEFT - ROOM, GX + VIEW_LEFT + VIEW[0] + ROOM
D1, D0 = TOP - VIEW_TOP + ROOM, TOP - VIEW_TOP - VIEW[1] - ROOM


def loop(e, z):
    return Part.makePolygon([V(W0 - e, D0 - e, z), V(W1 + e, D0 - e, z), V(W1 + e, D1 + e, z), V(W0 - e, D1 + e, z), V(W0 - e, D0 - e, z)])


lid = shell(IZ, IZ + LID).cut(box(GX - 0.6, GY - 0.6, IZ - 1, GX + GLASS[0] + 0.6, TOP + 0.6, ZG))
lid = lid.cut(box(W0, D0, IZ - 1, W1, D1, IZ + LID + 1)).cut(Part.makeLoft([loop(0, IZ + LID - 1.5), loop(1.5, IZ + LID)], True))
lid = lid.cut(Part.makeCompound([cyl(CLEAR / 2, x, y, IZ - 1, LID + 2) for x, y in SCREWS])).removeSplitter()

# ================= stand-ins for the real parts =================
X = V(1, 0, 0)
r_glass = box(GX, GY, ZG - 2.0, GX + GLASS[0], TOP, ZG)
r_lcd = box(GX + LCD[0], GY + LCD[1], ZG - 9, GX + LCD[2], GY + LCD[3], ZG - 2.01)
r_board = box(GX + BOARD[0], GY + BOARD[1], ZG - DEEP, GX + BOARD[2], GY + BOARD[3], ZG - 9.01)
r_stand = Part.makeCompound([cyl(3, GX + x, GY + y, ZG - DEEP, DEEP - 9.01) for x, y in STANDS])
r_cable = Part.makeCompound([box(-25, GY + y - 6.25, ZG - DEEP, GX + BOARD[0] - 0.1, GY + y + 6.25, ZG - 9.02) for y in USB])
r_sd = box(sx - 5.5, sy - 3, ZG - 14, sx + 5.5, sy - 0.01, ZG - 11)
r_batt = box(BX, BY, 0.5, BX + BATTERY[0], BY + BATTERY[1], 0.5 + BATTERY[2])
r_nut = cyl(SW_NUT / 2, 0.01, KY, KZ, 3.99, X)
r_sw = cyl(6.2, -WALL, KY, KZ, SW_DEEP + WALL, X).fuse([r_nut, cyl(7.18, -WALL - 1.81, KY, KZ, 1.8, X), cyl(4.4, -WALL - 5.2, KY, KZ, 5.2, X)])
r_swwire = cyl(6, SW_DEEP + 0.1, KY, KZ, 9.9, X)
refs = [("glass", r_glass), ("lcd", r_lcd), ("board", r_board), ("standoffs", r_stand), ("usb_cables", r_cable), ("sd", r_sd), ("battery", r_batt), ("switch", r_sw), ("switch_wires", r_swwire)]
BACK, FOAMGAP = r_board, r_glass

# ================= checks =================
rep, bad = [], 0
printed = [("box", b), ("lid", lid)]
allp = printed + refs
rep.append("outside %.1f x %.1f x %.1f mm" % (IX + 2 * WALL, IY + 2 * WALL, IZ + FLOOR + LID))
for n, s in printed:
    ok = s.isValid() and len(s.Solids) == 1
    bad += not ok
    rep.append("%s one good solid: %s" % (n, ok))
for i in range(len(allp)):
    for j in range(i + 1, len(allp)):
        v = allp[i][1].common(allp[j][1]).Volume
        if v > 0.01:
            bad += 1
            rep.append("HIT %s / %s %.2f mm3" % (allp[i][0], allp[j][0], v))
fat = box(BX, BY - 0.5, 0.5, BX + BATTERY[0], BY + BATTERY[1] + 0.5, 1.5 + BATTERY[2])
v = fat.common(b).Volume
bad += v > 0.01
rep.append("battery 1 mm wider and 1 mm fatter hits box: %.2f mm3; battery to switch %.1f, battery to board parts %.1f" % (v, r_batt.distToShape(r_sw)[0], r_batt.distToShape(BACK)[0]))
lit = box(GX + VIEW_LEFT, TOP - VIEW_TOP - VIEW[1], ZG, GX + VIEW_LEFT + VIEW[0], TOP - VIEW_TOP, IZ + LID).common(lid).Volume
bad += lit > 0.01
rep.append("lid over the lit area %.2f mm3; switch nut to box %.2f; screen to box %.2f" % (lit, r_nut.distToShape(b)[0], FOAMGAP.distToShape(b)[0]))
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


stl(flat(b), "Waveshare_7_Box_print")
stl(flat(lid, 180), "Waveshare_7_Lid_print")
for n, s in allp:
    stl(s, "_preview_" + n)
import Import
doc = App.newDocument("Waveshare_7_Case")
objs = []
for n, s in printed:
    o = doc.addObject("Part::Feature", n)
    o.Shape = s
    objs.append(o)
doc.recompute()
doc.saveAs(OUT + r"\Waveshare_7_Case.FCStd")
Import.export(objs, OUT + r"\Waveshare_7_Case.step")
Import.export(objs[:1], OUT + r"\Waveshare_7_Box.step")
Import.export(objs[1:], OUT + r"\Waveshare_7_Lid.step")
