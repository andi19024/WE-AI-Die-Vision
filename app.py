"""Loopback-only interface for an explicitly installed local Ollama instance."""
import json
import logging
import secrets
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

TOKEN = secrets.token_urlsafe(32)
PORT = 8766
MAX_REQUEST = 16000
MAX_RESPONSE = 2000000


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def reply(self, data, status=200, kind='application/json', nonce=None):
        body = data.encode('utf-8') if isinstance(data, str) else json.dumps(data).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', kind + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        scripts = f"'nonce-{nonce}'" if nonce else "'none'"
        self.send_header('Content-Security-Policy', f"default-src 'none'; script-src {scripts}; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        self.send_header('Referrer-Policy', 'no-referrer')
        self.end_headers()
        self.wfile.write(body)

    def valid_host(self):
        return self.headers.get_all('Host') == [f'127.0.0.1:{self.server.server_port}']

    def do_GET(self):
        if not self.valid_host():
            return self.reply({'error': 'Invalid host'}, 403)
        if self.path == '/':
            page = Path(__file__).with_name('chat.html').read_text(encoding='utf-8')
            nonce = secrets.token_urlsafe(24)
            page = page.replace('__TOKEN__', TOKEN).replace('__NONCE__', nonce)
            return self.reply(page, kind='text/html', nonce=nonce)
        self.reply({'error': 'Not found'}, 404)

    def do_POST(self):
        origin = f'http://127.0.0.1:{self.server.server_port}'
        if (self.path != '/chat' or not self.valid_host()
                or self.headers.get_all('X-WE-Token') != [TOKEN]
                or self.headers.get_all('Origin') != [origin]):
            self.close_connection = True
            return self.reply({'error': 'Forbidden'}, 403)
        try:
            lengths = self.headers.get_all('Content-Length', [])
            if len(lengths) != 1 or self.headers.get('Transfer-Encoding') is not None:
                raise ValueError('invalid framing')
            n = int(lengths[0])
            if not 0 < n <= MAX_REQUEST:
                raise ValueError('invalid length')
            raw = self.rfile.read(n)
            if len(raw) != n:
                raise ValueError('incomplete body')
            data = json.loads(raw)
            prompt, model, lang = data['prompt'], data['model'], data['lang']
            if (not isinstance(prompt, str) or not 0 < len(prompt.strip()) <= 4000
                    or len(prompt) > 4000 or not isinstance(model, str)
                    or not 0 < len(model.strip()) <= 100 or len(model) > 100
                    or lang not in ('de', 'en')):
                raise ValueError('invalid fields')
        except (ValueError, KeyError, TypeError, UnicodeDecodeError, TimeoutError):
            self.close_connection = True
            return self.reply({'error': 'Invalid input'}, 400)
        payload = {
            'model': model, 'stream': False,
            'messages': [
                {'role': 'system', 'content': 'You are WE AI, a voluntary assistant. Respect autonomy and privacy. Be factual, acknowledge uncertainty, encourage constructive dialogue. Reply in ' + ('German' if lang == 'de' else 'English')},
                {'role': 'user', 'content': prompt},
            ],
        }
        try:
            request = urllib.request.Request(
                'http://127.0.0.1:11434/api/chat', data=json.dumps(payload).encode('utf-8'),
                headers={'Content-Type': 'application/json'})
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request, timeout=120) as response:
                raw = response.read(MAX_RESPONSE + 1)
            if len(raw) > MAX_RESPONSE:
                raise ValueError('upstream response too large')
            answer = json.loads(raw)['message']['content']
            if not isinstance(answer, str):
                raise ValueError('invalid upstream response')
        except (OSError, ValueError, KeyError, TypeError, UnicodeDecodeError) as error:
            logging.warning('Local Ollama request failed: %s', type(error).__name__)
            return self.reply({'error': 'Local Ollama/model unavailable. Check installation and model name.'}, 503)
        self.reply({'answer': answer})


if __name__ == '__main__':
    print(f'WE AI: http://127.0.0.1:{PORT}')
    ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
