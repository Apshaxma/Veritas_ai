# Release recommendation
**Approve private local demonstration and code review. Hold remote publication.**

| Check | Observed status |
|---|---|
| Repository integrity | Local upgrade/v2 descends from 09c66f9. Original branches and commits preserved. |
| Secrets and rights | Active sources cleaned. Both historical provider keys require owner-confirmed revocation. Streamlit and CI secret reuse unknown. Assignment PDF and licensing authority unresolved. Push URL disabled and local pre-push hook installed. |
| Fresh environment | Locked sync to a separate empty environment succeeded. 28 tests passed and line coverage was 94% across app.py and veritas. |
| Quality checks | Ruff and Mypy passed locally. Bandit reported no findings. pip-audit reported no known advisories in 91 installed distributions. |
| Offline research | 54 cases evaluated across three configurations. Gold support, abstentions and unresolved errors are documented in EVALUATION_REPORT.md. |
| UI and Docker | Built the image, started it on loopback, verified UID 10001, exercised approval through report generation in Chromium and checked a 390-pixel viewport. Screenshots are checked in. |
| Live infrastructure | Hosted Tavily/Gemini, actual Ollama generation, hosted Actions and production deployment remain unverified. |

Owner release gates are provider remediation confirmation and publication rights confirmation. Review security and evaluation limitations before any decision to change the local push block. History cleanup or force-push requires separate approval.
