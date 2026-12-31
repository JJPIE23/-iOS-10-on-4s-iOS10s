#ifndef IOS10S_FEATURE_GATE_H
#define IOS10S_FEATURE_GATE_H

#ifdef __cplusplus
extern "C" {
#endif

typedef enum {
    IOS10S_FEATURE_OPENGL_ES2 = 0,
    IOS10S_FEATURE_DISPLAY_P3,
    IOS10S_FEATURE_NIGHT_SHIFT,
    IOS10S_FEATURE_FORCE_TOUCH,
    IOS10S_FEATURE_LIVE_PHOTOS,
    IOS10S_FEATURE_CAMERA_1080P30,
    IOS10S_FEATURE_CAMERA_SLOW_MOTION,
    IOS10S_FEATURE_WIFI_24GHZ,
    IOS10S_FEATURE_WIFI_5GHZ,
    IOS10S_FEATURE_AWDL,
    IOS10S_FEATURE_BLUETOOTH_BLE,
    IOS10S_FEATURE_CONTINUITY,
    IOS10S_FEATURE_METAL,
    IOS10S_FEATURE_COUNT
} ios10s_feature_t;

typedef enum {
    IOS10S_CAPABILITY_UNKNOWN = 0,
    IOS10S_CAPABILITY_NATIVE,
    IOS10S_CAPABILITY_EMULATED,
    IOS10S_CAPABILITY_UNSUPPORTED
} ios10s_capability_t;

typedef struct {
    ios10s_feature_t feature;
    ios10s_capability_t capability;
    int error_code;
    const char *reason;
} ios10s_feature_info_t;

/* Conservative static profile; this is not runtime hardware probing. */
ios10s_feature_info_t ios10s_feature_query(ios10s_feature_t feature);

/* Returns 0 only for native/emulated capabilities; otherwise an explicit error.
 * Unknown entries safely return ENOTSUP. */
int ios10s_feature_require(ios10s_feature_t feature);

const char *ios10s_capability_name(ios10s_capability_t capability);

#ifdef __cplusplus
}
#endif
#endif
