# Google Play preflight skills

![License MIT](https://img.shields.io/badge/license-MIT-blue) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)

Audit a native Android, Flutter, React Native or Expo app before a Google Play submission. A local Python scanner collects facts with source locations. The coding agent follows the relevant rules, traces real screens, and drafts Data safety, App content and reviewer access answers. No Play Console account, service key or network connection is needed to run the scanner.

## Install

From the **application you want to audit**, run the following with a sibling checkout of this repository. The skills CLI lets you choose your agent. Add `-a claude-code`, `-a codex`, `-a cursor` or `-a gemini-cli` to select it. The CLI also accepts the Git URL of a hosted copy in place of the local path. [Skills CLI documentation](https://github.com/vercel-labs/skills)

```sh
npx skills add ../google-play-preflight-skills --skill google-play-preflight-skills
```

For a manual, offline install, clone the repository directly into the appropriate directory. Run **one** of the following commands from your app root, using the location of your checkout in place of the sibling path if needed.

| Agent | Project install command |
| --- | --- |
| Claude Code | `git clone ../google-play-preflight-skills .claude/skills/google-play-preflight-skills` |
| Codex, Gemini CLI or Cursor | `git clone ../google-play-preflight-skills .agents/skills/google-play-preflight-skills` |
| Cursor project rule | `git clone ../google-play-preflight-skills .cursor/rules/google-play-preflight-skills` |

For the Cursor **project rule** installation, copy the included [play-preflight.mdc](play-preflight.mdc) to `.cursor/rules/play-preflight.mdc` and reference that rule in chat. The adapter resolves the repository installed under `.cursor/rules/`. For the skills-based installs, start a session in the app and ask:

> Audit this Android release for Google Play. Trace signup and deletion, check every purchase screen, compare the SDKs with our intended disclosures, and draft the reviewer instructions. Show the file and line for each finding.

## Run the scanner alone

Use Python 3.9 or newer. These examples assume the skill and app are siblings and the terminal is in the app root. On Windows use `python` or `py -3` if `python3` is unavailable.

```sh
python3 ../google-play-preflight-skills/scripts/scan_project.py .
python3 ../google-play-preflight-skills/scripts/scan_project.py . --form-factor tv
python3 ../google-play-preflight-skills/scripts/scan_project.py . --declarations play-declarations.json > preflight.json
```

The declarations file is optional. Copy [the example](templates/play-declarations.example.json), remove `exampleOnly`, and replace sample values with the publisher's intended answers. Use `scope.formFactor` to select the target API floor. An explicit `--form-factor` takes precedence. The scanner checks supplied package and version values against the detected build so a draft for one app cannot be applied silently to another.

The comparison flags a blank privacy URL, a blank deletion URL for declared in-app account creation, contradictions between the overall disclosure and its data rows, and SDK data types that need confirmation. Use `null` for an unresolved answer and an empty string for a URL the publisher intends to leave blank. The agent reconciles the draft with the actual release and backend evidence. Keep reviewer passwords in the Console's private fields.

The JSON includes build values and their evidence, permission declarations and removal markers, services, native-library paths, SDKs with candidate data types, findings and limitations. A `null` build value needs release verification. Exit code 0 means a recognized project was scanned, including when it has blockers. Exit code 2 means unsupported input or invalid arguments. For CI, inspect `findings[].severity` and `limitations` explicitly.

**Try it without an app.** From this repository run `python3 scripts/scan_project.py tests/fixtures/native`. The mobile fixture reports `[BLOCKER] BUILD-01` at `app/build.gradle.kts:8` because it declares target 35. Switch to `--form-factor wear` and that finding disappears. The fixture contains an intentionally reachable-looking emulator URL to exercise a separate source check.

## How to interpret the audit

| Tier | When to use it |
| --- | --- |
| `[BLOCKER]` | An applicable release requirement is demonstrably unmet, or a core flow is confirmed broken. |
| `[WARNING]` | Evidence suggests a disclosure mismatch, review delay or material user-facing risk. |
| `[MAYBE]` | Eligibility, a release setting or an external declaration still needs confirmation. |

The default scope is a **new public mobile submission or update**. The 2026 submission floors are 36 for mobile, 35 for Wear OS and Automotive, and 34 for TV and XR. Existing-listing discoverability and permanently private enterprise apps have different criteria. [Google Play target API requirements](https://support.google.com/googleplay/android-developer/answer/11926878)

A dependency identifies questions for the form. For example, Crashlytics prompts a review of crash logs, diagnostics and device identifiers. Whether to select **Collected** or **Shared** depends on release configuration, actual transfers, recipient roles and the applicable exceptions. The agent asks for the missing facts and marks unresolved cells before handing over the draft. [Google Play Data safety definitions](https://support.google.com/googleplay/android-developer/answer/10787469) · [Firebase disclosure guide](https://firebase.google.com/docs/android/play-data-disclosure)

**Coverage.** Scan one shipping app at a time. The scanner reads source manifests, Groovy/Kotlin Gradle declarations, Flutter pubspec files, npm runtime dependencies and Expo config. It recognizes literal Expo JS/TS objects without executing app code. Computed config, inherited build logic, transitive libraries, flavors, merged manifests, server traffic and the signed bundle can change the result. Inspect the resolved release artifact, public URLs and Console records when a rule depends on them. Device tests establish whether UI and payment flows work.

## Repository guide

| Resource | Use |
| --- | --- |
| [SKILL.md](SKILL.md) | Four-step agent workflow and Play Console form pack |
| [Universal checklist](references/checklists/all_apps.md) | Entry point for the submission review |
| [Often-missed review scenarios](references/checklists/review_cases.md) | Device walkthroughs for hidden dismiss controls, purchase recovery, live trials, reviewer sign-in, late ads and deletion links, with developer reports and official sources |
| [Purchases](references/checklists/subscriptions_iap.md) · [Accounts and UGC](references/checklists/user_accounts_social.md) · [Families](references/checklists/kids_families.md) | Feature-specific UI and declaration checks |
| [Regulated categories](references/checklists/regulated_categories.md) · [Closed testing](references/checklists/closed_testing_indie.md) | Account eligibility, verification and production access |
| [Rule library](references/rules) · [SDK fingerprints](references/sdk-fingerprints.json) | Source-linked policy checks, example fixes and collection candidates |
| [Reviewer notes](templates/reviewer-notes-template.md) | Private app-access and closed-test application drafts |

## Design references

The entry point, checklists and individual rules follow the progressive-loading design in [app-store-preflight-skills](https://github.com/truongduy2611/app-store-preflight-skills). The Android evidence workflow draws on [Google's play-policy-insights](https://github.com/android/skills/tree/main/play/play-policy-insights), [claude-android-audit-skill](https://github.com/FelixGraeber/claude-android-audit-skill) and [android-review](https://github.com/liuyi0808/android-review). Release artifact and Console workflows in [gpc](https://github.com/yasserstudio/gpc) and [mobile-app-skills](https://github.com/saizul/mobile-app-skills) are complementary to this source and UI review.

## Contributing

1. Recheck the relevant official policy for its submission date, form factors and exceptions. Update the rule's verification month and day when reviewing the source.
2. Use a unique project policy ID and one of the three severities. Include detection evidence, an applicable fix, native/Flutter/React Native examples and a release retest. Mark illustrative rejections as examples.
3. Link the rule from the triggering checklist. For SDK changes, include exact package identities, current Console data-type names and a configuration question in the fingerprint catalog.
4. Add a small fixture for parser changes. From the repository root run `python3 -m unittest discover -s tests -v`, or `python3 -m pytest tests/test_scan_project.py` when pytest is installed. Describe the affected stack and evidence in the pull request.

The [verification workflow](.github/workflows/verify.yml) runs unittest and pytest and exercises a project-local Codex installation through the skills CLI on GitHub Actions.

Released under the [MIT License](LICENSE).
