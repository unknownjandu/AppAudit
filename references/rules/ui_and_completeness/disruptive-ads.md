---
policy_id: UI-05
severity: BLOCKER
category: ui_and_completeness
last_verified: "2026-12"
---

# Unexpected full-screen ads and false close controls

**Policy ID** UI-05 · **Severity** BLOCKER · **Category** ui_and_completeness

**Policy reference** [Google Play ads policy, Disruptive Ads and Better Ads Experiences](https://support.google.com/googleplay/android-developer/answer/9857753) · Last verified 2026-12

## What to Check

A full-screen ad may interrupt the action the user just chose, obscure an expected control or present a false close target. A verified deceptive placement is a blocker. A dependency or ad-loading callback alone needs a device check. Identify truly opt-in rewarded placements separately.

## How to Detect

Run the release placement with test ads. Start a level, navigate back, and resume after backgrounding. Try cold and warm ad caches and a slow connection. Trace who owns the placement when loading finishes. An ad that was appropriate on a completed-level screen can become disruptive after the user has left it. Try the SDK-provided close control once available and record whether it dismisses the ad, opens the store or accidentally starts another action.

## Auto-Fix / Resolution

Preload without displaying. If an interstitial is appropriate at a natural break, show a ready ad only while that break is current. Skip the opportunity when the ad arrives late. Keep the SDK's dismissal controls unobstructed. The snippets show the load callback in a level-based game; rendering at a later eligible break is a separate decision.

### Kotlin / Android

Before

```kotlin
override fun onAdLoaded(ad: InterstitialAd) { ad.show(activity) }
```

After

```kotlin
override fun onAdLoaded(ad: InterstitialAd) { readyInterstitial = ad }
```

### Dart / Flutter

Before

```dart
onAdLoaded: (ad) => ad.show(),
```

After

```dart
onAdLoaded: (ad) { readyInterstitial = ad; },
```

### TypeScript / React Native or Expo

Before

```typescript
interstitial.addAdEventListener(AdEventType.LOADED, () => interstitial.show());
```

After

```typescript
interstitial.addAdEventListener(AdEventType.LOADED, () => { readyInterstitial = interstitial; });
```

**Release verification** Tap Start while the ad is loading. Confirm gameplay starts and the late load leaves it uninterrupted. Test a completed-level break separately. Dismiss any eligible interstitial and confirm the next tap reaches the expected screen.

## Example Rejection

Illustrative scenario: tapping Start begins the level and immediately covers it with an unexpected full-screen ad.
