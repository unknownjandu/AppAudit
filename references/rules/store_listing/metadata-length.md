---
policy_id: LIST-01
severity: BLOCKER
category: store_listing
last_verified: "2026-12"
---

# Validate every localized listing field

**Policy ID** LIST-01 · **Severity** BLOCKER · **Category** store_listing

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9859152) · Last verified 2026-12-02

## What to Check

The app name, short description and full description limits are 30, 80 and 4,000 characters. Check default and custom store listings and all translations.

## How to Detect

Locate Fastlane metadata/android language files or exported Console drafts. Trim transport newlines only. Preserve deliberate text and verify near-limit non-ASCII strings in Console, which is authoritative for field acceptance.

## Auto-Fix / Resolution

Rewrite overlong text in the affected language and validate all three fields before uploading. These example guards assume ASCII fixture strings; calibrate counts against Console for emoji and combined characters.

### Kotlin / Android

Before

```kotlin
require(title.isNotBlank())
```

After

```kotlin
require(title.length in 1..30 && shortText.length in 1..80 && fullText.length in 1..4000)
```

### Dart / Flutter

Before

```dart
expect(title, isNotEmpty);
```

After

```dart
expect(title.length, inInclusiveRange(1, 30));
expect(shortText.length, inInclusiveRange(1, 80));
expect(fullText.length, inInclusiveRange(1, 4000));
```

### TypeScript / React Native or Expo

Before

```typescript
expect(title).toBeTruthy();
```

After

```typescript
for (const [value, max] of [[title, 30], [shortText, 80], [fullText, 4000]] as const) {
  expect(value.length).toBeGreaterThan(0);
  expect(value.length).toBeLessThanOrEqual(max);
}
```

**Release verification** Paste each final field into its matching Console locale. Confirm it saves without truncation and still describes the release.

## Example Rejection

Illustrative review or preflight outcome: A localized short description exceeds the allowed length and Console refuses the listing update.
