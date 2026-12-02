---
policy_id: LIST-06
severity: BLOCKER
category: store_listing
last_verified: "2026-12"
---

# Prove eligibility to apply for production access

**Policy ID** LIST-06 · **Severity** BLOCKER · **Category** store_listing

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/14151465) · Last verified 2026-12-02

## What to Check

For a personal account created after 2023-11-13, verify at least 12 testers currently opted in continuously for at least 14 days in the closed test when applying. Completing the period enables an application for production access.

## How to Detect

Use Console's track dashboard, opt-in continuity and eligibility indicator. Invites sent, download counts, elapsed time since the build and internal-track activity do not establish eligibility.

## Auto-Fix / Resolution

Continue the closed test until enough testers qualify. Record real tasks, feedback, changes and retest outcomes before requesting production access. These test examples consume verified closed-track records from an authorized release evidence export.

### Kotlin / Android

Before

```kotlin
check(invitesSent >= 12)
```

After

```kotlin
check(testers.count { it.optedIn && it.continuousDays >= 14 } >= 12)
```

### Dart / Flutter

Before

```dart
expect(invitesSent, greaterThanOrEqualTo(12));
```

After

```dart
expect(testers.where((t) => t.optedIn && t.continuousDays >= 14).length, greaterThanOrEqualTo(12));
```

### TypeScript / React Native or Expo

Before

```typescript
expect(invitesSent).toBeGreaterThanOrEqual(12);
```

After

```typescript
expect(testers.filter(t => t.optedIn && t.continuousDays >= 14).length).toBeGreaterThanOrEqual(12);
```

**Release verification** Recheck eligibility on the application date. Keep a dated record of the tester cohort and authentic feedback, without embedding tester emails in the report.

## Example Rejection

Illustrative review or preflight outcome: Production access cannot be requested yet because only eleven currently opted-in testers meet the continuous duration.
