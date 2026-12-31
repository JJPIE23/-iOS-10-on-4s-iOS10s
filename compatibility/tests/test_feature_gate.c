#include "ios10s/feature_gate.h"
#include <assert.h>
#include <errno.h>
#include <stdio.h>

int main(void) {
    ios10s_feature_info_t es2 = ios10s_feature_query(IOS10S_FEATURE_OPENGL_ES2);
    ios10s_feature_info_t p3 = ios10s_feature_query(IOS10S_FEATURE_DISPLAY_P3);
    ios10s_feature_info_t ble = ios10s_feature_query(IOS10S_FEATURE_BLUETOOTH_BLE);
    ios10s_feature_info_t invalid = ios10s_feature_query((ios10s_feature_t)999);

    assert(es2.capability == IOS10S_CAPABILITY_UNKNOWN);
    assert(ios10s_feature_require(IOS10S_FEATURE_OPENGL_ES2) == ENOTSUP);
    assert(p3.capability == IOS10S_CAPABILITY_UNSUPPORTED);
    assert(ios10s_feature_require(IOS10S_FEATURE_DISPLAY_P3) == ENOTSUP);
    assert(ble.capability == IOS10S_CAPABILITY_UNKNOWN);
    assert(ios10s_feature_require(IOS10S_FEATURE_BLUETOOTH_BLE) == ENOTSUP);
    assert(invalid.capability == IOS10S_CAPABILITY_UNKNOWN);
    assert(ios10s_feature_require((ios10s_feature_t)999) == ENOTSUP);
    puts("iOS10s feature gate tests passed");
    return 0;
}
