# Assessment evidence

The [preflight snapshot](baseline/metadata.json) records the environment, source pins, configured images and database metadata at preparation time. An empty run list means no application assessments are recorded. The crAPI image build revisions remain unconfirmed.

Store original output locally under `raw/<phase>/<target>/<category>/` or the ignored category folders in `baseline/<target>/`. Categories are sast, secrets, sca, containers and dast. Use `<tool>-<UTC timestamp>.<extension>`, for example `semgrep-20261231T123000Z.json`. Keep tutorial output in `raw/fixtures/`.

For each real run, record the target, UTC time, exact tool version, configuration revision or digest, database timestamp if applicable, completion status and relative evidence path. Preserve errors and document coverage gaps. Keep baseline evidence separate from reruns after fixes.

Only publish reviewed summaries under assessments/ or reports/. Remove credentials, tokens, private paths and sensitive request data. Inspect staged changes before committing. Git ignores do not protect files already tracked.
