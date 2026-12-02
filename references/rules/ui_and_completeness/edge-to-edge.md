---
policy_id: UI-03
severity: WARNING
category: ui_and_completeness
last_verified: "2026-12"
---

# Keep primary actions clear of system insets

**Policy ID** UI-03 · **Severity** WARNING · **Category** ui_and_completeness

**Policy reference** [Official guidance 1](https://developer.android.com/about/versions/16/behavior-changes-16) · [Official guidance 2](https://support.google.com/googleplay/android-developer/answer/9898783) · Last verified 2026-12-02

## What to Check

On modern Android, content can draw behind system bars. Verify usable touch targets and text on API 35/36 under gesture and three-button navigation, with cutouts, IME and large text.

## How to Detect

Inspect bottom purchase/confirm controls and fixed top headers. Try landscape, font scaling and keyboard visibility. A screenshot without the keyboard misses many inaccessible forms.

## Auto-Fix / Resolution

Apply actual window insets at the owning layout and avoid double padding. Examples protect a bottom action; separately handle keyboard resize on forms and keep scrollable content accessible.

### Kotlin / Android

Before

```kotlin
Box(Modifier.fillMaxWidth()) { ConfirmButton() }
```

After

```kotlin
Box(Modifier.fillMaxWidth().navigationBarsPadding().imePadding()) { ConfirmButton() }
```

### Dart / Flutter

Before

```dart
bottomNavigationBar: confirmButton,
```

After

```dart
bottomNavigationBar: SafeArea(child: confirmButton),
```

### TypeScript / React Native or Expo

Before

```typescript
<View>{confirmButton}</View>
```

After

```typescript
<SafeAreaView edges={['bottom']}>{confirmButton}</SafeAreaView> // react-native-safe-area-context
```

**Release verification** Activate the lowest control with a gesture bar and three-button navigation. Capture before and after on the affected device.

## Example Rejection

Illustrative review or preflight outcome: A purchase confirmation is obscured by system navigation and cannot be tapped.
