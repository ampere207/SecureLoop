# Day 4 — Focused remediation

Four Day 3 findings were selected from priority groups 1 and 2. Changes live on the published `secureloop/day4-remediation` branches in the two application forks; pinned baseline branches remain unchanged. Case studies: [SL-001](SL-001.md), [SL-002](SL-002.md), [SL-010](SL-010.md), and [SL-011](SL-011.md). This page records the Day 4 state; [Day 5 verification](day-5.md) records the later results.

| Finding | Fork commit | Change | Status at Day 4 close |
| --- | --- | --- | --- |
| SL-001, login SQL injection | Juice Shop `8dfeaf9f921a5c72a56669a77cadfa534c8b68c6` | Bind email and password hash in the login query | Fix implemented; verification pending |
| SL-002, product search SQL injection | Same Juice Shop commit | Bind the search term and escape literal `LIKE` wildcards | Fix implemented; verification pending |
| SL-010, open redirect | Same Juice Shop commit | Parse destination and compare allowed origin and path | Fix implemented; verification pending |
| SL-011, cross-session chat retrieval | crAPI `27a49f1e014ff504925fb2978ab19f3405dfc736` | Require a session ID and filter Chroma retrieval by session metadata | Fix implemented; verification pending |

## Verification completed today

- The seven changed Juice Shop TypeScript files passed Node 22 syntax checks. Output: ignored `reports/raw/day4/juice-shop/syntax.log`.
- `scripts/verify-day4-juice.js` executed the changed SQL statements with Sequelize and in-memory SQLite in the pinned Juice Shop image, with networking disabled. Valid synthetic login and normal search returned expected rows; SQL-shaped strings returned no unauthorized rows; deleted products stayed excluded. The script also executed the changed redirect guard and checked allowed and rejected destinations. Output: ignored `reports/raw/day4/juice-shop/isolated-sql-redirect.log`.
- Three crAPI retriever regression tests passed using synthetic session markers. They check session-scoped results, missing-session denial, and propagation of the session ID into the retriever. Output: ignored `reports/raw/day4/crapi/retriever-unittest.log`.
- `git diff --check` passed in both forks before commits.

## Verification identified at Day 4 close

The pinned Juice Shop image is the baseline build and does not contain the new fork code. The checkout has no installed Node dependencies or resolved lockfile, so its API and unit suites were not run against the modified app. The changed tests are committed with the source. Day 5 should build from the fork revision, run the focused login, search, and redirect tests, check legitimate user flows, and compare the patched runtime with the baseline. Some upstream challenge tests intentionally expect the old vulnerable behavior and will need review when running broader suites.

The crAPI regression uses an in-memory fake to isolate the retriever contract; it does not prove behavior against a live Chroma collection or an end-to-end chatbot response. The chatbot module import in the pinned image attempts a PostgreSQL connection during import, so an isolated full import failed with `postgresdb` unavailable. Day 5 should run a two-session test against a build from the pinned crAPI source and verify the actual Chroma filter and normal chat behavior. The crAPI published image revision is still unverified. Session IDs are stored in client cookies; the new filter scopes retrieval to the supplied session ID but does not independently bind that ID to an authenticated account. Review that boundary before claiming account-level isolation.

These are committed source remediations with bounded checks, not completed runtime closure. The finding register uses `Fix implemented` until the behavior and relevant tests pass on patched application builds.
