---
policy_id: PAY-04
severity: BLOCKER
category: monetization
last_verified: "2026-12"
---

# Make cancellation accessible

**Policy ID** PAY-04 · **Severity** BLOCKER · **Category** monetization

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9900533) · [Official guidance 2](https://developer.android.com/google/play/billing/subscriptions) · Last verified 2026-12-02

## What to Check

Provide an easy-to-use online cancellation method and a clearly labelled way to access it in the app. Uninstalling, deleting a profile or emailing support can leave the subscription running.

## How to Detect

Follow Profile → subscription management as an active subscriber. Validate the Play subscription link and distinguish cancellation of future renewal from immediate loss of prepaid access.

## Auto-Fix / Resolution

Add a management control to account settings. Open the Play subscriptions center, or the correct management URL for the provider. Display how long access continues after cancellation.

### Kotlin / Android

Before

```kotlin
Text("Email support to cancel")
```

After

```kotlin
TextButton(onClick = { uriHandler.openUri("https://play.google.com/store/account/subscriptions") }) { Text("Manage subscription") }
```

### Dart / Flutter

Before

```dart
const Text('Uninstall to cancel')
```

After

```dart
TextButton(onPressed: () => launchUrl(Uri.https('play.google.com', '/store/account/subscriptions')), child: const Text('Manage subscription'))
```

### TypeScript / React Native or Expo

Before

```typescript
<Text>Contact us to cancel</Text>
```

After

```typescript
<Button title="Manage subscription" onPress={() => Linking.openURL('https://play.google.com/store/account/subscriptions')} />
```

**Release verification** Cancel with a test account and reopen the app. Verify renewal stops while paid-through access is preserved.

## Example Rejection

Illustrative review or preflight outcome: Subscribers can buy in the app but cannot locate a working cancellation method.
