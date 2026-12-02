---
policy_id: DATA-01
severity: WARNING
category: privacy_and_data_safety
last_verified: "2026-12"
---

# Reconcile SDK traffic with Data safety

**Policy ID** DATA-01 · **Severity** WARNING · **Category** privacy_and_data_safety

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/10787469) · [Official guidance 2](https://firebase.google.com/docs/android/play-data-disclosure) · [Official guidance 3](https://developers.google.com/admob/android/privacy/play-data-disclosure) · Last verified 2026-12-02

## What to Check

Inventory all data leaving the device, including SDKs, embedded web content and backend forwarding. Evaluate collection and sharing separately and record applicable exceptions.

## How to Detect

For each candidate in the scan, inspect initialization, opt-outs, custom event fields, recipients, contractual roles, and all active Play-distributed versions. Map each payload field to the current Console label. Check actual release traffic and vendor disclosure documentation for the installed version.

## Auto-Fix / Resolution

Remove unnecessary fields from telemetry, then declare the remaining transfers, purposes and choice accurately. These examples remove an email field from a checkout event. Confirm that automatic identifiers and backend enrichment are still accounted for.

### Kotlin / Android

Before

```kotlin
analytics.logEvent("checkout", bundleOf("email" to email))
```

After

```kotlin
analytics.logEvent("checkout", null)
```

### Dart / Flutter

Before

```dart
await analytics.logEvent(name: 'checkout', parameters: {'email': email});
```

After

```dart
await analytics.logEvent(name: 'checkout');
```

### TypeScript / React Native or Expo

Before

```typescript
await logEvent(analytics, 'checkout', { email });
```

After

```typescript
await logEvent(analytics, 'checkout');
```

**Release verification** Run checkout both before and after consent. Inspect payload fields, write down the receiving parties and compare the evidence with the draft form.

## Example Rejection

Illustrative review or preflight outcome: The app declares no collection while the shipped analytics configuration transmits an installation ID.
