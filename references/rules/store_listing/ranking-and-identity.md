---
policy_id: LIST-02
severity: WARNING
category: store_listing
last_verified: "2026-12"
---

# Remove misleading ranking and affiliation claims

**Policy ID** LIST-02 · **Severity** WARNING · **Category** store_listing

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9898842) · Last verified 2026-12-02

## What to Check

Review title, icon, developer name, screenshots and descriptions for ranking, promotional claims and false affiliation. Use of another brand requires context; blanket keyword bans misclassify legitimate compatibility statements.

## How to Detect

Search each locale for #1, best, official, free for a limited time, competitor names and award ribbons. Inspect rendered icon artwork and screenshots as well. Verify use rights and that each claimed feature exists.

## Auto-Fix / Resolution

Describe the product's concrete function and remove implied endorsements. Update the Play listing itself; changing the launcher label alone cannot update metadata. Examples show release metadata inputs consumed by a publishing pipeline.

### Kotlin / Android

Before

```kotlin
val title = "#1 Official Budget Tracker"
```

After

```kotlin
val title = "Household Budget Tracker"
```

### Dart / Flutter

Before

```dart
const title = 'Best Budget App';
```

After

```dart
const title = 'Household Budget Tracker';
```

### TypeScript / React Native or Expo

Before

```typescript
const title = 'No. 1 Budget App';
```

After

```typescript
const title = 'Household Budget Tracker';
```

**Release verification** Inspect the localized listing preview beside the live app. Confirm factual compatibility language cannot imply the other company publishes this app.

## Example Rejection

Illustrative review or preflight outcome: The app name claims a top ranking and the icon implies endorsement by another publisher.
