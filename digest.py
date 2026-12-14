import argparse
import gzip
import json
import re
from collections import Counter

from ngxtop.config_parser import LOG_FORMAT_COMBINED, REGEX_LOG_FORMAT_VARIABLE


def field(match):
    name = match.group(1)
    # 按字段限制匹配范围，避免长异常行引起大量回溯。
    rule = {
        "time_local": r"[^\]]+",
        "status": r"[1-5][0-9]{2}",
        "body_bytes_sent": r"(?:[0-9]+|-)",
        "remote_addr": r"\S+",
        "remote_user": r"\S+",
    }.get(name, r'[^"]*')
    return f"(?P<{name}>{rule})"


template = LOG_FORMAT_COMBINED.replace("[", r"\[").replace("]", r"\]")
pattern = re.compile(re.sub(REGEX_LOG_FORMAT_VARIABLE, field, template))


def summarize(lines, threshold=None):
    statuses = Counter()
    paths = Counter()
    skipped = 0
    for line in lines:
        match = pattern.fullmatch(line.rstrip("\r\n"))
        if not match:
            skipped += 1
            continue
        status = match["status"]
        statuses[status] += 1
        if status.startswith("5"):
            parts = match["request"].split()
            path = parts[1].split("?", 1)[0] if len(parts) > 1 else ""
            paths[path if path.startswith("/") else "未知路径"] += 1
    total = sum(statuses.values())
    failures = sum(paths.values())
    alert = threshold is not None and failures * 100 >= threshold * total
    return {
        "code": 3 if not total else 2 if alert else 0,
        "requests": total, "skipped": skipped, "statuses": statuses,
        "error_percent": round(100 * failures / total, 3) if total else None,
        "top_5xx": dict(paths.most_common(5)),
    }


def main():
    parser = argparse.ArgumentParser(description="汇总访问日志中的服务端错误")
    parser.add_argument("file")
    parser.add_argument("--alert-percent", type=float)
    args = parser.parse_args()
    if args.alert_percent is not None and not 0 < args.alert_percent <= 100:
        parser.error("阈值必须大于零且不超过一百")
    reader = gzip.open if args.file.endswith(".gz") else open
    try:
        with reader(args.file, "rt", encoding="utf-8", errors="replace") as source:
            result = summarize(source, args.alert_percent)
    except (OSError, EOFError) as error:
        result = {"code": 3, "error": str(error)}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result["code"]


if __name__ == "__main__":
    raise SystemExit(main())
