---
policy_id: DATA-03
severity: BLOCKER
category: privacy_and_data_safety
last_verified: "2026-12"
---

# Provide in-app and web account deletion

**Policy ID** DATA-03 · **Severity** BLOCKER · **Category** privacy_and_data_safety

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/13327111) · [Official guidance 2](https://support.google.com/googleplay/android-developer/answer/10144311) · Last verified 2026-12-02

## What to Check

If users can create accounts in the app, including flows it directs them to off-app, provide a discoverable in-app way to request deletion and an accessible web resource for the same purpose. Deactivation and sign-out do not delete associated data.

## How to Detect

Trace registration, Settings/Profile, the deletion confirmation, backend job and external web request. Test the website without reinstalling the app. Check identity verification, retained records and disclosure of legitimate retention reasons.

## Auto-Fix / Resolution

Expose a clearly labelled request flow, reauthenticate if needed, explain retention, submit to the server, and show acknowledgment or a retry path. The snippets navigate to the implemented confirmation route. Publish the functional web page separately and enter it in Console.

### Kotlin / Android

Before

```kotlin
TextButton(onClick = signOut) { Text("Remove account") }
```

After

```kotlin
TextButton(onClick = { nav.navigate("delete-confirmation") }) { Text("Delete account") }
```

### Dart / Flutter

Before

```dart
ListTile(title: const Text('Remove account'), onTap: signOut)
```

After

```dart
ListTile(title: const Text('Delete account'), onTap: () => context.push('/account/delete'))
```

### TypeScript / React Native or Expo

Before

```typescript
<Button title="Remove account" onPress={signOut} />
```

After

```typescript
<Button title="Delete account" onPress={() => navigation.navigate('ConfirmDeletion')} />
```

**Release verification** Use a disposable new account to run both entry points. Verify deletion of associated records and downstream processing, including the disclosed retention exceptions.

## Example Rejection

Illustrative review or preflight outcome: The user can register on a phone, but the only account control signs them out.
