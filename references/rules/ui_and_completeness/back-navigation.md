---
policy_id: UI-04
severity: WARNING
category: ui_and_completeness
last_verified: "2026-12"
---

# Let Android back leave dismissible surfaces

**Policy ID** UI-04 · **Severity** WARNING · **Category** ui_and_completeness

**Policy reference** [Official guidance 1](https://developer.android.com/guide/navigation/custom-back/predictive-back-gesture) · [Official guidance 2](https://support.google.com/googleplay/android-developer/answer/9898783) · Last verified 2026-12-02

## What to Check

A failed back gesture can trap reviewers on a paywall, dialog or form. A gesture animation alone is not a submission requirement for every screen.

## How to Detect

Check BackHandler, PopScope, navigation guards and Modals. Exercise system Back and the displayed close control. Check unsaved-change confirmation and the root destination.

## Auto-Fix / Resolution

Allow the navigator's default pop when possible. For a dismissible overlay, handle Back only while it is visible and use the same close action. The React Native example is an Android Modal; the navigation framework handles normal screens.

### Kotlin / Android

Before

```kotlin
BackHandler { }
```

After

```kotlin
BackHandler(enabled = showOffer) { showOffer = false }
```

### Dart / Flutter

Before

```dart
PopScope(canPop: false, child: offerPage)
```

After

```dart
PopScope(canPop: true, child: offerPage)
```

### TypeScript / React Native or Expo

Before

```typescript
<Modal visible={open} onRequestClose={() => {}}>{offer}</Modal>
```

After

```typescript
<Modal visible={open} onRequestClose={() => setOpen(false)}>{offer}</Modal>
```

**Release verification** Try the gesture from both sides, hardware Back and the visible close action. Verify focus and navigation return to the originating screen.

## Example Rejection

Illustrative review or preflight outcome: The optional upgrade modal consumes Back and has no working close action.
