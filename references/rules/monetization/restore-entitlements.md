---
policy_id: PAY-03
severity: WARNING
category: monetization
last_verified: "2026-12"
---

# Restore paid access on reinstall

**Policy ID** PAY-03 · **Severity** WARNING · **Category** monetization

**Policy reference** [Official guidance 1](https://developer.android.com/google/play/billing/integrate) · [Official guidance 2](https://developer.android.com/google/play/billing/lifecycle/subscriptions) · Last verified 2026-12-02

## What to Check

Existing subscribers and owners of non-consumables should regain valid access. A dedicated restore button is one approach. Consumables require a separate fulfillment ledger.

## How to Detect

Clear app data, change app accounts, reconnect after network failure and inspect how active purchases reconcile with backend entitlement state. Check handling for expired, canceled-but-still-paid, and pending purchases.

## Auto-Fix / Resolution

| Purchase being tested | Expected result on a clean install |
| --- | --- |
| Lifetime unlock or ad removal | With the original Play account and the correct app identity, open the paid feature or verify ads are gone. An “already owned” response followed by another purchase prompt indicates failed reconciliation. |
| Active subscription, including canceled but still paid through the current term | The feature opens through the verified entitlement. Check an expired or revoked account separately. |
| Coins, credits or another consumable | A previously fulfilled purchase cannot credit the balance a second time. For a server-backed wallet, verify the existing balance after sign-in. |

Record whether ownership is recovered automatically, through a visible Restore purchases action, or through neither path. Automatic recovery that passes the reinstall test satisfies this check. If the UI offers Restore, test success, no purchases, and offline failure followed by retry. A success toast alone does not establish that the feature unlocked.

Query existing purchases on reconnect and resume. Reconcile verified ownership idempotently and bind it to the correct user. Examples replace local premium flags with a refresh initiated by a restore action; handle errors in the UI.

### Kotlin / Android

Before

```kotlin
premium = prefs.getBoolean("premium", false)
```

After

```kotlin
// Use the product types sold by this app. A mixed catalog needs both queries.
for (type in listOf(BillingClient.ProductType.INAPP, BillingClient.ProductType.SUBS)) {
    val params = QueryPurchasesParams.newBuilder().setProductType(type).build()
    billingClient.queryPurchasesAsync(params) { result, purchases ->
        if (result.responseCode == BillingClient.BillingResponseCode.OK) {
            // Verify and merge this type only; deduplicate by purchase token.
            reconcileOnServer(type, purchases)
        } else {
            showRestoreRetry(type)
        }
    }
}
```

### Dart / Flutter

Before

```dart
premium = prefs.getBool('premium') ?? false;
```

After

```dart
await InAppPurchase.instance.restorePurchases(); // validate restored events on purchaseStream
```

### TypeScript / React Native or Expo

Before

```typescript
setPremium(await storage.getItem('premium') === 'yes');
```

After

```typescript
const info = await Purchases.restorePurchases();
setPremium(Boolean(info.entitlements.active.pro));
```

**Release verification** Buy on device A, reinstall on device B with the same store account, then switch app accounts. Verify the correct user gets exactly one entitlement.

## Example Rejection

Illustrative review or preflight outcome: A paying user is asked to buy the same non-consumable again after reinstalling.
