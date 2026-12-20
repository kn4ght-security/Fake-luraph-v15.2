# Luraph v15.2 Mod Obfuscator (Lua / Roblox Luau)

Bộ công cụ obfuscate mã nguồn Lua / Roblox Luau mô phỏng cấu trúc **Luraph Obfuscator v15.2** (`setmetatable` VM dispatcher, Control-Flow Flattening state machine, Base85 `LPH#` / `LPH!` với bảng từ điển nén 4-byte, mã hóa đa lớp XOR + Rolling Key), **chạy thực thi 100%** trên cả Roblox Executor (`loadstring`) và Lua 5.1 / LuaJIT.

## Cấu trúc thư mục
- `engine/encoder.py`: Bộ mã hóa Base85 (`LPH#`, `LPH!`) + nén từ điển 4-byte (`z`, `y`, `x`, `w`, `{`, `|`, `}`, `~`, `!`, space).
- `engine/compiler.py`: Trình biên dịch tạo VM `setmetatable`, trộn ngẫu nhiên slot index, làm phẳng luồng điều khiển (CFF `while true do if W <= ...`), và mã hóa Rolling XOR.
- `obfuscate.py`: Công cụ dòng lệnh (CLI) obfuscate nhanh file `.lua`.
- `server.py` & `public/index.html`: Giao diện Web Dashboard + Local API (`POST http://127.0.0.1:3000/api/v1/obfuscate`).
- `sample.lua`: File script mẫu để kiểm thử.

## Cách sử dụng

### 1. Chạy qua Web Dashboard & Local API
```bash
python server.py
```
Mở trình duyệt tại `http://127.0.0.1:3000` để dán code hoặc tải file `.lua` lên và nhấn **Obfuscate Script**.

### 2. Chạy bằng dòng lệnh (CLI)
```bash
python obfuscate.py sample.lua -o sample_obf.lua
```
