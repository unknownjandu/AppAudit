---
policy_id: LIST-05
severity: MAYBE
category: store_listing
last_verified: "2026-12"
---

# Verify the publisher account for regulated services

**Policy ID** LIST-05 · **Severity** MAYBE · **Category** store_listing

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/13634885) · [Official guidance 2](https://support.google.com/googleplay/android-developer/answer/13628312) · [Official guidance 3](https://support.google.com/googleplay/android-developer/answer/10788890) · Last verified 2026-12-02

## What to Check

For covered financial services, health apps, approved VpnService apps and government apps, check organization-account requirements. Government verification assistance and other documented exceptions require Console evidence.

## How to Detect

Identify the actual offering: a banking app differs from an arithmetic calculator. Inspect Health Connect scopes, loan/trading flows, a VpnService declaration and any government identity claims. Compare the listing publisher and legal identity.

## Auto-Fix / Resolution

Have the account owner verify the organization and D-U-N-S details, or document the applicable support route. Complete category-specific declarations. Code cannot verify Console identity; these release checks consume the owner's recorded confirmation.

### Kotlin / Android

Before

```kotlin
check(release.accountCreated)
```

After

```kotlin
if (release.requiresOrganization) check(release.organizationVerified)
```

### Dart / Flutter

Before

```dart
expect(release.accountCreated, isTrue);
```

After

```dart
if (release.requiresOrganization) expect(release.organizationVerified, isTrue);
```

### TypeScript / React Native or Expo

Before

```typescript
expect(release.accountCreated).toBe(true);
```

After

```typescript
if (release.requiresOrganization) expect(release.organizationVerified).toBe(true);
```

**Release verification** Compare the Console verification status and organization name with the release record. Retain a verification reference without storing personal IDs in the repo.

## Example Rejection

Illustrative review or preflight outcome: The publisher attempts to submit a covered financial service from an ineligible personal account.
