---
policy_id: DATA-04
severity: WARNING
category: privacy_and_data_safety
last_verified: "2026-12"
---

# Gate ad requests on the applicable consent state

**Policy ID** DATA-04 · **Severity** WARNING · **Category** privacy_and_data_safety

**Policy reference** [Official guidance 1](https://support.google.com/admob/answer/13554020) · [Official guidance 2](https://developers.google.com/admob/android/privacy) · Last verified 2026-12-02

## What to Check

For applicable ad serving, verify region, publisher configuration and Google-certified consent management platform. UMP is one option. Dependency absence alone cannot establish a violation.

## How to Detect

Trace process start, ad preloading, mediation initialization and privacy options. Check that consent information is refreshed and the ad gate is respected for new, returning, declining and under-age users.

## Auto-Fix / Resolution

Refresh consent on each launch and present any required form. Within its completion path, use the SDK's eligibility signal and ensure initialization is idempotent. Provide the required privacy-options entry point. The examples use UMP and react-native-google-mobile-ads.

### Kotlin / Android

Before

```kotlin
loadAd()
```

After

```kotlin
if (consentInformation.canRequestAds()) loadAdOnce()
```

### Dart / Flutter

Before

```dart
await loadAd();
```

After

```dart
if (await ConsentInformation.instance.canRequestAds()) await loadAdOnce();
```

### TypeScript / React Native or Expo

Before

```typescript
await loadAd();
```

After

```typescript
const info = await AdsConsent.getConsentInfo();
if (info.canRequestAds) await loadAdOnce();
```

**Release verification** Run the consent test geography in a test build, decline, reopen and change the choice. Inspect the first outgoing ad request and mediated adapters.

## Example Rejection

Illustrative review or preflight outcome: The release requests ads before the applicable consent flow has finished.
