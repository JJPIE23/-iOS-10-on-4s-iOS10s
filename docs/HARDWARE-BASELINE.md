# Hardware baseline — iPhone 4S

| Field | Project value | Verification |
|---|---|---|
| Product | iPhone 4S / iPhone4,1 | Confirm from device |
| Board | n94ap | Confirm from device / firmware |
| SoC | Apple A5, S5L8940 family | Confirmed target assumption |
| CPU | dual-core Cortex-A9, ARMv7 | Confirm from device |
| GPU | PowerVR SGX543MP2 | Confirmed target assumption |
| RAM | 512 MB physical | Confirmed target assumption |
| Display | 960×640, 2× | Confirm from IORegistry |
| Native OS | iOS 9.3.6 | Record exact build number |
| Wi-Fi | BCM4330 family; 2.4 GHz 802.11n target | Verify kext/firmware |
| Bluetooth | Bluetooth 4.0 / BLE target | Verify transport and services |
| Cellular | Qualcomm MDM6610 family | Variant/carrier dependent |
| Connector | 30-pin dock | Confirm device |

## Variant warning

The iPhone 4S existed in multiple regional/carrier configurations. Baseband capabilities, bands, and device identifiers must be confirmed for the actual unit. Do not describe all 4S units as supporting the same CDMA/GSM configuration.

## Required evidence bundle

For each test device, store:
- OS build, product type, and board configuration.
- IORegistry dump.
- Kernelcache SHA-256 and firmware build identifier.
- Relevant boot logs and test date.

Never place personal identifiers, serial numbers, IMEI, or modem identifiers in a public repository.
