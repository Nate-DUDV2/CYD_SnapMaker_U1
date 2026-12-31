# Cases for CYD_SnapMaker_U1

Cases for every screen this project runs on. They all have a reachable SD card slot, air slots, USB openings and a hole for a 12 mm push switch.

| Case | Screen | Outside size | Print, high flow | Sizes from |
|---|---|---|---|---|
| `CYD_2.8in_E32R28T` | 2.8" ESP32-32E, LCDwiki E32R28T, one USB-C | 94.7 x 77.0 x 32.5 mm | 66 g, 1.8 h | calipers |
| `CYD_2.8in_ESP32-2432S028R` | 2.8" original Cheap Yellow Display, one USB or two USB | 94.7 x 77.0 x 32.5 mm | 65 g, 1.8 h | drawing and photos |
| `CYD_4.0in_E32R40T` | 4.0" ESP32-32E ST7796, Hosyond / LCDwiki E32R40T | 119.8 x 87.9 x 32.5 mm | 84 g, 2.2 h | maker's drawing |
| `Waveshare_4.3in_ESP32-S3-Touch-LCD-4.3` | Waveshare 4.3" | 141.8 x 95.1 x 30.5 mm | 105 g, 2.7 h | calipers |
| `CYD_5in_ESP32-8048S050C` | 5" Sunton / DIYmalls ESP32-8048S050C | 145.4 x 112.4 x 32.5 mm | 116 g, 2.9 h | drawing and photos |
| `CYD_7in_ESP32-8048S070C` | 7" Sunton ESP32-8048S070C | 189.4 x 136.8 x 32.5 mm | 164 g, 3.8 h, 2 plates | calipers |
| `Waveshare_7in_LCD-7_and_LCD-7B` | Waveshare 7", both LCD-7 and LCD-7B | 201.4 x 138.2 x 34.0 mm | 188 g, 4.6 h, 2 plates | maker's drawing |

![2.8 inch](CYD_2.8in_E32R28T/pictures/preview_1_front.png)
![4.0 inch](CYD_4.0in_E32R40T/pictures/preview_1_front.png)
![Waveshare 4.3](Waveshare_4.3in_ESP32-S3-Touch-LCD-4.3/pictures/preview_1_front.png)
![5 inch](CYD_5in_ESP32-8048S050C/pictures/preview_1_front.png)
![7 inch](CYD_7in_ESP32-8048S070C/pictures/preview_1_front.png)
![Waveshare 7](Waveshare_7in_LCD-7_and_LCD-7B/pictures/preview_1_front.png)

> Fit was checked in CAD only. "Calipers" means a real board was measured. "Drawing" and "photos" mean nobody has held that board against the case yet, so measure yours first. Print the lid first: it is the quick part and shows right away if the screen fits.

## What is in each folder

- `stl` - box and lid, already turned the right way up for printing
- `step` - box, lid, and both together, for any CAD program
- `master` - `build_case.py`, the script that makes the case (change the sizes at the top), and the FreeCAD file it makes
- `print` - Bambu Studio file for the X1C, 0.4 high flow nozzle, PLA. With a standard nozzle, change the nozzle type to Standard and slice again
- `pictures`

PLA, 0.4 nozzle, no supports.

## Hardware

- 8-32 x 1/2" screws for the lid: 4, or 6 for both Waveshare cases. They cut their own thread in the plastic.
- All but the Waveshare cases: 4 M3 screws, 6 mm or longer, and 4 M3 nuts to hold the screen board to the lid. Nylon is fine. Only snug them.
- Waveshare cases: a little soft foam, 1.5 to 2 mm thick, no screws in the board.
- 1 push switch with nut for a 12.8 mm hole, up to 26 mm deep behind the wall (optional)

## Putting it together

**CYD and Sunton screens**

1. Lay the screen board in the back of the lid, glass to the window.
2. Put the M3 screws in from the front, nuts on the back of the board.
3. Put the switch in the box from the outside, nut on the inside.
4. Close the lid with the four 8-32 screws.

**Waveshare screens**

1. Put the switch in the box from the outside, nut on the inside. Tape the battery between the low ribs.
2. Put foam on the four holding spots in the box. On the 4.3 they sit under the four standoffs, on the 7 behind the ends of the glass.
3. Lay the screen in the box, then the lid on top. The lid should just touch down before the screws pull. If it rocks, use thinner foam.
4. On the 7", the touch cable goes at the bottom. The USB plugs reach in about 4 cm, and the SD card comes out through the finger hole in the back.

## Power

- **2.8" E32R28T and 4.0":** room for a flat 3.7 V battery with a protection board, up to 58 x 48 x 11 mm, on the BAT plug with the switch in the red wire.
- **Waveshare 4.3" and 7":** room for a flat 3.7 V battery with a protection board, about 91 x 60 x 6 mm, on the battery plug with the switch in the red wire.
- On all of those the battery does not charge while the switch is off. Check plus and minus on the board before plugging a battery in.
- **2.8" ESP32-2432S028R, 5" and 7" Sunton:** no battery plug or charger. They run from USB, and then the switch does nothing. To use the switch, bring a 5 V supply in through the small round hole, run the red wire through the switch, and go to VIN and GND on the 4-pin power plug. Do not plug in USB at the same time.

## Changing a case

Edit the sizes at the top of `master/build_case.py`, then run it with FreeCAD's `freecadcmd`:

    freecadcmd build_case.py

It writes new STL, STEP and FreeCAD files to an `out` folder, plus `build_report.txt`, which should end with `PROBLEMS: 0`.
