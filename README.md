# WLAN Commander console on the Hosyond ES3C28P (legacy, archived)

This is my port of the [WLAN Commander](https://wlancommander.com/) serial console firmware to the Hosyond / LCDWiki ESP32-S3 touch boards: the ES3C28P (2.8 inch) and the ES3C35P (3.5 inch). It includes a 3D-printed handheld case for the 2.8 inch board.

**This repository is archived and read only.** WiFivomFranMan and I decided to standardize on the [Waveshare ESP32-S3-Touch-LCD-3.5](https://www.waveshare.com/esp32-s3-touch-lcd-3.5.htm) board for the console. New work happens on that board in [WiFivomFranMan/wlan-commander-esp32](https://github.com/WiFivomFranMan/wlan-commander-esp32) and on the `feature/waveshare-s3-3.5` branch of my fork. I keep this copy so I can still reflash my two ES3C28P boards and reprint their cases.

| | |
|---|---|
| ![Case with the screen on](docs/legacy-images/case-screen-on.jpg) | ![DB9 module in the printed case](docs/legacy-images/case-db9-module.jpg) |
| The printed case on the 2.8 inch board | The MAX3232 DB9 module in its cradle |
| ![Board and cable in the case](docs/legacy-images/case-board-and-wires.jpg) | ![First fit check of the module](docs/legacy-images/case-module-fit.jpg) |
| The board in the case, with the side-entry cable | First fit check of the DB9 module |

The original WLAN Commander README is in [`README-upstream.md`](README-upstream.md).

## What I did

### Firmware (`firmware/wlc_admin_console/`)

- **Board support:** I added build targets for the ES3C28P and the ES3C35P (`build.sh es3c28p` and `build.sh es3c35p`). The ES3C35P uses the ST77922 panel and has only one serial port.
- **Touchscreen UI:** I built it in LVGL. It has a Home tab, a Ports tab, a Conn tab with the SSH command and address, and a More tab. More covers display and sound, USB mode, connection mode, Bluetooth range, the status light, device info, setup help, touch calibration and restart.
- **Touch calibration:** a 4-point calibration runs on first start and is also in the menu.
- **Safety rules on the screen:**
  - The screen never shows or changes keys, passwords, Wi-Fi credentials or the security tier.
  - Risky changes (USB mode, connection mode, restart) need a press of the physical BOOT button.
  - Changes made on the screen undo themselves unless you confirm them.
- **Setup points to the WLAN Commander app:** you connect over Bluetooth and set the hotspot or Wi-Fi in the app's Settings, then Connection. There is no pairing QR code.
- **Memory fix:** LVGL uses PSRAM and large allocations go to external memory. Free internal RAM went from about 2 KB to about 68 KB, which fixed Bluetooth dropping.
- **Battery:** the screen shows the charge level. The battery voltage is read through the board's divider on GPIO9.
- **Windows 11 USB network fix:** Windows update KB5124008 made the board's USB network adapter (CDC-NCM) fail with Code 10.
  - The cause was two network buffer settings in the bundled TinyUSB that Windows no longer accepts.
  - I worked around it at link time and tested it on an ES3C28P and on a no-screen ESP32-S3.
  - I reported it upstream as [issue #2](https://github.com/WiFivomFranMan/wlan-commander-esp32/issues/2), with the fix in [pull request #3](https://github.com/WiFivomFranMan/wlan-commander-esp32/pull/3).
- **Usability:** an independent usability review checked the screens, and its 12 recommendations are applied in test build 4.

### Case (`hardware/es3c28p-case/`)

![Case model, assembled](hardware/es3c28p-case/preview_assembled.png)

- **Generator:** a parametric Python script, `wlc_case.py`, builds the case. It comes in two versions: `screws/` (M2.5 heat-set inserts and countersunk screws) and `snaps/` (snap fingers and locating pegs). Both print in PLA without supports.
- **Size:** 54.6 × 122.6 × 25.3 mm. It holds a Qimoo 803040 1000 mAh battery, a 40 × 28 mm speaker and one MAX3232 DB9 module.
- **Buttons:** BOOT and RESET are pressed through flexible tongues printed into the back wall, so there are no loose parts. The post tips sit 0.8 mm from the switches.
- **DB9 mount:** the DB9 is flush-mounted, so the cable plug and its screws seat fully. The module sits on support pads with pockets for the DB9 tab solder joints. It's held by two screws into heat-set inserts and a backstop.
- **Wire channel:** a 1.5 mm bulge on the connector side leaves room for the side-entry cable plugs.
- **Insert holes:** 3.4 mm, for M2.5 inserts with a 3.4 to 3.5 mm knurl.
- **Other renders** in the case folder: `preview_section.png`, `preview_db9_flush.png`, `preview_cradle_tabs.png`, `preview_bulge_top.png`.

| | |
|---|---|
| ![Flush DB9](hardware/es3c28p-case/preview_db9_flush.png) | ![Module cradle](hardware/es3c28p-case/preview_cradle_tabs.png) |
| Flush DB9: end wall and side section | MAX3232 cradle with tab pockets |

### Related

- An RJ45 console board, with two ports and a MAX3232-class transceiver, designed for this console: [slientnight/wlc-rs232-rj45-board](https://github.com/slientnight/wlc-rs232-rj45-board) (KiCad, JLCPCB-ready, not built yet).

## Binaries

The [es3c28p-legacy-final](../../releases/tag/es3c28p-legacy-final) release has:

- `wlc-es3c28p-app.bin` and `wlc-es3c28p-merged.bin` for the 2.8 inch board, test build 4.
- `wlc-es3c35p-app.bin` and `wlc-es3c35p-merged.bin` for the 3.5 inch board, test build 4. Never tested on hardware.
- `wlc-s3-app.bin` and `wlc-s3-merged.bin` for the no-screen ESP32-S3, with the Windows 11 USB fix.
- `wlc_case_screws.3mf`, `wlc_case_snaps.3mf` and `wlc_flex_test.stl`.

`*-app.bin` flashes at `0x10000` and keeps settings. `*-merged.bin` flashes at `0x0` and wipes everything (16,777,216 bytes).

```
python -m esptool --chip esp32s3 --port COM27 --baud 460800 write_flash 0x10000 wlc-es3c28p-app.bin
```

## Status when archived (Dec 29 2026)

- **ES3C28P:** firmware and case tested by hand on my boards. Bluetooth, the touchscreen and the USB network on Windows 11 all work.
- **ES3C35P:** builds, but was never tested on hardware.
- **Screens:** the test build 4 screen changes were not yet checked on a board.
- **Case:** printed and adjusted several times. The last changes (flush DB9, 0.8 mm button gap, light pipe removed) are in the files but not yet printed.

No further changes are planned here.
