---
policy_id: PERM-04
severity: BLOCKER
category: permissions
last_verified: "2026-12"
---

# Match each foreground service to its actual work

**Policy ID** PERM-04 · **Severity** BLOCKER · **Category** permissions

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/13392821) · [Official guidance 2](https://developer.android.com/develop/background-work/services/fgs/service-types) · Last verified 2026-12-02

## What to Check

For apps targeting 34+, a service promoted to foreground needs its valid type and corresponding permissions/prerequisites. An ordinary bound service usually needs no foreground type.

## How to Detect

Trace startForegroundService through startForeground to the exact service in the release manifest. Identify actual work, start context, notification, runtime grants, and Play Console FGS declaration.

## Auto-Fix / Resolution

For a genuine player, update the Android host manifest. Keep the service's existing class name, intent filters and export settings. Flutter and bare React Native use the same host manifest. In an Expo prebuild project, apply these entries through the playback plugin or a config plugin so they survive regeneration.

```xml
<!-- Direct children of <manifest> -->
<uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
<uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK" />

<!-- Inside <application>, on the service that actually plays media -->
<service android:name=".PlaybackService"
         android:exported="false"
         android:foregroundServiceType="mediaPlayback" />
```

For a private playback service the example uses `exported="false"`. A service supporting external media clients needs its own access design. For short UI work, avoid starting a service. The following tests check the merged release manifest.

### Kotlin / Android

Before

```kotlin
check(service != null)
```

After

```kotlin
check("mediaPlayback" in service.types && playbackPermission in manifestPermissions)
```

### Dart / Flutter

Before

```dart
expect(service, isNotNull);
```

After

```dart
expect(service.types, contains('mediaPlayback'));
expect(permissions, contains('android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK'));
```

### TypeScript / React Native or Expo

Before

```typescript
expect(service).toBeDefined();
```

After

```typescript
expect(service.types).toContain('mediaPlayback');
expect(permissions).toContain('android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK');
```

**Release verification** Start playback from a visible activity on API 34+, dismiss the UI, pause and stop playback. Check the notification and logcat for type and permission exceptions.

## Example Rejection

Illustrative review or preflight outcome: The playback feature crashes on Android 14 because the promoted service has no valid declared type.
