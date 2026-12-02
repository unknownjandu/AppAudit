---
policy_id: BUILD-03
severity: BLOCKER
category: build_and_api
last_verified: "2026-12"
---

# Sign and inspect the release artifact

**Policy ID** BUILD-03 · **Severity** BLOCKER · **Category** build_and_api

**Policy reference** [Official guidance 1](https://developer.android.com/studio/publish/app-signing) · Last verified 2026-12-02

## What to Check

Reject a confirmed debug-signed or debuggable production artifact. Missing local signing fields can be expected with CI or EAS-managed credentials.

## How to Detect

Inspect buildTypes.release, signingConfig and merged android:debuggable. Compare the upload certificate fingerprint with Play Console. An upload key and Play app-signing key can legitimately differ.

## Auto-Fix / Resolution

Select the production upload identity from protected build credentials. Remove release debug overrides. Examples use a configured release signing config, a Dart release test, and an EAS build profile fragment respectively.

### Kotlin / Android

Before

```kotlin
signingConfig = signingConfigs.getByName("debug")
```

After

```kotlin
signingConfig = signingConfigs.getByName("release")
isDebuggable = false
```

### Dart / Flutter

Before

```dart
expect(manifestDebuggable, isTrue);
```

After

```dart
expect(manifestDebuggable, isFalse);
```

### TypeScript / React Native or Expo

Before

```typescript
({ developmentClient: true, distribution: 'internal' })
```

After

```typescript
({ developmentClient: false, distribution: 'store', android: { buildType: 'app-bundle' } })
```

**Release verification** Verify the AAB with jarsigner -verify and inspect its signer using keytool -printcert -jarfile. Test the distributed build through an internal track.

## Example Rejection

Illustrative review or preflight outcome: The release artifact is debuggable or signed by an unrecognized upload key.
