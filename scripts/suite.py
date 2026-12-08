#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""baoxiao-suite 驱动：发票扫描汇总 + 报销单 PDF 构建。

子命令:
  scan  --src <发票目录>... --rules <rules.toml> --out <工作目录> [--excel <路径>]
        [--exclude <发票号,发票号>] [--exclude-note <原因>]
      解析 PDF/OFD/XML 发票 → 合并去重 → 单位规则检查 → 导出 Excel 汇总表,
      并把完整记录写入 <out>/suite_scan.json 供 agent 核对与后续使用。
      照片发票不进自动解析,由 agent 视觉识别后按 references/packet-fields.md 并入报销单流程。
  build --work <工作目录>
      调用 packet/build_packet.py 生成 报销单.pdf + 发票查重台账.csv
      （需 <work>/config.json 与 <work>/invoices.json,依赖 pymupdf 与 Chrome/Edge）。
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

try:  # Windows GBK 控制台兜底
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = Path(__file__).resolve().parent           # scripts/
ROOT = HERE.parent                               # baoxiao-suite/
sys.path.insert(0, str(ROOT))

RULE_FIELDS = {"buyer_name", "buyer_tax_id", "date_from", "date_to", "category_limits"}


def load_rules(path):
    if not path:
        return {}
    import tomllib
    with open(path, "rb") as f:
        data = tomllib.load(f)
    bad = set(data) - RULE_FIELDS
    if bad:
        print(f"rules.toml 忽略未知字段: {', '.join(sorted(bad))}")
    return {k: v for k, v in data.items() if k in RULE_FIELDS}


def cmd_scan(args):
    import fapiao_kit as fk

    rules = load_rules(args.rules)
    excluded = {x.strip() for x in (args.exclude or "").split(",") if x.strip()}
    records = fk.scan(list(args.src), rules=rules or None)
    for r in records:
        if r.fields.get("number") in excluded or r.key in excluded:
            r.recognized = False
            r.warnings.append(args.exclude_note or "按用户要求剔除,不计入报销合计")

    data = fk.summary(records)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "suite_scan.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    excel = Path(args.excel) if args.excel else out / "发票汇总.xlsx"
    try:
        fk.export_xlsx(records, str(excel))
    except PermissionError:  # 旧表被 Excel 占用时另存,不覆盖
        excel = excel.with_name(excel.stem + "_v2.xlsx")
        fk.export_xlsx(records, str(excel))

    print(json.dumps({"excel": str(excel), "scan_json": str(out / "suite_scan.json"),
                      "totals": data["totals"],
                      "flagged": [[r["fields"].get("number") or r["primary"],
                                   [i["message"] for i in r["issues"]]]
                                  for r in data["records"] if r["issues"]]},
                     ensure_ascii=False, indent=1))


def _locked(p):
    """Windows 文件被占用检测：可追加打开即未锁（空追加不改动内容）。"""
    import os
    if not p.exists():
        return False
    try:
        if os.name == "nt":
            with open(p, "ab"):
                pass
        return False
    except PermissionError:
        return True


def cmd_build(args):
    work = Path(args.work)
    script = ROOT / "packet" / "build_packet.py"
    out = work
    if _locked(work / "报销单.pdf"):
        n = 2
        while (work / f"v{n}").exists():
            n += 1
        out = work / f"v{n}"
        out.mkdir(parents=True, exist_ok=True)
        print(f"[提示] 报销单.pdf 被占用（可能正在查看）,本次产物改存 {out}")
    return subprocess.call([sys.executable, "-I", str(script),
                            "--config", str(work / "config.json"),
                            "--data", str(work / "invoices.json"),
                            "--out", str(out)])


def main():
    ap = argparse.ArgumentParser(prog="baoxiao-suite")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan", help="扫描发票目录 → 去重/规则检查/Excel 汇总")
    s.add_argument("--src", nargs="+", required=True, help="发票文件或目录（递归）")
    s.add_argument("--rules", help="单位规则 toml（buyer_name/buyer_tax_id 等）")
    s.add_argument("--out", required=True, help="工作目录（输出 suite_scan.json）")
    s.add_argument("--excel", help="Excel 汇总表输出路径,默认 <out>/发票汇总.xlsx")
    s.add_argument("--exclude", default="", help="要剔除的发票号,逗号分隔")
    s.add_argument("--exclude-note", default="按用户要求剔除,不计入报销合计")
    b = sub.add_parser("build", help="从 config.json + invoices.json 构建报销单 PDF 包")
    b.add_argument("--work", required=True, help="工作目录（含 config.json / invoices.json）")
    args = ap.parse_args()
    if args.cmd == "scan":
        cmd_scan(args)
    else:
        sys.exit(cmd_build(args))


if __name__ == "__main__":
    main()
