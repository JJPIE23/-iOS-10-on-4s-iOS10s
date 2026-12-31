#include "ios10s/feature_gate.h"
#include <errno.h>

static const ios10s_feature_info_t k_features[IOS10S_FEATURE_COUNT] = {
    { IOS10S_FEATURE_OPENGL_ES2, IOS10S_CAPABILITY_UNKNOWN, ENOTSUP, "The GPU target supports ES 2.0; verify the native iOS 9.3.6 renderer before enabling." },
    { IOS10S_FEATURE_DISPLAY_P3, IOS10S_CAPABILITY_UNSUPPORTED, ENOTSUP, "The target display pipeline is limited to the project sRGB profile." },
    { IOS10S_FEATURE_NIGHT_SHIFT, IOS10S_CAPABILITY_UNSUPPORTED, ENOTSUP, "No compatible gamma-matrix implementation is defined." },
    { IOS10S_FEATURE_FORCE_TOUCH, IOS10S_CAPABILITY_UNSUPPORTED, ENOTSUP, "The iPhone 4S has no pressure-sensitive 3D Touch digitizer." },
    { IOS10S_FEATURE_LIVE_PHOTOS, IOS10S_CAPABILITY_UNSUPPORTED, ENOTSUP, "Live Photos capture/playback is outside the initial camera contract." },
    { IOS10S_FEATURE_CAMERA_1080P30, IOS10S_CAPABILITY_UNKNOWN, ENOTSUP, "Verify exact sensor, ISP, and baseline capture service before enabling." },
    { IOS10S_FEATURE_CAMERA_SLOW_MOTION, IOS10S_CAPABILITY_UNSUPPORTED, ENOTSUP, "120/240 fps capture is not part of the target hardware profile." },
    { IOS10S_FEATURE_WIFI_24GHZ, IOS10S_CAPABILITY_UNKNOWN, ENOTSUP, "Confirm exact 9.3.6 BCM4330 firmware and supported modes." },
    { IOS10S_FEATURE_WIFI_5GHZ, IOS10S_CAPABILITY_UNSUPPORTED, ENOTSUP, "The target iPhone 4S Wi-Fi specification is 2.4 GHz." },
    { IOS10S_FEATURE_AWDL, IOS10S_CAPABILITY_UNKNOWN, ENOTSUP, "Verify AWDL support separately; do not assume a successful interface." },
    { IOS10S_FEATURE_BLUETOOTH_BLE, IOS10S_CAPABILITY_UNKNOWN, ENOTSUP, "Bluetooth 4.0 hardware does not prove the bridge is operational." },
    { IOS10S_FEATURE_CONTINUITY, IOS10S_CAPABILITY_UNSUPPORTED, ENOTSUP, "Newer Continuity service requirements are not implemented." },
    { IOS10S_FEATURE_METAL, IOS10S_CAPABILITY_UNSUPPORTED, ENOTSUP, "The project graphics target is OpenGL ES 2.0." }
};

ios10s_feature_info_t ios10s_feature_query(ios10s_feature_t feature) {
    ios10s_feature_info_t unknown = {
        feature, IOS10S_CAPABILITY_UNKNOWN, ENOTSUP, "Unknown feature identifier."
    };
    if ((unsigned)feature >= (unsigned)IOS10S_FEATURE_COUNT) {
        return unknown;
    }
    return k_features[feature];
}

int ios10s_feature_require(ios10s_feature_t feature) {
    ios10s_feature_info_t info = ios10s_feature_query(feature);
    if (info.capability == IOS10S_CAPABILITY_NATIVE ||
        info.capability == IOS10S_CAPABILITY_EMULATED) {
        return 0;
    }
    return info.error_code != 0 ? info.error_code : ENOTSUP;
}

const char *ios10s_capability_name(ios10s_capability_t capability) {
    switch (capability) {
        case IOS10S_CAPABILITY_NATIVE: return "native";
        case IOS10S_CAPABILITY_EMULATED: return "emulated";
        case IOS10S_CAPABILITY_UNSUPPORTED: return "unsupported";
        case IOS10S_CAPABILITY_UNKNOWN:
        default: return "unknown";
    }
}
