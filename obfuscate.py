#!/usr/bin/env python3
import argparse
import sys
import os
from engine.compiler import compile_luraph_v15

def main():
    parser = argparse.ArgumentParser(
        description="Luraph v15.2 Style Lua / Luau Obfuscator (CLI)"
    )
    parser.add_argument("input", help="Đường dẫn file .lua hoặc .txt đầu vào")
    parser.add_argument("-o", "--output", help="Đường dẫn file xuất ra (mặc định: <input>_obf.lua)")
    parser.add_argument("--no-tamper", action="store_true", help="Tắt Anti-Tamper")
    parser.add_argument("--no-dump", action="store_true", help="Tắt Anti-Dump")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"[!] Không tìm thấy file: {args.input}", file=sys.stderr)
        sys.exit(1)

    with open(args.input, "r", encoding="utf-8") as f:
        src = f.read()

    options = {
        "anti_tamper": not args.no_tamper,
        "anti_dump": not args.no_dump,
    }

    obfuscated = compile_luraph_v15(src, options)

    out_path = args.output
    if not out_path:
        base, ext = os.path.splitext(args.input)
        out_path = f"{base}_obf{ext or '.lua'}"

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(obfuscated)

    print(f"[+] Đã obfuscate thành công -> {out_path} ({len(obfuscated):,} bytes)")

if __name__ == "__main__":
    main()
