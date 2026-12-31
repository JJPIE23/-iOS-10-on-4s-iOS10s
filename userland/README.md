# Userland inventory

The target is a reduced iOS 10 userland hosted against the native iOS 9.3.6 kernel baseline. No Apple frameworks or applications are included.

## Inventory workflow

1. Extract the matching iOS 10 IPSW using tools you are authorized to use.
2. Record each Mach-O architecture, UUID, linked dylibs, load commands, imports, and exports.
3. Compare dependencies against the exact 9.3.6 baseline.
4. Build a dependency graph before removing frameworks or daemons.
5. Keep a denylist of unavailable capabilities, and ensure clients handle explicit unsupported errors.
6. Remove assets only after a dependency scan proves they are not referenced.

## Candidate removals (not yet applied)

Metal, ForceTouch/3D Touch, LocalAuthentication/BiometricKit, PassKit NFC, WatchConnectivity, HealthKit, HomeKit, CarPlay, Siri/Spotlight/duet-related daemons, and optional stock apps are candidates for investigation.

Do not delete launch daemons or frameworks by name alone. Dependencies may be indirect, and launchd jobs can be required by other services. Preserve original images and manifests for recovery.
