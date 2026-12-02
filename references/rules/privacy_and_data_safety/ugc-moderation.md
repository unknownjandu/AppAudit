---
policy_id: DATA-05
severity: BLOCKER
category: privacy_and_data_safety
last_verified: "2026-12"
---

# Make reporting, blocking and moderation effective

**Policy ID** DATA-05 · **Severity** BLOCKER · **Category** privacy_and_data_safety

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9876937) · Last verified 2026-12-02

## What to Check

For UGC, match safeguards to visibility and interaction. Public social content needs in-app reporting and blocking. Direct interactions need user blocking. Apply ongoing moderation and terms governing prohibited material.

## How to Detect

Follow the content creation flow, acceptance of terms, overflow menus on posts and profiles, and message delivery after a block. Check that reports reach a staffed moderation queue.

## Auto-Fix / Resolution

Add actionable controls to the content and user surfaces. Send reports with content IDs and a reason, confirm submission and handle retries. Enforce blocks server-side. The examples open an implemented reporting flow with the selected post ID.

### Kotlin / Android

Before

```kotlin
DropdownMenuItem(text = { Text("Hide") }, onClick = hide)
```

After

```kotlin
DropdownMenuItem(text = { Text("Report post") }, onClick = { openReport(post.id) })
```

### Dart / Flutter

Before

```dart
ListTile(title: const Text('Hide'), onTap: hide)
```

After

```dart
ListTile(title: const Text('Report post'), onTap: () => openReport(post.id))
```

### TypeScript / React Native or Expo

Before

```typescript
<Button title="Hide" onPress={hide} />
```

After

```typescript
<Button title="Report post" onPress={() => openReport(post.id)} />
```

**Release verification** Report a test post, verify it appears in the moderator queue, block the author and test contact attempts from a second account.

## Example Rejection

Illustrative review or preflight outcome: Public posts include abusive content, and the only available action is to hide the feed locally.
