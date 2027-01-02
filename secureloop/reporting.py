"""Normalize local scanner candidates and compare explicitly scoped runs.

Only scanner identifiers, locations and severity enter the generated report. Raw
messages, secret values, request bodies and ZAP evidence are never copied.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit


SCANNERS = {"semgrep", "gitleaks", "trivy", "zap"}
STATUSES = {"complete", "limited", "failed"}


@dataclass(frozen=True)
class Candidate:
    target: str
    scanner: str
    scope: str
    config: str
    rule: str
    location: str
    severity: str
    evidence: str
    key: str


@dataclass
class Run:
    target: str
    scanner: str
    scope: str
    config: str
    status: str
    path: str
    version: str = "unknown"
    note: str = ""
    candidates: list[Candidate] = field(default_factory=list)
    error: str = ""

    @property
    def identity(self) -> tuple[str, str, str, str]:
        return self.target, self.scanner, self.scope, self.config

    @property
    def usable(self) -> bool:
        return self.status == "complete" and not self.error


def safe_text(value: object) -> str:
    """Keep a single plain-text line, safe for a Markdown table cell."""
    value = str(value or "").replace("\n", " ").replace("\r", " ").strip()
    return html.escape(value).replace("|", "&#124;").replace("`", "&#96;")


def clean_path(value: object) -> str:
    path = str(value or "").replace("\\", "/")
    # Baseline extracts and fork checkouts have different prefixes.
    parts = Path(path).parts
    for marker in ("routes", "lib", "services", "src", "test", "frontend"):
        if marker in parts:
            path = "/".join(parts[parts.index(marker):])
            break
    else:
        if path.startswith("/"):
            path = Path(path).name
    return safe_text(path)


def endpoint(value: object) -> str:
    try:
        parsed = urlsplit(str(value or ""))
    except ValueError:
        return "/"
    # Drop host, query, fragment, user info and credentials from ZAP evidence.
    return safe_text(parsed.path or "/")


def make_candidate(run: Run, rule: object, location: object, severity: object,
                   identity_location: str | None = None) -> Candidate:
    rule_s, location_s = safe_text(rule), safe_text(location)
    parts = (run.target, run.scanner, run.scope, run.config, rule_s,
             identity_location or location_s)
    key = hashlib.sha256("\x1f".join(parts).encode()).hexdigest()[:16]
    return Candidate(run.target, run.scanner, run.scope, run.config, rule_s,
                     location_s, safe_text(severity) or "Unknown", run.path, key)


def parse_semgrep(data: object, run: Run) -> list[Candidate]:
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise ValueError("Semgrep results array missing")
    if data.get("errors"):
        raise ValueError("Semgrep reported scanner errors")
    if data.get("paths", {}).get("scanned") == []:
        raise ValueError("Semgrep scanned zero files")
    return [make_candidate(run, item.get("check_id"),
                           f"{clean_path(item.get('path'))}:{item.get('start', {}).get('line', '?')}",
                           item.get("extra", {}).get("severity"),
                           f"{clean_path(item.get('path'))}@{item.get('extra', {}).get('fingerprint') or item.get('start', {}).get('line', '?')}")
            for item in data["results"]]


def parse_gitleaks(data: object, run: Run) -> list[Candidate]:
    if not isinstance(data, list):
        raise ValueError("Gitleaks report must be an array")
    candidates = []
    for item in data:
        # Fingerprint is used only if present; never read Match, Secret or Message.
        location = f"{clean_path(item.get('File'))}:{item.get('StartLine', '?')}"
        if item.get("Commit"):
            location += "@" + safe_text(item["Commit"])[:12]
        candidates.append(make_candidate(run, item.get("RuleID"), location, "Unknown",
                                         safe_text(item.get("Fingerprint")) or location))
    return candidates


def parse_trivy(data: object, run: Run) -> list[Candidate]:
    if not isinstance(data, dict) or not isinstance(data.get("Results"), list) or not data["Results"]:
        raise ValueError("Trivy Results array missing; scan coverage is unknown")
    candidates = []
    for group in data["Results"]:
        if not isinstance(group.get("Vulnerabilities"), list):
            continue
        artifact = clean_path(group.get("Target"))
        for item in group["Vulnerabilities"]:
            location = f"{artifact}/{safe_text(item.get('PkgName'))}@{safe_text(item.get('InstalledVersion'))}"
            candidates.append(make_candidate(run, item.get("VulnerabilityID"), location,
                                             item.get("Severity")))
    return candidates


def parse_zap(data: object, run: Run) -> list[Candidate]:
    if not isinstance(data, dict) or not isinstance(data.get("site"), list) or not data["site"]:
        raise ValueError("ZAP site array missing")
    candidates = []
    for site in data["site"]:
        for alert in site.get("alerts", []):
            instances = alert.get("instances") or []
            if not instances:
                instances = [{"uri": site.get("@name", ""), "method": "", "param": ""}]
            for item in instances:
                location = f"{safe_text(item.get('method'))} {endpoint(item.get('uri'))}"
                if item.get("param"):
                    location += f" [{safe_text(item['param'])}]"
                candidates.append(make_candidate(run, alert.get("pluginid"), location,
                                                 alert.get("riskdesc") or alert.get("riskcode")))
    return candidates


PARSERS = {"semgrep": parse_semgrep, "gitleaks": parse_gitleaks,
           "trivy": parse_trivy, "zap": parse_zap}


def read_manifest(path: Path) -> list[Run]:
    manifest = json.loads(path.read_text())
    if manifest.get("schema_version") != 1 or not isinstance(manifest.get("reports"), list):
        raise ValueError(f"Invalid manifest: {path}")
    runs = []
    identities = set()
    for entry in manifest["reports"]:
        required = ("target", "scanner", "scope", "config", "status", "path")
        if any(not entry.get(name) for name in required):
            raise ValueError(f"Manifest entry missing required field in {path}")
        if entry["scanner"] not in SCANNERS or entry["status"] not in STATUSES:
            raise ValueError(f"Unknown scanner or status in {path}")
        report_path = (path.parent / entry["path"]).resolve()
        run = Run(entry["target"], entry["scanner"], entry["scope"], entry["config"],
                  entry["status"], entry["path"], str(entry.get("version", "unknown")),
                  str(entry.get("note", "")))
        if run.identity in identities:
            raise ValueError(f"Duplicate target/scanner/scope/config in {path}: {run.identity}")
        identities.add(run.identity)
        if run.status == "complete":
            try:
                data = json.loads(report_path.read_text())
                run.candidates = PARSERS[run.scanner](data, run)
            except (OSError, UnicodeError, ValueError, TypeError, AttributeError) as error:
                run.error = f"unusable report ({type(error).__name__})"
        runs.append(run)
    return runs


def read_register(path: Path | None) -> tuple[dict[str, dict[str, int]], dict[str, dict[str, str]]]:
    if path is None:
        return {}, {}
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    summary: dict[str, dict[str, int]] = {}
    by_id = {}
    for row in rows:
        target = row.get("application", "")
        status = row.get("status", "Unknown")
        bucket = summary.setdefault(target, {})
        bucket[status] = bucket.get(status, 0) + 1
        by_id[row["id"]] = row
    return summary, by_id


def read_review_links(path: Path | None, register: dict[str, dict[str, str]]) -> dict[tuple[str, str, str, str], str]:
    if path is None:
        return {}
    links = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            finding_id = row["finding_id"]
            if finding_id not in register or register[finding_id]["application"] != row["target"]:
                raise ValueError(f"Invalid review link: {finding_id}")
            identity = (row["target"], row["scanner"], row["rule"], row["location"])
            if identity in links:
                raise ValueError(f"Duplicate review link: {finding_id}")
            links[identity] = finding_id
    return links


def compare(baseline: list[Run], current: list[Run]) -> tuple[list[tuple[str, Candidate]], list[str]]:
    old = {run.identity: run for run in baseline}
    new = {run.identity: run for run in current}
    changes: list[tuple[str, Candidate]] = []
    coverage = []
    for identity in sorted(old.keys() | new.keys()):
        before, after = old.get(identity), new.get(identity)
        label = "/".join(identity)
        if before is None or after is None:
            coverage.append(f"{label}: {'baseline' if before is None else 'current'} run missing")
            continue
        if not before.usable or not after.usable:
            coverage.append(f"{label}: incomplete comparison (baseline={before.status}{' error' if before.error else ''}, current={after.status}{' error' if after.error else ''})")
            continue
        old_items = {item.key: item for item in before.candidates}
        new_items = {item.key: item for item in after.candidates}
        for key in sorted(new_items.keys() - old_items.keys()):
            changes.append(("New", new_items[key]))
        for key in sorted(new_items.keys() & old_items.keys()):
            changes.append(("Still reported", new_items[key]))
        for key in sorted(old_items.keys() - new_items.keys()):
            changes.append(("No longer reported", old_items[key]))
    return changes, coverage


def render(baseline: list[Run], current: list[Run], changes: list[tuple[str, Candidate]],
           coverage: list[str], register: dict[str, dict[str, int]],
           register_rows: dict[str, dict[str, str]] | None = None,
           links: dict[tuple[str, str, str, str], str] | None = None) -> str:
    register_rows, links = register_rows or {}, links or {}
    lines = ["# SecureLoop scanner comparison", "",
             "Scanner results are candidates. A missing alert is not proof of remediation.", "",
             "## Coverage", "",
             "| Run | Target | Scanner | Scope | Config | Version | Status | Candidates | Evidence | Note |",
             "| --- | --- | --- | --- | --- | --- | --- | ---: | --- | --- |"]
    for label, runs in (("Baseline", baseline), ("Current", current)):
        for run in sorted(runs, key=lambda item: item.identity):
            status = run.status if not run.error else run.error
            lines.append(f"| {label} | {safe_text(run.target)} | {run.scanner} | {safe_text(run.scope)} | {safe_text(run.config)} | {safe_text(run.version)} | {safe_text(status)} | {len(run.candidates)} | `{safe_text(run.path)}` | {safe_text(run.note)} |")
    lines += ["", "## Comparison", ""]
    if changes:
        counts: dict[tuple[str, str, str], int] = {}
        for kind, item in changes:
            key = (item.target, item.scanner, kind)
            counts[key] = counts.get(key, 0) + 1
        lines += ["| Target | Scanner | Change | Candidates |",
                  "| --- | --- | --- | ---: |"]
        for (target, scanner, kind), count in sorted(counts.items()):
            lines.append(f"| {safe_text(target)} | {scanner} | {kind} | {count} |")
        lines += [""]
        lines += ["| Change | Target | Scanner | Rule or advisory | Location | Severity | Reviewed finding | Key |",
                  "| --- | --- | --- | --- | --- | --- | --- | --- |"]
        for kind, item in sorted(changes, key=lambda pair: (pair[0], pair[1].target, pair[1].scanner, pair[1].rule, pair[1].location)):
            finding_id = links.get((item.target, item.scanner, item.rule, item.location), "")
            reviewed = (f"{finding_id}: {register_rows[finding_id]['status']}" if finding_id else "—")
            lines.append(f"| {kind} | {safe_text(item.target)} | {item.scanner} | {safe_text(item.rule)} | {safe_text(item.location)} | {safe_text(item.severity)} | {safe_text(reviewed)} | `{item.key}` |")
    else:
        lines.append("No comparable candidate changes.")
    lines += ["", "## Coverage gaps", ""]
    lines += [f"- {safe_text(gap)}" for gap in coverage] or ["- None for the listed runs."]
    if register:
        lines += ["", "## Reviewed finding register (separate from scanner counts)", "",
                  "| Target | Status | Findings |", "| --- | --- | ---: |"]
        for target in sorted(register):
            for status, count in sorted(register[target].items()):
                lines.append(f"| {safe_text(target)} | {safe_text(status)} | {count} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare local SecureLoop scanner reports")
    parser.add_argument("report", nargs="?", choices=["report"])
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--register", type=Path)
    parser.add_argument("--links", type=Path, help="Explicit candidate-to-finding review links CSV")
    args = parser.parse_args(argv)
    baseline = read_manifest(args.baseline)
    current = read_manifest(args.current)
    changes, coverage = compare(baseline, current)
    register_summary, register_rows = read_register(args.register)
    links = read_review_links(args.links, register_rows)
    document = render(baseline, current, changes, coverage, register_summary, register_rows, links)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(document)
    print(f"Wrote {args.output}: {len(changes)} comparable candidates, {len(coverage)} coverage gaps")
    return 0
