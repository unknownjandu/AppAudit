---
name: google-play-preflight-skills
description: Audit Android, Flutter and React Native or Expo release projects before Google Play submission. Use for Play policy review, target SDK and manifest checks, paywall and account deletion audits, closed testing readiness, Data safety declarations and reviewer access drafts.
---

# Google Play preflight

## 1. Scan the shipping app

Identify the application checkout and resolve the folder containing this SKILL.md as the skill root. Run `python3 scripts/scan_project.py .` first when the script and app share a working root. For an installed skill, keep the app as the working directory and run `python3 "/path/to/installed/skill/scripts/scan_project.py" .`. Windows also supports `py -3`. Supply `--form-factor wear|automotive|tv|xr` for non-mobile submissions. For a monorepo, select one shipping app at a time. If an intended declarations file exists, append `--declarations path/to/play-declarations.json`.

Read findings, unresolved values, build evidence, declared permissions, SDK candidates and inspection limitations. The scanner uses the declared form factor unless overridden on the command line. If the package or version differs, identify the shipping variant and its matching declaration draft before drawing conclusions about Console answers. Run a source-only scan while that is unresolved. Ask for markets, target audience, track and account type when they affect findings. Compare the measured release manifest with source defaults. Check the linked policies for changes since the December 2026 baseline.

## 2. Select checklists and rules

Start with [all apps](references/checklists/all_apps.md). Read the linked rule when its evidence or release feature is relevant. Use source routes as well as scanner detections to discover custom integrations.

| Evidence | Additional checklist |
| --- | --- |
| Digital goods, a paywall, Play Billing, Stripe or RevenueCat | [Purchases](references/checklists/subscriptions_iap.md) |
| Account creation, profiles, messaging or public content | [Accounts and social](references/checklists/user_accounts_social.md) |
| Child or mixed audience, child-directed content or ads | [Children and families](references/checklists/kids_families.md) |
| Health, finance, VPN or government offering | [Regulated categories](references/checklists/regulated_categories.md) |
| Personal account created after 2023-11-13, or uncertain production access | [Closed testing](references/checklists/closed_testing_indie.md) |

## 3. Trace the real experience

Start from the launcher, then follow navigation graphs, Flutter routes, Expo Router or React Navigation into actual callbacks, network operations and success/error states. Note the source path and line for each transition. Inspect a fresh install and a returning account if a release build and test device are available.

- Register → Profile/Settings → request deletion → reauthenticate → confirmation → backend cleanup. Check the independent web request route and Console deletion link.
- For each optional paywall, find and tap the visible way to continue for free. Verify which screen opens. Match each displayed offer to the Play purchase sheet for both eligible and returning users. For each non-consumable or subscription, restore an existing owner's access after reinstall and open the paid feature. Check the automatic path and any advertised Restore purchases action.
- Select each core tab or button. Check disabled/empty callbacks, preview fixtures, dead ends, offline retry, Back, keyboard and bottom insets. Trace gated features with review-user entitlements.
- Verify restricted permissions against user-initiated flows, explanations, denial handling and release declarations. Exercise reporting/blocking for UGC. Record exactly which flows were read, run or unavailable.

## 4. Deliver triage and Console copy

Before summarizing, run the applicable [often-missed review scenarios](references/checklists/review_cases.md). For each applicable scenario, record the account state, what the tester did and the observed result. Mark device-only behavior as unverified when only source was available.

Use the following three headings, even if a group is empty. Prefix every finding with exactly one tier.

| Heading | Finding tier | Decision |
| --- | --- | --- |
| BLOCKERS | [BLOCKER] | Verified upload block or near-certain rejection under an applicable rule. Confirm the release variant, policy scope and evidence. |
| WARNINGS | [WARNING] | Credible review delay, declaration mismatch or user-facing risk needing investigation. |
| MAYBES | [MAYBE] | Conditional requirements, inconclusive source patterns or checks requiring external evidence. |

For every finding provide rule ID, precise project-relative `file:line`, observed behavior, applicable condition, impact, a copy-pasteable project-specific repair and a retest. For external facts cite a dated Console field, supplied artifact or tester observation alongside the nearest relevant source citation. When there is no source line (for example a missing Console entry), state that and cite the actual external evidence. Never fabricate a line for an absence. Describe unresolved coverage and any release/device checks still pending.

### Play Console Form Co-Pilot Pack

Use [the declarations example](templates/play-declarations.example.json) for the shape of intended answers. Obtain the developer's actual answers. Do not use example values as facts. Interview the owner only for unresolved fields: where each field goes, recipient role and contracts, encryption on every path, optionality, retention, deletion handling, third-party forwarding and differences across distributed versions/countries. Inspect server-side use and SDK options. Treat a device permission or dependency as a candidate signal.

1. **Data safety.** Draft the top-level collection/sharing answer, encryption in transit and supported account-creation methods and deletion URL. For each exact Console data type return a row with Collected, Shared, processed ephemerally, required/optional, purpose(s), evidence and owner confirmation. Distinguish on-device handling, off-device transmission and documented service-provider or user-initiated sharing exceptions. Include SDK defaults and custom fields. Mark unresolved cells “Needs confirmation” with one targeted question. Produce paste-ready or tick-ready values for confirmed cells only.
2. **App content.** Provide a table of Console question, selection, evidence and unresolved question. Include ads, app access, content rating inputs, target audience, privacy URL, account deletion, financial and health declarations, and applicable sensitive permission/FGS declarations. Include purpose and demonstrable core use. Use the actual Console wording and scope. Have the owner complete the rating questionnaire from verified content.
3. **Reviewer access and testing.** Use [reviewer notes](templates/reviewer-notes-template.md) to draft English entry instructions and expected outcomes for every gate. Identify private credential fields without copying secrets into reports. For eligible personal-account submissions, draft the separate production-access responses from actual tester feedback and Console evidence.
4. Present remaining owner questions, then offer to apply scoped code fixes. After an accepted fix, rerun the same scanner and affected tests or release flows. Submission and external form edits require an explicit request.
