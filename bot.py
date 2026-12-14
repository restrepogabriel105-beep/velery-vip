
import os
import json
import urllib.parse
import urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

class Servidor(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return

        try:
            with open("index.html", "rb") as f:
                contenido = f.read()

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(contenido)

        except FileNotFoundError:
            self.send_error(404, "No se encuentra index.html")

    def do_POST(self):
        if self.path != "/enviar":
            self.send_error(404)
            return

        try:
            longitud = int(self.headers.get("Content-Length", 0))

            if longitud <= 0 or longitud > 10000:
                self.send_error(400)
                return

            datos = json.loads(self.rfile.read(longitud))
            respuestas = datos.get("respuestas", [])

            if not isinstance(respuestas, list) or len(respuestas) != 5:
                self.send_error(400)
                return

            if not all(
                isinstance(r, str) and 0 < len(r.strip()) <= 1000
                for r in respuestas
            ):
                self.send_error(400)
                return

            if not BOT_TOKEN or not CHAT_ID:
                self.send_error(503)
                return

            mensaje = "📩 NUEVA ENCUESTA VELERY VIP\n\n"

            for i, respuesta in enumerate(respuestas, 1):
                mensaje += f"Pregunta {i}:\n{respuesta.strip()}\n\n"

            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

            cuerpo = urllib.parse.urlencode({
                "chat_id": CHAT_ID,
                "text": mensaje
            }).encode()

            solicitud = urllib.request.Request(url, data=cuerpo)

            with urllib.request.urlopen(solicitud, timeout=15) as r:
                resultado = json.loads(r.read())

            if not resultado.get("ok"):
                raise Exception("Error de Telegram")

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok":true}')

        except Exception:
            self.send_error(500, "No se pudo enviar")

    def log_message(self, formato, *args):
        pass

PUERTO = int(os.environ.get("PORT", 5000))
servidor = HTTPServer(("0.0.0.0", PUERTO), Servidor)

print("VELERY VIP iniciado en el puerto 5000")

servidor.serve_forever()

