# Driver and service verification ledger

**All entries below are proposed search targets, not claims that an exact kext name has been verified on iOS 9.3.6 n94ap.**

| Subsystem | Proposed target from project brief | Evidence needed |
|---|---|---|
| Display | AppleMobileCLCD / IOMobileFramebuffer | Kernelcache symbols, IORegistry class, framebuffer mode |
| Touch | AppleMultitouchSPI | IOService tree, HID event trace |
| Camera | AppleH4Cam / FigCapture | Kernel extensions, sensor registry, capture tests |
| Wi-Fi | AppleBCMWLAN / BCM4330 | Loaded modules, firmware version, IO80211 registry |
| Bluetooth | AppleH4Transport | UART transport, HCI controller info, BLE scan test |
| Audio | AppleCS42L61 | Codec service, route enumeration, 44.1/48 kHz loopback |
| Cellular | AppleBaseband / CommCenter | Baseband version, transport, carrier/variant info |
| GPS | locationd / receiver services | Location service and GPS test with privacy enabled |
| Motion | LIS331DLH / L3G4200D / AK8975 | IORegistry, sensor values and calibration |
| Light/proximity | ISL29003 | IORegistry and sensor event test |
| Power | AppleD1881PMU / AppleGasGauge | Battery/power source registry |
| Dock/USB | AppleUSBDeviceMux | USB device tree and sync/charging test |
| Buttons/haptics | AppleARMGPIO | HID/button events and vibration test |

## Evidence rules

1. Capture the complete class name and provider chain from IORegistry.
2. Record whether a name is a kext bundle, IOKit class, daemon, private framework, or userland service. These are not interchangeable.
3. Confirm bundle identifiers and versions from the exact 9.3.6 firmware.
4. Verify actual availability on the specific 4S variant.
5. Mark each result `verified`, `not found`, or `unknown`, with evidence and firmware hash.

Do not write a bridge based on a proposed name alone.
