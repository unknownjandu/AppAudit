---
policy_id: DATA-02
severity: BLOCKER
category: privacy_and_data_safety
last_verified: "2026-12"
---

# Publish an accessible privacy policy

**Policy ID** DATA-02 · **Severity** BLOCKER · **Category** privacy_and_data_safety

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/10144311) · Last verified 2026-12-02

## What to Check

Provide a public, active, non-geofenced privacy policy URL in Console and a policy link or text in the app. Identify the app or developer and address actual collection, sharing, protection, retention, deletion and contact.

## How to Detect

Find the production settings link and listing field. Follow redirects in a logged-out browser, check mobile access, language, policy ownership and any authentication or document download requirement. Absence from a source checkout leaves the Console field unknown.

## Auto-Fix / Resolution

Use the operator's verified policy URL as a release setting. Link it from a reachable settings or help screen. The examples assume privacyUrl has already been verified against the publisher's public policy.

### Kotlin / Android

Before

```kotlin
Text("Privacy policy")
```

After

```kotlin
TextButton(onClick = { uriHandler.openUri(privacyUrl) }) { Text("Privacy policy") }
```

### Dart / Flutter

Before

```dart
const Text('Privacy policy')
```

After

```dart
TextButton(onPressed: () => launchUrl(Uri.parse(privacyUrl)), child: const Text('Privacy policy'))
```

### TypeScript / React Native or Expo

Before

```typescript
<Text>Privacy policy</Text>
```

After

```typescript
<Button title="Privacy policy" onPress={() => Linking.openURL(privacyUrl)} />
```

**Release verification** Open the same URL on a clean device and through the listing. Compare the policy with vendor and backend inventories and retain the check date.

## Example Rejection

Illustrative review or preflight outcome: The policy link points to a private document that reviewers cannot open.
