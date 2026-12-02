---
policy_id: PERM-03
severity: BLOCKER
category: permissions
last_verified: "2026-12"
---

# Scope visibility of other installed apps

**Policy ID** PERM-03 · **Severity** BLOCKER · **Category** permissions

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/10158779) · Last verified 2026-12-02

## What to Check

QUERY_ALL_PACKAGES needs an eligible core purpose and declaration. Opening a map, email or web link usually needs no inventory.

## How to Detect

Locate PackageManager.getInstalledApplications and wrappers enumerating packages. Identify the consumer of that list, and inspect merged queries and plugin-added permissions.

## Auto-Fix / Resolution

Remove the broad permission and enumeration. Launch the specific intent and handle absence, or declare narrow queries when discovery is essential. Examples open the address with the user's chosen handler.

### Kotlin / Android

Before

```kotlin
packageManager.getInstalledApplications(0)
```

After

```kotlin
try { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(mapUri))) }
catch (e: ActivityNotFoundException) { showAddress() }
```

### Dart / Flutter

Before

```dart
await InstalledApps.getInstalledApps();
```

After

```dart
if (!await launchUrl(Uri.parse(mapUri))) showAddress();
```

### TypeScript / React Native or Expo

Before

```typescript
await installedApps.getApps();
```

After

```typescript
await Linking.openURL(mapUri).catch(() => showAddress());
```

**Release verification** Test with no handler and with two handlers. Inspect the merged manifest and check telemetry for uploaded package lists.

## Example Rejection

Illustrative review or preflight outcome: A store locator inventories all installed apps solely to open a map.
