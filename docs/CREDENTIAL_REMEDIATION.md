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

- [ ] Revoke both exposed keys in their provider consoles. Review usage, billing and audit logs.
- [ ] Replace any reused values in Streamlit secrets, CI and local environments. Restrict replacement keys and test privately.
- [ ] Confirm revocation and publication rights before enabling publication. Existing clones and history retain exposure. History cleanup needs separate approval.

The original README linked a Streamlit deployment. No tracked Streamlit secrets file or deployment manifest appeared in the baseline tree. The contents of the remote deployment environment are unknown. Check the Streamlit dashboard and provider usage histories directly. Remove obsolete deployment references or credentials after review.

A stock Gitleaks history scan identified the Google-key addition in a1bc6d4. The supplementary provider-pattern scan also found the Tavily key across the nine revisions above. The historical finding is expected until the owner separately decides on history handling. A clean current-tree scan only addresses the current checkout.
