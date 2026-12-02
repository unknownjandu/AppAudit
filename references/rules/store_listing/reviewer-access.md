---
policy_id: LIST-03
severity: WARNING
category: store_listing
last_verified: "2026-12"
---

# Give reviewers access to every restricted feature

**Policy ID** LIST-03 · **Severity** WARNING · **Category** store_listing

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9859455) · [Official guidance 2](https://support.google.com/googleplay/android-developer/answer/15748846) · Last verified 2026-12-02

## What to Check

For login, membership, hardware, geofences, QR codes and paid roles, provide working English access instructions, reusable credentials and a route through each restriction. Protect credentials in the Console App access field.

## How to Detect

Start from a clean installation and follow only the supplied instructions. Test from another location and outside office hours. Check MFA, expiring invitations, paid access and third-party identity flows.

## Auto-Fix / Resolution

Provision a dedicated least-privilege review account with realistic synthetic records and preassigned entitlements. Provide an approved repeatable sign-in route. Use the reviewer-notes template. Never hardcode a master password or special client bypass. Examples check seeded access in an integration test.

### Kotlin / Android

Before

```kotlin
check(reviewSession.isAuthenticated)
```

After

```kotlin
check(reviewSession.isAuthenticated && reviewSession.canOpenPaidCatalog)
```

### Dart / Flutter

Before

```dart
expect(reviewSession.signedIn, isTrue);
```

After

```dart
expect(reviewSession.signedIn, isTrue);
expect(await reviewSession.openPaidCatalog(), isNotEmpty);
```

### TypeScript / React Native or Expo

Before

```typescript
expect(await screen.isSignedIn()).toBe(true);
```

After

```typescript
await reviewAccount.signIn();
await expect(reviewPage.getByText('Premium catalog')).toBeVisible();
```

**Release verification** Have a second tester complete the instructions twice with a fresh install, then check every gated role. Exclude credentials from audit logs and source control.

## Example Rejection

Illustrative review or preflight outcome: Review cannot progress because the provided login requires a one-time code sent to the developer's phone.
