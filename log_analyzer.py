"""
Day-10 AM  —  Part B: Server Log Analyzer
Uses Counter and defaultdict to analyse simulated server logs.
Self-study note: Python's logging module uses format strings like
  '%(asctime)s %(levelname)s %(module)s %(message)s'
where %(name)s tokens are replaced at runtime by the LogRecord attributes.
"""

import re
from collections import Counter, defaultdict
from typing import Optional


# ─────────────────────────────────────────────
# SIMULATED SERVER LOG  (30 lines)
# ─────────────────────────────────────────────

RAW_LOGS: list[str] = [
    "2026-03-06 08:00:01 INFO     auth        User login successful: user_42",
    "2026-03-06 08:00:05 INFO     payments    Payment processed: order_101",
    "2026-03-06 08:00:12 WARNING  db          Slow query detected: 3.2s on users table",
    "2026-03-06 08:00:18 ERROR    auth        Invalid token: token_expired",
    "2026-03-06 08:00:25 INFO     api         GET /products 200 OK",
    "2026-03-06 08:00:31 ERROR    db          Connection timeout after 30s",
    "2026-03-06 08:00:40 INFO     auth        User login successful: user_17",
    "2026-03-06 08:00:45 CRITICAL db          Database connection pool exhausted",
    "2026-03-06 08:01:00 INFO     api         GET /orders 200 OK",
    "2026-03-06 08:01:05 ERROR    payments    Payment gateway timeout",
    "2026-03-06 08:01:10 INFO     api         POST /cart 201 Created",
    "2026-03-06 08:01:15 WARNING  auth        Too many login attempts: user_99",
    "2026-03-06 08:01:22 ERROR    auth        Invalid token: token_expired",
    "2026-03-06 08:01:30 INFO     db          Query cache hit: 98%",
    "2026-03-06 08:01:38 ERROR    api         POST /checkout 500 Internal Server Error",
    "2026-03-06 08:01:45 INFO     payments    Refund issued: order_88",
    "2026-03-06 08:01:50 CRITICAL api         Service unreachable: inventory-service",
    "2026-03-06 08:02:01 INFO     auth        User login successful: user_5",
    "2026-03-06 08:02:10 ERROR    db          Connection timeout after 30s",
    "2026-03-06 08:02:18 WARNING  payments    Retry attempt 2 for order_202",
    "2026-03-06 08:02:25 INFO     api         GET /products 200 OK",
    "2026-03-06 08:02:30 ERROR    auth        Invalid token: token_expired",
    "2026-03-06 08:02:40 INFO     db          Schema migration completed",
    "2026-03-06 08:02:48 ERROR    payments    Payment gateway timeout",
    "2026-03-06 08:03:00 INFO     api         DELETE /cart/item 200 OK",
    "2026-03-06 08:03:08 WARNING  db          Slow query detected: 4.1s on orders table",
    "2026-03-06 08:03:15 ERROR    api         GET /report 504 Gateway Timeout",
    "2026-03-06 08:03:22 INFO     auth        Password reset email sent: user_33",
    "2026-03-06 08:03:30 CRITICAL payments    Stripe API key invalid",
    "2026-03-06 08:03:38 INFO     api         GET /health 200 OK",
]

# Regex pattern matching the log format above
_LOG_PATTERN = re.compile(
    r"(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+"
    r"(?P<level>\w+)\s+"
    r"(?P<module>\w+)\s+"
    r"(?P<message>.+)"
)


# ─────────────────────────────────────────────
# STEP 1 — Parse each line into a structured dict
# ─────────────────────────────────────────────

def parse_log_line(line: str) -> Optional[dict]:
    """Parse a single log line into a structured dict.

    Args:
        line: Raw log string in the format:
              'YYYY-MM-DD HH:MM:SS LEVEL module message'

    Returns:
        Dict with keys 'timestamp', 'level', 'module', 'message',
        or None if the line doesn't match the expected format.

    Example:
        >>> parse_log_line("2026-03-06 08:00:01 INFO auth User login")
        {'timestamp': '2026-03-06 08:00:01', 'level': 'INFO', ...}
    """
    match = _LOG_PATTERN.match(line.strip())
    if not match:
        return None
    return match.groupdict()


def parse_all_logs(raw_lines: list[str]) -> list[dict]:
    """Parse a list of raw log strings, skipping malformed lines.

    Args:
        raw_lines: List of raw log strings.

    Returns:
        List of parsed log entry dicts (malformed lines silently skipped).
    """
    return [entry for line in raw_lines if (entry := parse_log_line(line))]


# ─────────────────────────────────────────────
# STEP 2 — Analyse with Counter & defaultdict
# ─────────────────────────────────────────────

def analyse_logs(entries: list[dict]) -> dict:
    """Analyse parsed log entries and produce a summary.

    Args:
        entries: List of parsed log dicts (from parse_all_logs).

    Returns:
        Summary dict with keys:
            total_entries  – int
            error_rate     – float (percentage, 2 dp)
            level_dist     – Counter {level: count}
            top_errors     – list of (message, count) for top-5 errors
            busiest_module – str (module with most log entries)
            errors_by_module – defaultdict {module: [error messages]}

    Example:
        >>> summary = analyse_logs(entries)
        >>> print(summary['error_rate'])
        33.33
    """
    if not entries:
        return {
            "total_entries": 0, "error_rate": 0.0,
            "level_dist": Counter(), "top_errors": [],
            "busiest_module": None, "errors_by_module": defaultdict(list),
        }

    total = len(entries)

    # Level distribution
    level_dist: Counter = Counter(e.get("level", "UNKNOWN") for e in entries)

    # Module activity count
    module_counts: Counter = Counter(e.get("module", "unknown") for e in entries)

    # Most common error / critical messages
    error_messages: Counter = Counter(
        e.get("message", "")
        for e in entries
        if e.get("level") in {"ERROR", "CRITICAL"}
    )

    # Group error messages by module
    errors_by_module: defaultdict[str, list] = defaultdict(list)
    for e in entries:
        if e.get("level") in {"ERROR", "CRITICAL"}:
            errors_by_module[e.get("module", "unknown")].append(e.get("message", ""))

    error_count = level_dist.get("ERROR", 0) + level_dist.get("CRITICAL", 0)

    return {
        "total_entries":    total,
        "error_rate":       round(error_count / total * 100, 2),
        "level_dist":       level_dist,
        "top_errors":       error_messages.most_common(5),
        "busiest_module":   module_counts.most_common(1)[0][0],
        "errors_by_module": errors_by_module,
    }


# ─────────────────────────────────────────────
# DEMO
# ─────────────────────────────────────────────

if __name__ == "__main__":
    entries = parse_all_logs(RAW_LOGS)
    summary = analyse_logs(entries)

    print("=" * 55)
    print("  SERVER LOG ANALYSIS REPORT")
    print("=" * 55)
    print(f"\nTotal log entries : {summary['total_entries']}")
    print(f"Error rate        : {summary['error_rate']}%")

    print("\nLog level distribution:")
    for level, count in sorted(summary["level_dist"].items()):
        bar = "█" * count
        print(f"  {level:10s} {count:3d}  {bar}")

    print(f"\nBusiest module    : {summary['busiest_module']}")

    print("\nTop 5 error messages:")
    for msg, count in summary["top_errors"]:
        print(f"  ({count}x) {msg}")

    print("\nErrors grouped by module:")
    for module, msgs in summary["errors_by_module"].items():
        print(f"  [{module}]  ({len(msgs)} errors)")
        for m in msgs:
            print(f"      • {m}")
