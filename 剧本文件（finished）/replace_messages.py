#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
按行读取对话文件，依次覆写目标文件中所有 "message" 字段的值。
"name" 等其他字段保持原样不动。

用法:
    python replace_messages.py dialogues.txt data.json -o new_data.json
    python replace_messages.py H_kaz_5.txt 04kaz_H5.json 
"""

import argparse
import json
import re
import sys


def load_dialogs(path: str):
    """读取对话文件，每行一条对话（保留中间空行，去掉末尾换行产生的空元素）。"""
    with open(path, "r", encoding="utf-8") as f:
        return f.read().splitlines()


def rewrite(dialog_path: str, target_path: str, output_path: str | None = None) -> None:
    dialogs = load_dialogs(dialog_path)
    if not dialogs:
        raise SystemExit(f"纯对话文件为空：{dialog_path}")

    with open(target_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 匹配形如: "message": "任意内容"（支持已转义的引号、反斜杠）
    pattern = re.compile(r'("message"\s*:\s*)"(?:[^"\\]|\\.)*"')

    message_count = len(pattern.findall(content))
    if message_count != len(dialogs):
        print(
            f"[警告] 对话条数({len(dialogs)}) 与 message 条数({message_count}) 不一致，"
            f"将按顺序替换前 {min(message_count, len(dialogs))} 条。",
            file=sys.stderr,
        )

    index = 0

    def repl(match: re.Match) -> str:
        nonlocal index
        if index >= len(dialogs):
            # 对话不够时保留原值，避免破坏文件
            return match.group(0)
        # json.dumps 会自动转义引号、反斜杠、控制字符等，确保输出是合法 JSON 字符串
        value = json.dumps(dialogs[index], ensure_ascii=False)
        index += 1
        return match.group(1) + value

    new_content = pattern.sub(repl, content)

    out = output_path or target_path
    with open(out, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"完成：已替换 {index} 条对话 -> {out}")


def main() -> None:
    p = argparse.ArgumentParser(description="按行将对话覆写到目标文件的 message 字段")
    p.add_argument("dialogs", help="存放对话的文件，每行一条")
    p.add_argument("target", help="需要覆写的目标文件")
    p.add_argument("-o", "--output", help="输出文件（默认直接覆盖目标文件）")
    args = p.parse_args()
    rewrite(args.dialogs, args.target, args.output)


if __name__ == "__main__":
    main()