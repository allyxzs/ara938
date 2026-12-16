"""Servidor local do ARA 938 (só 127.0.0.1, só stdlib)."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import auditar
from .web import PAGINA_HTML

PORTA_PADRAO = 9380


class Manipulador(BaseHTTPRequestHandler):
    def _json(self, status: int, valor) -> None:
        corpo = json.dumps(valor, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):  # noqa: N802 (nome da stdlib)
        rota = self.path.split("?")[0]
        if rota == "/":
            corpo = PAGINA_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        elif rota == "/api/health":
            self._json(200, {
                "ok": True, "status": "ok", "agente": "ara938",
                "nome": "Governança de Agentes", "porta": PORTA_PADRAO,
                "simulacao": True,
            })
        elif rota == "/api/demo":
            self._json(200, auditar())
        else:
            self._json(404, {"erro": "rota desconhecida"})

    def do_POST(self):  # noqa: N802
        rota = self.path.split("?")[0]
        if rota != "/api/auditar":
            self._json(404, {"erro": "rota desconhecida"})
            return
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
            if tamanho > 256 * 1024:
                raise ValueError("corpo grande demais (máx. 256 KB)")
            bruto = self.rfile.read(tamanho) if tamanho else b"{}"
            dados = json.loads(bruto.decode("utf-8") or "{}")
            if not isinstance(dados, dict):
                raise ValueError("corpo precisa ser um objeto JSON do conselho")
            self._json(200, auditar(dados))
        except (ValueError, json.JSONDecodeError) as e:
            self._json(400, {"erro": str(e)})

    def log_message(self, formato, *args):  # silêncio: nada de log de requisições
        pass


def criar_servidor(porta: int = PORTA_PADRAO) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta: int = PORTA_PADRAO) -> None:
    servidor = criar_servidor(porta)
    print(f"ARA 938 — sala de conselho em http://127.0.0.1:{porta} (só nesta máquina)")
    print("Simulação rotulada: conselho fictício, não governa agente real.")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
