---
policy_id: PERM-02
severity: BLOCKER
category: permissions
last_verified: "2026-12"
---

# Justify location access while the app is closed

**Policy ID** PERM-02 · **Severity** BLOCKER · **Category** permissions

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9799150) · Last verified 2026-12-02

## What to Check

A release requesting background location needs a qualifying core feature, prominent disclosure, consent and the applicable Play declaration. A permission string alone is a review lead.

## How to Detect

Compare ACCESS_BACKGROUND_LOCATION with the actual user journey, plugin modes and running services. Inspect any disclosure before the OS prompt and the location video submitted to Play.

## Auto-Fix / Resolution

For a one-off nearby search, request foreground access only. Disable background updates, remove the permission from all release manifests and use the least precise location that works. The examples replace ongoing tracking with a user-initiated lookup after foreground authorization.

### Kotlin / Android

Before

```kotlin
client.requestLocationUpdates(request, callback, looper)
```

After

```kotlin
client.getCurrentLocation(Priority.PRIORITY_BALANCED_POWER_ACCURACY, cancellationToken)
```

### Dart / Flutter

Before

```dart
Geolocator.getPositionStream().listen(showNearby);
```

After

```dart
final position = await Geolocator.getCurrentPosition();
showNearby(position);
```

### TypeScript / React Native or Expo

Before

```typescript
await Location.startLocationUpdatesAsync(taskName, options);
```

After

```typescript
const p = await Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.Balanced });
showNearby(p);
```

**Release verification** Deny the permission, allow approximate location, and background the app. Check that location reads stop and the rest of the app remains usable.

## Example Rejection

Illustrative review or preflight outcome: A nearby search tracks people after they close the app without an eligible core feature.
