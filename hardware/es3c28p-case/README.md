# WLC pocket console case (first draft)

## Two versions
| Version | How it closes | Files |
|---|---|---|
| `screws/` | 4 x M2.5 flat-head screws (M2.5 x 20, about 21 mm for full engagement) into 4 brass heat-set inserts in the front shell. No clips. | `screws/wlc_case_screws.3mf` (all parts on one plate) and STLs |
| `snaps/` | 4 snap clips only. No screws or inserts. Pegs on the back posts locate the board and the front bosses clamp it. | `snaps/wlc_case_snaps.3mf` (all parts on one plate) and STLs |

Each 3MF holds the back shell and front shell, laid out flat and print-ready for the Bambu H2D. There are no loose button parts: BOOT and RESET are flexure buttons built into the back shell. The fit-test frame is a separate file, `wlc_fittest.stl`, in this folder (the same for both versions). Set CLOSURE and VARIANTS at the top of wlc_case.py to build other combinations ("both" = clips and screws).


Case for the Hosyond / LCDWiki ES3C28P 2.8" ESP32-S3 touch board with a LiPo, one MAX3232 DB9 module and a 40 x 28 x 10 mm speaker.
Everything is parametric at the top of `wlc_case.py` (copy: `wlc_case.py.txt`).
Run: `python wlc_case.py` in a venv with `pip install manifold3d trimesh numpy matplotlib lxml`. It writes the STLs, both PNGs and `report.json`.

## Size
Outer: **54.6 x 122.6 x 25.3 mm** (W x L x D), 56.1 mm wide across the wire bulge. Wall 2.0 mm, 0.3 mm clearance around the board.

Wire bulge: the expansion (IO14/21) and I2C plugs go in from the side of the board, so the right-hand wall bulges out 1.5 mm from 39 mm to 90 mm above the board's bottom edge, with sloped ends. The wires run in that channel past the mic corner to the MAX3232 header. On the snaps version the upper right snap moves out with the bulge wall. Settings: `BULGE`, `BULGE_W`, `BULGE_V0`, `BULGE_V1`, `BULGE_TAPER`. See `preview_bulge_top.png`.

MAX3232 cradle: side walls, support pads out to the walls, a rear rail and a full-width backstop, with the D-shell wide edge toward the front. Insert posts at the measured holes (26.5 mm apart, 26.3 mm from the DB9 flange). The backstop stops 0.3 mm past the main board's edge. Each support pad has a 7.2 x 6 x 3.5 mm pocket under the DB9 shell tab, whose soldered stub sticks down below the board (tab centres estimated from the owner's photo at 12.6 mm either side of the middle and 10.7 mm from the flange). See `preview_cradle_tabs.png`.

Light pipe for the RGB LED (GPIO42): the LED is on the back of the board 20 mm from the connector-side edge and 45.5 mm from the USB end, right over the battery. A 3 x 2.5 mm clear bar (`*_light_pipe.stl`, also in each 3MF) runs sideways in the gap between the battery and the board and comes out flush in the wire-bulge wall, 43 mm from the USB end, between the speaker and I2C plugs. A 45 degree face under the LED turns the light along the bar. Print it in clear PETG or transparent PLA at 100% infill; it is laid on its side so the lines run along the bar. A saddle post beside the battery holds it, and the shell's inner lap lip over the wall notch keeps it from lifting. To fit it, drop it into the saddle about 3 mm inboard, then slide it out into the wall notch. See `preview_light_pipe.png`.
Length is 86 mm board + 30 mm module bay + walls. Depth stack (from the back): 2.0 back wall, 15.2 bay (4.7 SMD + 10.5 for the 10 mm speaker; the 8 mm battery has room to spare), 1.6 PCB, 4.3 LCD/touch stack, 0.2 gap, 2.0 front plate.

## Owner decisions applied
- Speaker: owner measured 40 x 28 x 10 mm, rounded corners (corner radius assumed 4 mm). Rounded-rectangle locating frame and an elliptical hole grille in the back wall at the USB end, face down. Battery moved to start 37.5 mm from the board's USB edge. It sits behind the board, so it does not touch the screen window.
- MAX3232: S232TOTTL-MD type module with DB9 female. One DB9 chosen. Two DB9 do not fit: the end wall is 46 mm wide inside, and two 33 mm module boards, or two 31 mm flanges, do not fit side by side. `JACK="RJ45"` (up to 2 jacks) is kept as a non-default option.
- Fasteners: M2.5 screws, countersunk in the back shell, into M2.5 brass heat-set inserts in the front shell (insert knurl 3.4 to 3.5 mm as measured, L 4.0 assumed, boss hole 3.4 (3.6 printed fine but a little loose), boss OD 6.8, all parameters). Screw length for full insert engagement about 21 mm (M2.5 x 20 gives about 2.4 mm of thread in the 4 mm insert; M2.5 x 22 if the bore allows).
- Snap fit: 4 cantilever fingers with 45 degree hooks on the back shell (2 per long side), latch windows in the front shell. Printable without supports. Screws are extra security. The hooks show in the windows, so a pick can release them.

## Printed parts
| Part | File | Print orientation | Solid volume |
|---|---|---|---|
| Front shell (bezel) | `wlc_<version>_front_shell.stl` | front face on the bed, walls up | 12.2 cm3 |
| Back shell | `wlc_<version>_back_shell.stl` | outer back face on the bed, walls up | 22.6 cm3 |
| Fit test frame | `wlc_fittest.stl` (separate test print, not in the 3MF) | flat | 1.2 cm3 |
| Flexure test coupon | `wlc_flex_test.stl` (separate test print, not in the 3MF) | plate on the bed | about 1 cm3 |

Case total (shells + pushers): about 35 cm3 solid, about 43 g at full density. With 3 to 4 walls and 15 to 20% infill expect roughly 20 to 25 g. PLA, 0.2 mm layers, no supports, no brim needed.
Need also: 6 x M2.5 heat-set inserts (4 case, 2 module), 4 x M2.5x20 flat head screws (screws version only), 2 x M2.5x6 screws for the module.

Fit test: thin frame with the board outline pocket, 4 pins (3.0 mm) for the mounting holes, a USB-C notch and two pegs at BOOT/RESET. Print it first.

## Overhang check (faces steeper than 45 degrees from vertical, facing down, bed face excluded)
From `report.json`:
- Front shell: 0.0 mm2
- Back shell: 0.03 mm2 (numerical slivers; the hook flanks and window ceilings are exactly 45 degrees)
- Pushers: 0.0 mm2 each
- Fit test: 0.0 mm2
The DB9 jack-screw holes are teardrop shaped and the pusher seats are 45 degree cones to avoid bridges. The DB9 and USB-C cut-outs are open at the shell split, so they need no bridging.

## Previews
- `preview_assembled.png`: front and back 3/4 views (the board, battery and module are not drawn in these two views).
- `preview_section.png`: section at X = 0 and at Y = 60, with the board, LCD stack, battery, module and speaker as translucent envelopes.

## Where each dimension comes from
Official drawing (ES3C28P_Size.pdf, read from the rendered PDF; the 3D STEP was downloaded to `3d/` but not measured):
- Board 50.00 x 86.00, R3.5 corners, 4 holes dia 3.2 at 4.00 mm from the edges (42 x 78 spacing), pad dia 5.6.
- Thicknesses 1.60 PCB, 4.70 SMD max, 10.60 total, front stack 0.5+2.3+0.5+1.0.
- Touch glass 50 x 69.2, 8.22 from the top edge. Visible area 43.6 x 58.05, 10.96 from the top.
- Back view: USB-C centred on the bottom edge. BOOT 13.43 and RESET 13.44 from the sides, 3.26 from the bottom edge.
- Connector centres (from the dimension chains): expansion 4p 18.25 from top, I2C 36.10, speaker 49.65, UART 51.0, BAT 62.82, microSD slot 35.03 (all from the top edge). Mic 10.00 from the side and 4.00 from the top.

Task brief: bezel window 45.2 x 59.45, battery 603450 (6 x 34 x 50).

Assumed (all parameters):
- Battery: Qimoo 803040 (owner ordered, B0FT3C1WRP), 8 x 30 x 40 mm from the size code, not stated in the listing text. Foam pad 1.5 mm.
- MAX3232 module: 33 mm wide, 24 mm from the DB9 flange to the header end, 14 mm high, DB9 centre 6.25 mm above the PCB. I could not open the exact Kiro&Seeu S232TOTTL-MD listing (the Amazon page returned no specs). Sizes come from similar modules: [33 x 32 x 14 mm envelope](https://udvabony.com/product/rs232-to-ttl-converter-module/), [32 x 20 mm board](https://www.amazon.com/Aexit-Accessories-Connector-Access-Control-Converter/dp/B07L3DWMTB). No module mounting holes are assumed; the module sits in a cradle and is held by the top wall. A bare small MAX3232 board without DB9 is roughly 16 x 9 mm (seller listing truncated, unconfirmed).
- DB9: cut-out 17.1 x 8.8 mm with 10 degree sides, jack screws at 24.99 mm spacing, dia 3.2 (standard D-sub values).
- Button height 2.0 mm, USB-C opening 13 x 7 mm, speaker thickness about 4 mm, hole-pad area free of parts.
- Lanyard slot: 5 x 12 mm through slot in the top-left corner of the module bay.
- Microphone: 2 mm hole in the bezel at the drawing position, with a chimney down to the PCB.

## Known limits
- Cable routing from the UART/expansion headers to the module header is not modelled. Bay lanes of about 8 mm exist on both sides of the battery.
- The microSD slot and the RGB LED have no opening. The LED position is not in the PDF and was not extracted from the STEP, so there is no light pipe.
- Snap fingers are 1.0 mm thick PLA with 0.5 mm hooks, estimated strain about 1%. Test on the first print.

## Open questions
1. Battery: is it 603450 (6 x 34 x 50)? Where does the lead exit?
2. Exact S232TOTTL-MD dimensions: board width and length, flange-to-header length, height, mounting holes (measure with calipers or send photos), and which side of the DB9 trapezoid faces the front.
3. RGB LED: do you want a light pipe? Its position needs a measurement from the board.
4. Is 22.3 mm total thickness acceptable? The DB9 module (14 mm) sets the depth; a 603450 alone would allow about 15 mm.
5. Heights of the BOOT/RESET switches and the USB-C plug overmold size you use.
6. Should the microSD slot get a cut-out?

## Module update (owner measured, with photos)
- MAX3232 board 32 x 29 mm, 17 mm from the bottom of the solder pins to the top of the DB9 shell, DB9 about 7 mm past the board edge.
- DB9 raised slightly so the 2.9 mm of solder pins under the module clear the back wall by 0.5 mm.
- Two heat-set insert posts (6.4 mm OD, 3.4 mm hole for the same M2.5 insert) for the module's corner holes at the header end. Secure the module with 2 x M2.5 x 6 screws through its holes into the inserts. Hole position estimated from the photo: about 2.5 mm in from the edges. The module and DB9 opening sit 1.4 mm higher than before so the posts are tall enough for the inserts.
- Backstop: a 2 mm wall across the bay right behind the module's far edge, rising 2 mm above its PCB, so plugging in a DB9 cable cannot push the module inward.
- Jack-screw holes in the end wall widened to 5.8 mm so the module's hex posts pass through.
- The 4-pin header points straight up. There is about 16 mm above the module board, so solder the wires to the pins (or use low-profile right-angle housings); standard Dupont housings on the straight pins are a tight fit.

The official ES3C28P drawing and 3D model are not stored here. Download them from LCDWiki: https://www.lcdwiki.com/res/ES3C28P/ES3C28P_Size.pdf and https://www.lcdwiki.com/res/ES3C28P/ES3C28P_3D.zip

## Buttons (flexure, no loose parts)
BOOT and RESET are pressed through compliant tongues in the back wall. Each tongue is 5 x 9.5 mm, 1.0 mm thick (the wall is 2.0 mm), cut free on three sides by a 0.8 mm U-slot and hinged on the side toward the case centre. A 3 mm post (flared to 4.6 mm at the root) rises from the tongue to 0.5 mm below the switch (0.2 mm was really close in the first print). A small 2.5 mm dimple on the outside marks each button; its roof is the only overhang (a 2.5 mm bridge).
Print `wlc_flex_test.stl` first to check the feel: it is one tongue and post in a small plate. If it is too stiff, lower `FLEX_T` or lengthen `FLEX_L`; if the post touches the switch at rest, raise `FLEX_GAP`.
Set `BTN_MODE = "pusher"` in `wlc_case.py` to go back to separate pushers.

## DB9 orientation
The D-shell cut-out has its wide edge toward the front (screen) side, per the owner. Set `DB9_WIDE_SIDE = "back"` to reverse it.
