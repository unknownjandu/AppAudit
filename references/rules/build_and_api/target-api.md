---
policy_id: BUILD-01
severity: BLOCKER
category: build_and_api
last_verified: "2026-12"
---

# Target the correct submission API

**Policy ID** BUILD-01 · **Severity** BLOCKER · **Category** build_and_api

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/11926878) · Last verified 2026-12-02

## What to Check

For public new mobile apps and updates the 2026-08-31 floor is API 36. Wear OS and Automotive use 35, TV and XR use 34. Permanently private enterprise apps and discoverability of existing releases have different rules.

## How to Detect

Inspect the shipping application module, convention plugins, flavor and generated manifest. An SDK installed on the workstation or a compileSdk value says nothing about the final target.

## Auto-Fix / Resolution

Upgrade compatible tooling and dependencies, then set the shipping target. Flutter uses the Android host DSL. The Dart example adds a host-side release inspection guard. Expo managed builds need a compatible SDK and a new native build.

### Kotlin / Android

Before

```kotlin
targetSdk = 35
```

After

```kotlin
targetSdk = 36
```

### Dart / Flutter

In `android/app/build.gradle.kts`, set `android.compileSdk = 36` and `android.defaultConfig.targetSdk = 36` for the mobile submission, or upgrade to a Flutter toolchain whose Android defaults supply them. Rebuild with `flutter build appbundle --release`. The following Dart test consumes the target extracted from that bundle.

Before

```dart
expect(targetFromBundle, greaterThanOrEqualTo(35));
```

After

```dart
expect(targetFromBundle, greaterThanOrEqualTo(36));
```

### TypeScript / React Native or Expo

Before

```typescript
['expo-build-properties', { android: { targetSdkVersion: 35 } }]
```

After

```typescript
['expo-build-properties', { android: { compileSdkVersion: 36, targetSdkVersion: 36 } }]
```

**Release verification** Inspect targetSdkVersion in the actual AAB manifest with bundletool. Exercise Android 16 behavior changes on a device.

## Example Rejection

Illustrative review or preflight outcome: A mobile update built with target 35 fails the submission requirement.
