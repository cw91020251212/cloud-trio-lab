#!/usr/bin/env python3
"""Rebuild practice ZIPs with the lesson 02/06 verify scripts included.

Run from the repository root. Idempotent: existing verify files inside the
ZIPs are replaced, other entries are preserved byte-for-byte.
"""
import io
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERIFY = ROOT / "tools" / "practice-verify"

OLD06 = "重跑：先安裝 Python 3、playwright 及 Chromium，按實際環境修改 executable_path，再執行 python3 verify_local.py。"
NEW06 = "重跑：先安裝 Python 3 同 Node.js，喺本資料夾執行 python3 verify_local.py（唔需要 playwright 或 Chromium）。"


def rebuild_bytes(data: bytes, additions: dict, text_replacements: dict) -> bytes:
    zin = zipfile.ZipFile(io.BytesIO(data))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename in additions:
                continue
            chunk = zin.read(item.filename)
            if item.filename in text_replacements:
                text = chunk.decode("utf-8")
                for old, new in text_replacements[item.filename]:
                    text = text.replace(old, new)
                chunk = text.encode("utf-8")
            info = zipfile.ZipInfo(item.filename, date_time=item.date_time)
            info.external_attr = item.external_attr
            info.compress_type = item.compress_type
            zout.writestr(info, chunk)
        for name, chunk in additions.items():
            zout.writestr(name, chunk)
    return out.getvalue()


def replace_entries(data: bytes, replacements: dict) -> bytes:
    zin = zipfile.ZipFile(io.BytesIO(data))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            chunk = replacements.get(item.filename, zin.read(item.filename))
            info = zipfile.ZipInfo(item.filename, date_time=item.date_time)
            info.external_attr = item.external_attr
            info.compress_type = item.compress_type
            zout.writestr(info, chunk)
    return out.getvalue()


def main() -> None:
    timer = (VERIFY / "verify-timer.cjs").read_bytes()
    log = (VERIFY / "verify-results.log").read_bytes()
    local = (VERIFY / "verify_local.py").read_bytes()

    practice = ROOT / "practice"
    zip02 = rebuild_bytes((practice / "02.zip").read_bytes(),
                          {"verify-timer.cjs": timer, "verify-results.log": log}, {})
    zip06 = rebuild_bytes((practice / "06.zip").read_bytes(),
                          {"verify_local.py": local},
                          {"verify.txt": [(OLD06, NEW06)],
                           "由呢度開始.txt": [(OLD06, NEW06)]})
    all_lessons = replace_entries((practice / "all-lessons.zip").read_bytes(),
                                  {"02.zip": zip02, "06.zip": zip06})
    (practice / "02.zip").write_bytes(zip02)
    (practice / "06.zip").write_bytes(zip06)
    (practice / "all-lessons.zip").write_bytes(all_lessons)
    print("rebuilt practice/02.zip", len(zip02))
    print("rebuilt practice/06.zip", len(zip06))
    print("rebuilt practice/all-lessons.zip", len(all_lessons))

    course = ROOT / "downloads" / "cloud-trio-course.zip"
    if course.exists():
        rebuilt = replace_entries(course.read_bytes(), {
            "course/practice/02.zip": zip02,
            "course/practice/06.zip": zip06,
            "course/practice/all-lessons.zip": all_lessons,
        })
        course.write_bytes(rebuilt)
        print("rebuilt downloads/cloud-trio-course.zip", len(rebuilt))


if __name__ == "__main__":
    main()
