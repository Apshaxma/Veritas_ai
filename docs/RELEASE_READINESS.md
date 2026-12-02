# Release recommendation
**Approve private local demonstration and code review. Hold remote publication.**

| Check | Observed status |
|---|---|
| Repository integrity | Local codex/independent-audit descends from upgrade/v2 at 7b8270d. Original branches and commits preserved. |
| Secrets and rights | Active sources cleaned. Both historical provider keys require owner-confirmed revocation. Streamlit and CI secret reuse unknown. Assignment publication rights confirmed by owner. Software licensing remains unresolved. Push URL disabled and local pre-push hook installed. |
| Fresh environment | Locked sync to a separate empty environment succeeded. Submitted 28 tests passed at 94%. Repaired 32 tests passed and line coverage was 93% across app.py and veritas. |
| Quality checks | Ruff and Mypy passed locally. Bandit reported no findings. pip-audit reported no known advisories in 91 installed distributions. |
| Offline research | 54 cases reproduced across three configurations. A separately frozen 16-case challenge exposed incomplete evidence recovery. Gold support, abstentions and unresolved errors are documented in EVALUATION_REPORT.md. |
| UI and Docker | Built the image, started it on loopback, verified UID 10001, exercised approval through report generation in Chromium and checked a 390-pixel viewport. Screenshots are checked in. |
| Live infrastructure | Local Ollama returned six usable plans in seven attempts against recorded sources. Hosted Tavily/Gemini, hosted Actions and live-web performance remain unverified. |

Owner release gates are both key revocations, review of deployment configurations for reuse, historical assignment redistribution rights and approval of the exact candidate SHA. Review security and evaluation limitations before any decision to change the local push block. History cleanup or force-push requires separate approval.

## Final presentation review

The release candidate preserves the application at reviewed commit `13425a20f17b763893cc08176e1eb9a3bdf883dc`. Release preparation updates documentation only. The owner confirmed that explanation.pdf and the remaining historical assignment material may be distributed, including in Git history. The historical MIT assertion has no accompanying license file or confirmed grant. No license has been assigned.

The outstanding publication checks are explicit owner confirmation of both credential revocations, both provider usage and billing reviews, deployment/CI reuse review and replacement where necessary, and approval of the exact candidate SHA. A draft PR against main, hosted CI status and a CI badge require actual publication and verification.
