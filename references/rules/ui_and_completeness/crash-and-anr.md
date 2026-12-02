---
policy_id: UI-02
severity: BLOCKER
category: ui_and_completeness
last_verified: "2026-12"
---

# Exercise core flows against production configuration

**Policy ID** UI-02 · **Severity** BLOCKER · **Category** ui_and_completeness

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9898783) · Last verified 2026-12-02

## What to Check

Confirm that startup, login, checkout and the primary action finish or present a recoverable state. A repeatable crash or indefinite freeze in the release build is a blocker.

## How to Detect

Check loopback base URLs, synchronous I/O on the UI thread, null assertions, loading states and crash traces. Reproduce using a release-like build on a physical phone, including offline and expired-session conditions.

## Auto-Fix / Resolution

Supply a validated HTTPS production endpoint at build time. Reject missing release configuration during CI and keep local endpoints scoped to development. Examples consume an injected release URL. Expo public variables are suitable for public endpoints.

### Kotlin / Android

Before

```kotlin
val base = "http://10.0.2.2:8080"
```

After

```kotlin
val base = BuildConfig.API_BASE_URL.also { require(it.startsWith("https://")) }
```

### Dart / Flutter

Before

```dart
final api = Uri.parse('http://localhost:8080');
```

After

```dart
final api = Uri.parse(const String.fromEnvironment('API_BASE_URL'));
if (api.scheme != 'https') throw StateError('Invalid release endpoint');
```

### TypeScript / React Native or Expo

Before

```typescript
const api = 'http://localhost:8080';
```

After

```typescript
const api = new URL(process.env.EXPO_PUBLIC_API_BASE_URL!);
if (api.protocol !== 'https:') throw new Error('Invalid release endpoint');
```

**Release verification** Test a cold start, offline failure, retry and backend outage. Capture a redacted stack trace or ANR trace for the exact version code.

## Example Rejection

Illustrative review or preflight outcome: The login spinner never finishes because the public build tries to reach an emulator-only server.
