---
policy_id: PAY-02
severity: BLOCKER
category: monetization
last_verified: "2026-12"
---

# Show the actual commitment before purchase

**Policy ID** PAY-02 · **Severity** BLOCKER · **Category** monetization

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9900533) · Last verified 2026-12-02

## What to Check

Place localized total price, billing period, automatic renewal, trial duration, conversion price and cancellation terms before the purchase action. Annual plans must clearly show the total charged.

## How to Detect

Trace every experiment, locale and trial-eligibility branch. Compare visible text with the selected ProductDetails pricing phases. Check the first view at large font scale for hidden text or misleading emphasis.

## Auto-Fix / Resolution

When free functionality exists, show a clearly visible dismiss or continue-free control on the first offer screen. Test light and dark themes, a small display, large text and a translated locale. Tap the actual control, try system Back separately, and check where each lands. Inspect clipped hit areas, an overlay intercepting input, a delayed close icon or an accessibility label that says “Close” while the callback starts billing. Record a screenshot and the destination reached. For a genuinely paid-only app, verify pricing and reviewer access instead of expecting a free tier.

Repeat after a Play Console offer or remote-config change, even when the app binary is identical. Compare the exact offer shown in-app to the Play sheet for the same tester and region.

Build the terms from the selected store offer. Hide trial copy for ineligible accounts. Examples show one English trial branch with localized price, period and duration supplied by the offer model; localize the full sentence in production.

### Kotlin / Android

Before

```kotlin
Text("Start free")
```

After

```kotlin
Text("$trialDuration free, then $price per $period. Renews automatically until canceled.")
```

### Dart / Flutter

Before

```dart
const Text('Try free')
```

After

```dart
Text('$trialDuration free, then $price per $period. Renews automatically until canceled.')
```

### TypeScript / React Native or Expo

Before

```typescript
<Text>Start free</Text>
```

After

```typescript
<Text>{trialDuration} free, then {price} per {period}. Renews automatically until canceled.</Text>
```

**Release verification** Capture eligible and ineligible screens. Confirm the same product and pricing phases appear in Google's purchase sheet.

## Example Rejection

Illustrative review or preflight outcome: A trial says Free today while the renewal charge and interval appear only after tapping purchase.
