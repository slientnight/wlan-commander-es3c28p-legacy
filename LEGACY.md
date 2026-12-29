# Legacy: Hosyond / LCDWiki ES3C28P and ES3C35P console

This repository is a read-only snapshot of the WLAN Commander console work for the Hosyond / LCDWiki
ESP32-S3 touch boards (ES3C28P 2.8 inch and ES3C35P 3.5 inch). Development moved to the Waveshare
ESP32-S3-Touch-LCD-3.5. This copy is kept so the two existing boards and their printed cases can
still be rebuilt and reflashed.

Snapshot: branch `feature/s3-touch-2.8` of slientnight/wlan-commander-esp32 at commit `15a1417`
(Dec 29 2026).

## What is here

- Firmware: `firmware/wlc_admin_console/` with the touchscreen UI, settings, PSRAM memory fix and the
  Windows 11 USB network (CDC-NCM) fix. Build with `firmware/wlc_admin_console/build.sh es3c28p` or
  `es3c35p` (Arduino CLI, esp32 core 3.3.11).
- Case: `hardware/es3c28p-case/` (screws and snaps versions, 3MF and STL, plus the generator
  `wlc_case.py`). Flush-mount DB9, flexure buttons, wire bulge, M2.5 heat-set inserts.
- Docs: `docs/es3c28p-hardware.md`, `docs/es3c35p-hardware.md`, `docs/es3c28p-ui-decisions.md`.

## Binaries

The release in this repository has the last firmware builds (test build 4) and the case 3MF files.

- `*-app.bin`: flash at `0x10000`, keeps settings.
- `*-merged.bin`: flash at `0x0`, full wipe (16,777,216 bytes).

```
python -m esptool --chip esp32s3 --port COM27 --baud 460800 write_flash 0x10000 wlc-es3c28p-app.bin
```

## Status

The 2.8 inch board and the case were tested by hand on one board. The 3.5 inch ES3C35P build was
never tested on hardware. No further changes are planned here.
