# Acceptance and deployment readiness

Run offline from this package directory (Python 3.9+):
```sh
python3 -B -m unittest discover -s tests -v
```
No network, private data, messages or scheduling. The helper checks declared evidence/schema constraints, exact matching, budgets, terminal slot and fail-closed cases. It cannot authenticate live facts or implement durable locking; tests of supplied state are not deduplication integration tests.

| Scenario | Status before deployment |
|---|---|
| Scratch review → correction → exact-hash re-review | Verified synthetic pilot |
| One-time scheduled existing-chat result in origin | Verified synthetic pilot; owner confirmed |
| Native explicit parent notification | Failed; prohibited |
| Exact head/current CI, candidate SHA, missing evidence, tighter limit, stale/duplicate slot | Offline unit checks |
| Repeated dispatch with same ID; durable dedup, race, crash after claim | Pending host integration |
| Slack native push, nonterminal silence, recurring terminal retirement/expiry | Pending host integration |
| Exact-head real PR push, CI and re-review | Pending genuine enrolled PR |
| Illustration transfer, actual domain validators, exact candidate receipt and return | Pending isolated synthetic integration; then separately authorized production |

Install only from a reviewed pinned commit, preserving the package directory; no credential/config copying. Existing illustration exporter is a separate package and is not changed. A host with Python can execute the guard; a host without Python must arrange verified execution or stop. Confirm private route mapping, access, origin binding, exact readback, scope and budget persistence, atomic terminal claim, bounded schedule and cleanup on synthetic data. Do not start recurring or live operations until applicable checks pass. Owner approval remains separate.
