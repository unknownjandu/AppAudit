# Every public Play submission

Identify the package, version code, release track, countries, form factor and exact release artifact. Record which evidence is from source, the artifact, a device or the Console.

- [ ] Check the target floor against the selected shipping variant. [BUILD-01 Target the correct submission API](../rules/build_and_api/target-api.md).
- [ ] Verify release signing, debug status, package identity and version code increment. [BUILD-03 Sign and inspect the release artifact](../rules/build_and_api/release-signing.md).
- [ ] Inspect bundled native libraries, including engine and plugin binaries, when present. [BUILD-02 Check native libraries on 16 KB devices](../rules/build_and_api/native-page-size.md).
- [ ] When R8 is enabled, locate the matching mapping and exercise retracing. [BUILD-04 Match obfuscated crashes to their release mapping](../rules/build_and_api/r8-mapping.md).
- [ ] Compare off-device flows and SDKs to the intended answers for all distributed versions. [DATA-01 Reconcile SDK traffic with Data safety](../rules/privacy_and_data_safety/sdk-disclosures.md).
- [ ] Open the privacy policy from both the app and the listing. [DATA-02 Publish an accessible privacy policy](../rules/privacy_and_data_safety/privacy-policy.md).
- [ ] Traverse launch, first-run, primary action, empty and error states. Remove reachable sample content. [UI-01 Trace visible actions to working screens](../rules/ui_and_completeness/dead-controls.md).
- [ ] Retry the core workflow offline and after session expiry on a release build. [UI-02 Exercise core flows against production configuration](../rules/ui_and_completeness/crash-and-anr.md).
- [ ] Test the smallest supported display, large fonts, keyboard and both navigation modes. [UI-03 Keep primary actions clear of system insets](../rules/ui_and_completeness/edge-to-edge.md).
- [ ] Leave each dialog or paywall with Back and visible controls. [UI-04 Let Android back leave dismissible surfaces](../rules/ui_and_completeness/back-navigation.md).
- [ ] Validate the name and descriptions for each locale. [LIST-01 Validate every localized listing field](../rules/store_listing/metadata-length.md).
- [ ] Verify screenshot text, branding and listing claims. [LIST-02 Remove misleading ranking and affiliation claims](../rules/store_listing/ranking-and-identity.md).
- [ ] Check reviewer access when any route is gated. [LIST-03 Give reviewers access to every restricted feature](../rules/store_listing/reviewer-access.md).

## Load only when the signal is present

- [ ] Media reads or upload/gallery UI. [PERM-01 Use a picker for occasional photo access](../rules/permissions/media-picker.md).
- [ ] Tracking while backgrounded. [PERM-02 Justify location access while the app is closed](../rules/permissions/background-location.md).
- [ ] Installed application queries. [PERM-03 Scope visibility of other installed apps](../rules/permissions/package-visibility.md).
- [ ] Foreground service starts, service plugins or matching permissions. [PERM-04 Match each foreground service to its actual work](../rules/permissions/foreground-service.md).
- [ ] Ad requests or a mediation SDK. [DATA-04 Gate ad requests on the applicable consent state](../rules/privacy_and_data_safety/ad-consent.md).
- [ ] Full-screen ads or interstitials. Exercise slow ad loads, navigation and the close control with test ads. [UI-05 Unexpected full-screen ads and false close controls](../rules/ui_and_completeness/disruptive-ads.md).

For other sensitive permissions, check the actual permission's protection level and applicable Play restrictions. INTERNET has no runtime prompt. For CAMERA or other runtime grants, exercise request, denial and rationale where appropriate. Record optional behavior and whether captured data ever leaves the device.
