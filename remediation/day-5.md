# Day 5 — remediation verification

## Scope and method

Day 5 checked the four Day 4 fixes against local, synthetic data. The Juice Shop baseline was the pinned image on `127.0.0.1:3101`; the patched runtime on `127.0.0.1:3100` used the same pinned image with the three changed TypeScript modules transpiled from fork commit `8dfeaf9f921a5c72a56669a77cadfa534c8b68c6` and overlaid into `/juice-shop/build`. This isolates the changed routes and guard against the baseline dependency set. It is an overlay test, not a complete source build of the fork. The temporary containers were stopped after testing.

The overlay preparation is in `scripts/prepare-day5-juice-overlay.js`, with `scripts/day5-juice-overlay.Dockerfile`; bounded HTTP checks are in `scripts/verify-day5-juice-http.py` and `scripts/verify-day5-juice-baseline.py`. The preparation script requires TypeScript 6.0.3 (`SECURELOOP_TS_MODULE` can name its installed module). The Dockerfile copies the generated `build/routes/login.js`, `build/routes/search.js`, and `build/lib/insecurity.js` over the corresponding modules in the pinned image. Raw local output is in ignored `reports/raw/day5/juice-shop/`. Requests stayed on loopback, used a synthetic account, and did not follow redirects. No password, token, or response body is published.

| Finding | Baseline evidence | Patched evidence | Conclusion |
| --- | --- | --- | --- |
| SL-001 login SQL injection | A literal quote email caused HTTP 500 | Synthetic account creation 201, valid login 200, SQL-shaped email 401 | Fixed in tested route; ordinary password login preserved |
| SL-002 product search SQL injection | Quote search returned HTTP 200, so status alone does not establish exploitability | Ordinary search 200; quote text 200 as data; wildcard marker returned no products | Fixed in tested route; literal matching preserved |
| SL-010 open redirect | Untrusted host with allowed URL in query received 302 and untrusted `Location` | Allowed destination 302; same untrusted destination 406 with no `Location` | Fixed in tested route |

The crAPI fork's chatbot tests ran in the pinned chatbot image with edited source mounted read-only. Four tests passed, including a real `chromadb.EphemeralClient` and `langchain_chroma.Chroma` test with two synthetic session markers. Each session retrieved only its own document; an unknown session retrieved none. The existing tests also checked that the agent forwards the session ID and missing IDs fail closed. Raw output: `reports/raw/day5/crapi/chroma-unittest.log` (local only). The new regression is `services/chatbot/tests/test_retriever_chroma.py` on the fork's `secureloop/day5-verification` branch.

## Verification limits and follow-up

- The Juice Shop overlay verifies the exact changed modules in the pinned runtime. The full fork source build and its complete API/challenge suite have not yet completed. The existing full build attempt is recorded locally in `reports/raw/day5/juice-shop/build.log`; do not describe the overlay as a rebuilt release image.
- The tests covered normal password login but not the second-factor login branch. The original source tests for that branch remain in the fork; a full build should run them.
- The crAPI test validates the retriever's session filter using real Chroma. It does not exercise an end-to-end `/genai/ask` response because the isolated chatbot import connects to PostgreSQL and the local test has no OpenAI key. Session IDs are held in client cookies; account binding is a separate boundary.
- These are focused regressions, not a new broad SAST/DAST/SCA baseline. Remaining findings retain their Day 3 status.
