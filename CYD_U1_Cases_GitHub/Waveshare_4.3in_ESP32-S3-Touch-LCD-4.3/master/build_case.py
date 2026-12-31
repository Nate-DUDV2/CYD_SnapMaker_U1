# Case for the CYD U1 project: Waveshare ESP32-S3-Touch-LCD-4.3, flat battery behind it, power switch in the bay on its left.
# Run:  & "C:\Program Files\FreeCAD 26.3\bin\freecadcmd.exe" build_case.py
# Seen from the front: X left to right, Y bottom to top, Z up to the screen. 0,0,0 = inside bottom left corner of the floor.
import math
import os
import FreeCAD as App
import Part, MeshPart
from FreeCAD import Vector as V

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

# ---------- calipers, unless it says photo ----------
GLASS = (106.04, 67.73)
STANDS = (96.08, 58.56)           # standoff middles
T_STAND, T_PLUGS = 9.60, 12.31    # glass front to standoff tops, to the tallest spot on the back
BATTERY = (91.08, 60.0, 5.87)     # flat 4000 mAh; 60 = photo
SW_HOLE, SW_NUT, SW_DEEP = 12.8, 18.7, 26.0             # 12 mm push switch with nut
VIEW, VIEW_LEFT, VIEW_TOP, ROOM = (95.04, 53.86), 5.5, 4.5, 1.5     # lit area, from photo +/-1
USB_A, USB_B = 15.4, 34.4         # the two USB-C, down from the top edge of the glass (photo)
SD_LEFT = 23.0                    # middle of the SD card, from the left edge of the glass (photo)
# ---------------------------------------------------------------------------
WALL, FLOOR, LID, ROUND = 3.0, 3.0, 4.0, 8.0
PILOT, CLEAR, POST = 3.5, 4.5, 9.5            # lid screws 8-32 x 1/2
BAY = 28.6                        # switch side
GAP, SINK, FOAM = 1.2, 1.6, 1.5   # around the glass, glass into the lid, foam between finger and standoff
h = POST / 2
GX, GY = BAY, GAP + POST
IX, IY, IZ = BAY + GLASS[0] + 1.2, GLASS[1] + 2 * (GAP + POST), 23.5
TOP = GY + GLASS[1]
ZG = IZ + SINK                    # front of the glass


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, x, y, z, hh, ax=V(0, 0, 1)):
    return Part.makeCylinder(r, hh, V(x, y, z), ax)


def shell(z0, z1):
    s = box(-WALL, -WALL, z0, IX + WALL, IY + WALL, z1)
    return s.makeFillet(ROUND, [e for e in s.Edges if abs(e.Vertexes[0].Z - e.Vertexes[1].Z) > 1])


def side(pts, x0, x1):            # a Y-Z outline pulled along X
    return Part.Face(Part.makePolygon([V(x0, y, z) for y, z in pts + pts[:1]])).extrude(V(x1 - x0, 0, 0))


SX = [GX + (GLASS[0] - STANDS[0]) / 2, GX + (GLASS[0] + STANDS[0]) / 2]
SY = [GY + (GLASS[1] - STANDS[1]) / 2, GY + (GLASS[1] + STANDS[1]) / 2]
SCREWS = [(x, y) for x in [h] + SX for y in (h, IY - h)]

# ================= BOX =================
b = shell(-FLOOR, IZ).cut(box(0, 0, 0, IX, IY, IZ + 1))
for x, y in SCREWS:
    x0 = -0.5 if x < 9 else x - h
    x1 = IX + 0.5 if x > IX - 9 else x + h
    b = b.fuse(box(x0, -0.5, -0.5, x1, POST, IZ) if y < 20 else box(x0, IY - POST, -0.5, x1, IY + 0.5, IZ))
# four fingers under the standoffs: the lid and these hold the screen, no screws in the board
FT, REACH, TIP = ZG - T_STAND - FOAM, GAP + (GLASS[1] - STANDS[1]) / 2 + 2.5, 2.5
for x in SX:
    p = [(POST - 0.5, FT), (POST + REACH, FT), (POST + REACH, FT - TIP), (POST - 0.5, FT - TIP - REACH - 0.5)]
    b = b.fuse([side(p, x - h, x + h), side([(IY - y, z) for y, z in p], x - h, x + h)])
b = b.cut(Part.makeCompound([cyl(PILOT / 2, x, y, IZ - 11, 11.1) for x, y in SCREWS]))
# battery: foam tape on the floor between low ribs, wires toward the bay
BX, BY = IX - 2.0 - BATTERY[0] - 0.6, (IY - BATTERY[1]) / 2
b = b.fuse([box(BX - 2.4, IY / 2 - 26, -0.5, BX - 0.6, IY / 2 - 8, 4), box(BX - 2.4, IY / 2 + 8, -0.5, BX - 0.6, IY / 2 + 26, 4)])
b = b.fuse([box(BX + a, y, -0.5, BX + a + 14, y + 1.6, 4) for a in (25, 52) for y in (BY - 2.6, BY + BATTERY[1] + 1.0)])
# switch: top edge
KX, KZ = 19.1, 11.0
b = b.cut(cyl(SW_HOLE / 2, KX, IY - 1, KZ, WALL + 2, V(0, 1, 0)))
# both USB-C plugs: one opening on the right, up to the lid
USB_Z = ZG - 7.9
b = b.cut(box(IX - 1, TOP - USB_B - 9.2, USB_Z - 5, IX + WALL + 1, TOP - USB_A + 9.2, IZ + 1))
# SD card: finger opening in the top edge, up to the lid
sx = GX + SD_LEFT
b = b.cut(box(sx - 12.5, IY - 1, USB_Z - 8, sx + 12.5, IY + WALL + 1, IZ + 1))
# air slots: top, bottom and the switch side
for i in range(7):
    b = b.cut(box(74 + i * 7, IY - 1, 7.5, 76 + i * 7, IY + WALL + 1, 19))
for i in range(11):
    b = b.cut(box(44 + i * 7, -WALL - 1, 5, 46 + i * 7, 1, 19))
for i in range(5):
    b = b.cut(box(-WALL - 1, IY / 2 - 15 + i * 7, 5, 1, IY / 2 - 13 + i * 7, 19))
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
Y = V(0, 1, 0)
pcb = ZG - T_STAND + 3.3
r_scr = box(GX, GY, pcb, GX + GLASS[0], TOP, ZG)
r_stand = Part.makeCompound([cyl(2.8, x, y, ZG - T_STAND, 3.29) for x in SX for y in SY])
r_plug = box(GX, SY[0] + 6, ZG - T_PLUGS, GX + 8, SY[1] - 6, pcb)
r_wire = box(GX + 0.7, 36.2, 7, GX + 7, 67.4, ZG - T_PLUGS)      # room for wires on the four white plugs, which open toward the back
r_usb = Part.makeCompound([box(GX + GLASS[0] - 7, TOP - y - 4.5, pcb - 3.2, GX + GLASS[0] + 0.5, TOP - y + 4.5, pcb) for y in (USB_A, USB_B)])
r_cable = Part.makeCompound([box(IX - 0.5, TOP - y - 6.25, USB_Z - 3.5, IX + 25, TOP - y + 6.25, USB_Z + 3.5) for y in (USB_A, USB_B)])
r_sd = box(sx - 8, TOP - 15, pcb - 2, sx + 8, TOP + 1, pcb)
r_batt = box(BX, BY, 0.5, BX + BATTERY[0], BY + BATTERY[1], 0.5 + BATTERY[2])
r_nut = cyl(SW_NUT / 2, KX, IY - 4, KZ, 3.99, Y)
r_sw = cyl(6.2, KX, IY - SW_DEEP, KZ, SW_DEEP + WALL, Y).fuse([r_nut, cyl(7.18, KX, IY + WALL + 0.01, KZ, 1.8, Y), cyl(4.4, KX, IY + WALL, KZ, 5.2, Y)])
r_swwire = cyl(6, KX, IY - SW_DEEP - 10, KZ, 9.9, Y)
refs = [("screen", r_scr), ("standoffs", r_stand), ("plugs", r_plug), ("plug_wires", r_wire), ("usb", r_usb), ("usb_cables", r_cable), ("sd", r_sd), ("battery", r_batt), ("switch", r_sw), ("switch_wires", r_swwire)]
BACK, FOAMGAP = r_plug, r_stand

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


stl(flat(b), "Waveshare_4.3_Box_print")
stl(flat(lid, 180), "Waveshare_4.3_Lid_print")
for n, s in allp:
    stl(s, "_preview_" + n)
import Import
doc = App.newDocument("Waveshare_4.3_Case")
objs = []
for n, s in printed:
    o = doc.addObject("Part::Feature", n)
    o.Shape = s
    objs.append(o)
doc.recompute()
doc.saveAs(OUT + r"\Waveshare_4.3_Case.FCStd")
Import.export(objs, OUT + r"\Waveshare_4.3_Case.step")
Import.export(objs[:1], OUT + r"\Waveshare_4.3_Box.step")
Import.export(objs[1:], OUT + r"\Waveshare_4.3_Lid.step")
