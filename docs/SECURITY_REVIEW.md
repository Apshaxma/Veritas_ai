# Security review
| Surface | Control and evidence | Residual exposure |
|---|---|---|
| Historical credentials | Provider-specific pattern scan across reachable trees and Gitleaks history scan. Gitleaks detected the Google key introduction. Signature scan also detected Tavily. See the remediation inventory. | Nine historical main.py revisions contain both values. Provider action remains open. |
| Hosted processing | Default recorded/offline execution. New environment credentials and explicit hosted opt-in required. Query suggestions are parsed against a schema. | Search terms go to Tavily, the question goes to Gemini when selected. API graph execution explicitly disables LangSmith tracing. The trusted operator controls the process environment. |
| HTTP retrieval | Exact approved hostname, HTTPS/443 only, public IPv4 resolution, numeric connection endpoint and hostname-verified TLS. Robots policy checked separately. All redirects and compressed payloads rejected. Size, protocol and wall-time bounds are tested. | Publisher terms and permission are operator-reviewed. Network egress enforcement outside the process adds a separate control. |
| Retrieved instructions | No scripts, tools or model calls consume page content as instructions. Excerpts remain untrusted text. A small phrase filter suppresses common injection distractors. | A malicious source can make false factual claims or influence ranking. |
| Local dashboard | Loopback startup, trusted host checks, cross-origin write rejection, DOM text insertion, escaped exports and generated IDs. | A local process with operator access can read/delete sessions. External links lead to untrusted publishers. |
| Storage and logging | Local SQLite file created mode 0600, parameterized queries, exception-class logging, session IDs in progress events. | Text backups, export downloads and database remnants require local retention controls. |
| Resource limits | Per-session budgets, timeouts, one active graph. Default container runs as UID 10001. | Concurrent plan requests and total disk usage have no global quota. Use one worker and a trusted operator. |
| Dependencies | Locked Python graph. pip-audit found no known advisories in the installed environment during this cycle. Bandit reported no findings in app.py, main.py and veritas. | Tool coverage and advisory databases are incomplete. OS image CVEs were not scanned. |

Publication is blocked in this checkout by a local pre-push hook and disabled push URL. Both are administrative safeguards that a user can override. Neither changes the public repository or revokes a key.

At release review, Gitleaks scanned a fresh export of the current Git index with zero findings. A separate history run with all reachable refs retained the historical Google-key finding. The supplementary history inventory in CREDENTIAL_REMEDIATION.md uses only provider signatures and records file names and commit IDs. Never export raw historical patches for public review.
