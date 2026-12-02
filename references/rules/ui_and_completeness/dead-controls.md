---
policy_id: UI-01
severity: BLOCKER
category: ui_and_completeness
last_verified: "2026-12"
---

# Trace visible actions to working screens

**Policy ID** UI-01 · **Severity** BLOCKER · **Category** ui_and_completeness

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9898783) · Last verified 2026-12-02

## What to Check

A broken core action, dead tab or placeholder-only experience can fail review. Source work markers and test strings are leads until reproduced in the release flow.

## How to Detect

Open every top-level destination on a fresh install. Trace empty onClick/onPressed/onPress lambdas, sample lists, hard-coded test accounts and unfinished tabs. Distinguish previews and test fixtures from real screens.

## Auto-Fix / Resolution

Connect the action to an implemented route with working data and error handling, or remove an unfinished secondary feature and its listing claims. These examples wire an existing orders route.

### Kotlin / Android

Before

```kotlin
Button(onClick = {}) { Text("Orders") }
```

After

```kotlin
Button(onClick = { nav.navigate("orders") }) { Text("Orders") }
```

### Dart / Flutter

Before

```dart
TextButton(onPressed: () {}, child: const Text('Orders'))
```

After

```dart
TextButton(onPressed: () => context.push('/orders'), child: const Text('Orders'))
```

### TypeScript / React Native or Expo

Before

```typescript
<Button title="Orders" onPress={() => {}} />
```

After

```typescript
<Button title="Orders" onPress={() => navigation.navigate('Orders')} />
```

**Release verification** Tap with touch and accessibility actions. Reach the destination, complete one task and return to the previous screen.

## Example Rejection

Illustrative review or preflight outcome: The store listing promises order tracking, yet the Orders tab opens an empty placeholder.
