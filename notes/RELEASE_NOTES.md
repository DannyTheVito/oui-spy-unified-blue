# OUI-APEX v0.7.1

## First release of this continuation

This is the first release from [DannyTheVito/oui-spy-unified-blue](https://github.com/DannyTheVito/oui-spy-unified-blue), an unofficial continuation of Luke Switzer's OUI-Spy Unified Blue, whose original repository is no longer online. Thanks to Luke and to colonelpanichacks, whose work this is built on. Neither is involved in this version, so please report problems here, not to them.

The features are the same as Luke's v0.7.1. What changed is who signs the updates.

> [!IMPORTANT]
> **Coming from Luke's version? Nothing updates by itself.**
> - **App:** this one has a new app ID, so it installs next to the old app and starts empty. Export anything you want to keep, then uninstall the old app so the two don't compete for your board.
> - **Boards:** a board running Luke's firmware refuses updates from here. Flash it once over USB with the [web flasher](https://dannythevito.github.io/oui-spy-unified-blue/) or the `-usb.tar.gz` file for your board. After that, the app can update it.

### What changed from Luke's v0.7.1

- Firmware updates and app updates are checked against this project's own signing key.
- The Android app has its own app ID, `io.github.dannythevito.ouispy`, and its own signing certificate.
- Update checks, links and the web flasher point to this repository.
- Only Android has a ready-made app. For iPhone and macOS, build it from source.
- To build it yourself: a scanner with mesh turned off for the ESP32-S3 DevKitC, `v3_app_controlled_s3_devkitc_nomesh`.
- [SECURITY.md](https://github.com/DannyTheVito/oui-spy-unified-blue/blob/companion/SECURITY.md) lists the known limits, including the default Bluetooth PIN and unencrypted mesh.

### What has been tested

The Android app on an Android 15 phone, connected to an ESP32-S3 N16R8 DevKitC scanner. The other firmware builds, managers and over-the-air updates have not been tried on hardware for this release.

In the web flasher, v0.7.0 and older are still Luke's builds. A board flashed with one of those won't take updates from here.

## Already in Luke's v0.7.1

### USB boards

When a board missed a reply over USB, the app used to stop talking to it. The board dropped the link a few seconds later, and the connection never came back. Now the app keeps the link alive while it waits, and one missed reply only fails that one command. If the link drops while the app is still setting it up, the app reconnects on its own.

On ESP32-S3 boards, the missed replies came from the board losing some of its USB serial output. This affects the XIAO ESP32-S3 and the S3 DevKitC, as node or manager. The v0.7.1 S3 firmware fixes it.

This fix doesn't change the C3, C5 or WROOM firmware.

### Node GPS on the map

A node with a GPS module and a fix now shares its position with the manager, and the manager passes it to the app. The map draws GPS nodes with their own markers, and a node you placed by hand keeps its marker too. Triangulation uses a node's GPS position only if you haven't placed it by hand.

The node menu shows a GPS line with the position and altitude, or "No GPS fix in the last 60s". The node doesn't resend a fix that stops updating. Both the node and the manager need v0.7.1 firmware.

### Scanning without location

If location permission or location services are off, START now scans anyway instead of stopping. The app tells you "Scanning still runs. Nothing shows on the map."

### Flock

**OUI-only matches** is on by default, the same as upstream flock-you. The switch under SETTINGS → Detection & Alerts → **What to Watch For** and **Report OUI-only WiFi hits** under SETTINGS → Node → **Flock Detection** are the same setting now. The app sends it to the board when you connect and whenever you change it.

### Fixes

- Alert notifications no longer repeat words from the title in the line under it.
- On iPhone, the Live Activity now shows the alert icons under the count on the lock screen.
- The WDGWars card shows your total uploads across all your API keys and when you last uploaded, instead of the local Flock camera count.
- A WDGWars upload keeps waiting while the server is still processing it, for up to 10 minutes, instead of giving up after 30 seconds. The result message names the session by its start time.
- On **Detections** → **History**, map pins use the same icons as the main map, and drones show as drone pins. Each pin has a bigger tap area.
- The web flasher now loads esptool-js 0.7.1.
