---
policy_id: PAY-01
severity: BLOCKER
category: monetization
last_verified: "2026-12"
---

# Classify the goods before selecting checkout

**Policy ID** PAY-01 · **Severity** BLOCKER · **Category** monetization

**Policy reference** [Official guidance 1](https://support.google.com/googleplay/android-developer/answer/9858738) · [Official guidance 2](https://support.google.com/googleplay/android-developer/answer/10281818) · [Official guidance 3](https://developer.android.com/google/play/billing/integrate) · Last verified 2026-12-02

## What to Check

Check digital goods, features and subscriptions offered in the Play build. Determine country, product, applicable policy exceptions and enrolled billing programs. A payment SDK also used for physical goods is insufficient evidence of a breach.

## How to Detect

Follow each offer from the Android paywall through webviews, links, payment processor and entitlement grant. Cross-check the merchant's enrollment evidence for the relevant markets.

## Auto-Fix / Resolution

Route covered digital goods through an eligible billing flow. Use product details and offer tokens from Play, handle pending and canceled purchases, verify on the backend, and acknowledge successful purchases. Examples start a digital checkout using previously queried eligible products.

### Kotlin / Android

Before

```kotlin
openExternalCheckout(course)
```

After

```kotlin
billingClient.launchBillingFlow(activity, billingFlowParams)
```

### Dart / Flutter

Before

```dart
await launchUrl(courseCheckout);
```

After

```dart
await InAppPurchase.instance.buyNonConsumable(purchaseParam: PurchaseParam(productDetails: courseProduct));
```

### TypeScript / React Native or Expo

Before

```typescript
await Linking.openURL(courseCheckout);
```

After

```typescript
await Purchases.purchasePackage(coursePackage); // configured Play offering
```

**Release verification** Buy with a license tester, cancel, test a pending payment and verify only completed purchases grant access. Test physical purchases separately.

## Example Rejection

Illustrative review or preflight outcome: A user unlocks digital lessons through an external checkout in a market where the app has no applicable exception.
