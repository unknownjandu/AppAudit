---
policy_id: LIST-04
severity: MAYBE
category: store_listing
last_verified: "2026-12"
---

# Match the declared audience to the shipped experience

**Policy ID** LIST-04 · **Severity** MAYBE · **Category** store_listing

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9893335) · [Official guidance 2](https://support.google.com/googleplay/android-developer/answer/9859455) · Last verified 2026-12-02

## What to Check

Children in the intended audience can trigger Families requirements on data, ads, content and SDKs. Cartoons, a bright palette or a scanner match alone cannot decide target age.

## How to Detect

Compare declared age groups with marketing, reading level, avatars, onboarding and store imagery. Inventory ad SDK versions and check Families Self-Certified Ads SDK status where required. For mixed audiences inspect any neutral age screen.

## Auto-Fix / Resolution

Choose and document the genuine audience. For an app serving children, remove ineligible ad paths or use an eligible configured integration. These examples choose an ad-free child/unknown-age experience in a mixed-audience app and gate the entire initialization path.

### Kotlin / Android

Before

```kotlin
initializeAds()
```

After

```kotlin
if (audience == Audience.ADULT && consentAllowsAds) initializeAds()
```

### Dart / Flutter

Before

```dart
await initializeAds();
```

After

```dart
if (audience == Audience.adult && consentAllowsAds) await initializeAds();
```

### TypeScript / React Native or Expo

Before

```typescript
await initializeAds();
```

After

```typescript
if (audience === 'adult' && consentAllowsAds) await initializeAds();
```

**Release verification** Try child, unknown and adult paths on first start. Check ad SDK initialization and traffic, content suitability and the Console answers for each.

## Example Rejection

Illustrative review or preflight outcome: The listing targets children while the child experience initializes a disallowed advertising integration.
