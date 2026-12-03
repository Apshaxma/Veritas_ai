# Credential remediation

Known Google and Tavily key signatures across every reachable revision at intake.

| Commit | File | Provider |
|---|---|---|
| 09c66f941872ac10cb9a9d220fd0c9ee8eab0264 | main.py | Google, Tavily |
| f9e79bf57c342c37b7d2071bc0ff07da5b2cf38a | main.py | Google, Tavily |
| 769294d603a40215b15e27b8c6377d2528ce2426 | main.py | Google, Tavily |
| c03b49d1818421012ae75b5c52dd0f9930c05e3c | main.py | Google, Tavily |
| a6354ac2104c84ce1db8fe3d4f35de49071984d9 | main.py | Google, Tavily |
| 244471de8f7b72e3f15f495e967bed8ce55d416f | main.py | Google, Tavily |
| fbc6eedb43127b46f648f04878fe9c002d7762ef | main.py | Google, Tavily |
| eb305a633cc79f049482d897aaea80b827750474 | main.py | Google, Tavily |
| a1bc6d4a32ba1db1e45aab737c8aabfb3524d5c3 | main.py | Google, Tavily |

- [x] Revoke both exposed keys in their provider consoles. Review usage, billing and audit logs.
- [x] Replace any reused values in Streamlit secrets, CI and local environments. Restrict replacement keys and test privately.
- [x] Confirm revocation and publication rights before enabling publication. Existing clones and history retain exposure. History cleanup needs separate approval.

The original README linked a Streamlit deployment. No tracked Streamlit secrets file or deployment manifest appeared in the baseline tree. The contents of the remote deployment environment are unknown. Check the Streamlit dashboard and provider usage histories directly. Remove obsolete deployment references or credentials after review.

A stock Gitleaks history scan identified the Google-key addition in a1bc6d4. The supplementary provider-pattern scan also found the Tavily key across the nine revisions above. The historical finding is expected until the owner separately decides on history handling. A clean current-tree scan only addresses the current checkout.

## Independent verification
A second scan of all tracked blobs in the submitted ancestry confirmed both signatures in main.py in exactly the nine recorded revisions. The submitted tree passed Gitleaks. The full-history scanner still reported the historical introduction. No historical values were printed or used. The example file carries empty credential fields and the ignore rules cover .env files, Streamlit secrets, private keys and credential JSON. The provider configuration requires explicit environment values and opt-in for hosted processing.

The repository links the April 2025 assignment and identifies its author, but supplies neither a rights grant for the assignment nor an authoritative license file. The old Streamlit account, provider consoles, organization policies and CI secret stores were unavailable to the auditor. Confirm revocation of both keys, inspect those deployment environments for reuse, confirm redistribution rights in writing and approve the exact candidate SHA before any push.

## Final release preparation

The owner explicitly confirmed publication rights for explanation.pdf and the historical assignment material, including distribution in Git history. This records the owner’s attestation. A software-license grant is a separate decision.

The two published keys still appear in nine earlier revisions. Deletion from the current tree and a clean scanner result cannot establish provider revocation. For this release the owner explicitly confirmed revocation of both keys, usage and billing review for both providers, and a deployment/CI reuse check with any reused values replaced. This is owner-attested remediation. No credentials or private provider records were collected. Never attach key values or unredacted historical diffs to a PR.

Revocation takes priority over history cleanup. After both keys have been revoked, reassess whether removing historical blobs is warranted by organizational policy or residual confidentiality concerns. A coordinated rewrite changes commit IDs and cannot retract forks, old clones or cached diffs. It requires separate owner approval. A PR against main can also display historical deleted lines in its diff. The redacted local diff is the safe review copy.
