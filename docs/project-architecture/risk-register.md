# Risk Register

| ID | Risk | Impact | Likelihood | Owner | Mitigation | Status |
|---|---|---|---|---|---|---|
| R-001 | Agents drift from goal due to weak task boundaries | High | Medium | Tech Lead | Enforce Router plan + KR mapping + quality gates | Open |
| R-002 | Token costs grow over time | Medium | Medium | Engineering | Track tokens/task, enforce output offloading and compaction policy | Open |
| R-003 | Documentation becomes stale | High | Medium | Engineering | Docs-as-code rule: update docs in same change as code | Open |
| R-004 | False confidence from synthetic eval only | Medium | High | Engineering | Add real-task evaluation samples weekly | Open |

## Update Rules
- Review weekly.
- Close only with evidence in progress log.
- Add ADR reference for structural mitigations.
