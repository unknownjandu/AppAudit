# Health, finance, VPN and government

- [ ] Check the legal entity, account type, organization verification and D-U-N-S status or documented exception. [LIST-05 Verify the publisher account for regulated services](../rules/store_listing/organization-verification.md).
- [ ] Follow sensitive inputs through the app, service providers and retention/deletion flows. [DATA-01 Reconcile SDK traffic with Data safety](../rules/privacy_and_data_safety/sdk-disclosures.md).
- [ ] Check that medical, financial and government claims match the service, authorization and market. [LIST-02 Remove misleading ranking and affiliation claims](../rules/store_listing/ranking-and-identity.md).

| Offering | Evidence to request from the owner |
| --- | --- |
| Finance | Financial features declaration, product type, licensing or registration for each market, lender disclosures if applicable. |
| Health | Health apps declaration, health data types and access purpose, relevant device approvals or disclosures for medical claims. |
| VPN | VpnService use case, declaration, consent before collection and encryption to the tunnel endpoint. |
| Government | Verification of government affiliation or the relevant independent information source and disclaimer, plus applicable declaration. |

Confirm the exact scope in [Play Console Requirements](https://support.google.com/googleplay/android-developer/answer/10788890). A keyword in code is a prompt to investigate.
