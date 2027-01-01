# Day 6 — custom Semgrep detection rules

Three local rules in [`config/semgrep/secureloop/`](../config/semgrep/secureloop/) encode patterns confirmed during Day 3 triage and changed during Day 4 remediation. The adjacent `.ts` and `.py` files are **rule fixtures**, not application assessment findings. They contain marked vulnerable and fixed examples.

| Rule ID | Finding link | Detects | Deliberate scope |
| --- | --- | --- | --- |
| `secureloop.sequelize-interpolated-sql` | SL-001, SL-002 | A TypeScript template literal with an expression passed to a Sequelize `.query` call | Does not cover concatenation, other database APIs, or prove that interpolated text is attacker controlled |
| `secureloop.redirect-allowlist-substring` | SL-010 | `url.includes(allowedUrl)` inside the `isRedirectAllowed` guard | Targets the observed guard and argument flow; does not model all redirect validation code |
| `secureloop.chroma-retriever-without-session-filter` | SL-011 | A no-argument `as_retriever()` call inside `get_retriever_tool` | Does not catch every retriever configured with search arguments but lacking a session filter |

## Results

Semgrep 1.190.0 ran the three fixture tests on 2027-01-01 UTC: **3/3 passed**. The fixtures include positive and negative examples for each rule. A bounded scan of four files from the pinned baseline source produced **four expected matches, zero scanner errors**: Juice Shop `routes/login.ts:34`, `routes/search.ts:23`, `lib/insecurity.ts:136`, and crAPI `services/chatbot/src/chatbot/retrieverutils.py:80`. Scanning the corresponding four files in the fixed forks produced **zero matches, zero scanner errors**. The pinned sources were extracted from commits `266448aba68cd8ba5915f526a128da4fa7bc3f9f` and `700f03d12a392d9e408260b4beae72ed02a4a1a4`; fixed source was at Juice Shop `8dfeaf9f921a5c72a56669a77cadfa534c8b68c6` and crAPI `12bb338f43de43257d51d3186dbefa5e49c22826`.

Raw JSON stays local in ignored `reports/raw/day6/`: `baseline-scan.json`, `fixed-juice-scan.json`, and `fixed-crapi-scan.json`. The baseline scan used `--no-git-ignore` because the extracted copies live under ignored raw evidence. The rules establish source pattern coverage; they do not replace the Day 5 runtime regressions or create four additional findings in the register.

## Re-run fixture tests

```bash
SEMGREP_SEND_METRICS=off semgrep test config/semgrep/secureloop
```

For a scoped source scan, use `semgrep scan --config config/semgrep/secureloop <local-source-path>`. Record the scanned revision and review each match before treating it as a security finding.
