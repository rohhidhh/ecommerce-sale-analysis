"""Run the full pipeline: validate, clean, build SQLite, check parity, charts, findings.

Usage:
    python run_all.py
"""

import sys

from olist import charts, clean, config, findings, load, parity, sql, validate


def _log(step: str, message: str) -> None:
    print(f"[{step}] {message}", flush=True)


def main() -> int:
    _log("data", f"reading CSV files from {config.DATA_DIR.resolve()}")

    missing = config.missing_files()
    if missing:
        _log("data", f"missing files: {', '.join(missing)}")
        return 1

    checks = validate.run()
    validate.write_report(checks)
    failed = [c for c in checks if c.failures and c.severity == "error"]
    warnings = [c for c in checks if c.failures and c.severity == "warning"]
    _log("validate", f"{len(checks)} checks, {len(warnings)} warnings, {len(failed)} errors")
    for check in warnings:
        _log("validate", f"warning: {check.name} ({check.failures:,})")
    for check in failed:
        _log("validate", f"ERROR: {check.name} ({check.failures:,})")
    if failed:
        _log("validate", "stopping: fix the failed checks above")
        return 1

    frames = clean.build()
    _log(
        "clean",
        f"{len(frames['orders']):,} orders, {len(frames['sales']):,} delivered item lines",
    )

    db_path = sql.build(frames)
    _log("sql", f"database built at {db_path}")

    problems = parity.compare(frames)
    if problems:
        for problem in problems:
            _log("parity", f"MISMATCH: {problem}")
        _log("parity", "stopping: SQL and pandas disagree")
        return 1
    _log("parity", "SQL and pandas agree on every checked metric")

    charts.write_all(frames)
    _log("charts", f"written to {config.IMAGES_DIR}")

    findings.write(frames)
    _log("findings", f"written to {config.REPORTS_DIR / 'findings.md'} and README.md")

    summary = findings.numbers(frames)
    _log(
        "done",
        f"{summary['total_orders']:,} orders, item revenue R${summary['item_revenue']:,.2f}, "
        f"late rate {summary['late_rate'] * 100:.2f}%",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
