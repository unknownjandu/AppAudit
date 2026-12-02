---
policy_id: BUILD-02
severity: MAYBE
category: build_and_api
last_verified: "2026-12"
---

# Check native libraries on 16 KB devices

**Policy ID** BUILD-02 · **Severity** MAYBE · **Category** build_and_api

**Policy reference** [Official guidance 1](https://developer.android.com/guide/practices/page-sizes) · Last verified 2026-12-02

## What to Check

For submissions targeting Android 15+ that support 64-bit devices, check native code in the delivered artifact. Flutter engines, Hermes and third-party AARs may add libraries to an otherwise managed project.

## How to Detect

Inventory lib/arm64-v8a and x86_64 in generated APKs. Check ELF LOAD alignment with llvm-objdump -p and APK packaging with zipalign -c -P 16 -v 4 app.apk. A passing ZIP alignment check alone covers only packaging.

## Auto-Fix / Resolution

Upgrade the engine and every incompatible prebuilt library. Use AGP 8.5.1+ for packaging and NDK r28+ for default 16 KB alignment of rebuilt native code. When maintaining a CMake library on an older compatible NDK, apply the linker settings to its actual shared-library target and rebuild every affected ABI. A prebuilt dependency needs a compatible vendor build.

```cmake
target_link_options(trail_native PRIVATE
    "-Wl,-z,max-page-size=16384"
    "-Wl,-z,common-page-size=16384")
```

At runtime replace fixed page assumptions in native code with `sysconf(_SC_PAGESIZE)`. These changes belong to the native build whether its caller uses Kotlin, Dart FFI or React Native. The checks below validate a dedicated 16 KB test device using `adb shell getconf PAGE_SIZE`. Also keep a 4 KB device in compatibility testing.

### Kotlin / Android

Before

```kotlin
check(pageSize == 4096)
```

After

```kotlin
check(pageSize == 16384) // dedicated 16 KB test device
```

### Dart / Flutter

Before

```dart
expect(devicePageSize, 4096);
```

After

```dart
expect(devicePageSize, 16384); // dedicated compatibility job
```

### TypeScript / React Native or Expo

Before

```typescript
expect(pageSize).toBe(4096);
```

After

```typescript
expect(pageSize).toBe(16384); // dedicated compatibility job
```

**Release verification** Run the native features on a device returning 16384. Archive the ELF and packaging checks for the same build.

## Example Rejection

Illustrative review or preflight outcome: An included arm64 library assumes 4096-byte pages and the app fails on the compatibility device.
