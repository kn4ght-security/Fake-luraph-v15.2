import json
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from engine.compiler import compile_luraph_v15

PORT = 3000
PUBLIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")

class ObfuscatorHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, payload: dict):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            index_path = os.path.join(PUBLIC_DIR, "index.html")
            with open(index_path, "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        if self.path == "/api/v1/obfuscate":
            try:
                content_length = int(self.headers.get("Content-Length", 0))
                raw_body = self.rfile.read(content_length).decode("utf-8")
                data = json.loads(raw_body)
                script = data.get("script", "")
                if not script.strip():
                    self._send_json(400, {"error": "Script đầu vào không được để trống."})
                    return

                # Locked server-side configuration preset
                options = {
                    "node": "main",
                    "target_version": "Roblox",
                    "optimization_level": "Level 2",
                    "vm_compression": True,
                    "disable_line_info": True,
                    "anti_tamper": True,
                    "anti_dump": True,
                    "watermark": "-- This file was protected using Luraph Obfuscator v15.2 [https://lura.ph/]",
                }
                obfuscated = compile_luraph_v15(script, options)
                self._send_json(200, {
                    "success": True,
                    "version": "v15.2",
                    "obfuscated": obfuscated,
                    "size": len(obfuscated)
                })
            except Exception as e:
                self._send_json(500, {"error": str(e)})
        else:
            self.send_error(404, "Endpoint not found")

if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", PORT), ObfuscatorHandler)
    print(f"[*] Luraph v15.2 Mod Obfuscator Server đang chạy tại: http://127.0.0.1:{PORT}")
    print(f"[*] API Endpoint: POST http://127.0.0.1:{PORT}/api/v1/obfuscate")
    server.serve_forever()
