import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import MagicMock, patch

import app


class ChatServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), app.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.origin = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=5)
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def auth(self):
        return {'Origin': self.origin, 'X-WE-Token': app.TOKEN, 'Content-Type': 'application/json'}

    def test_chat_page_is_served_with_security_headers(self):
        status, headers, body = self.request('GET', '/')
        self.assertEqual(status, 200)
        self.assertIn(b'Local chat', body)
        self.assertIn(app.TOKEN.encode(), body)
        self.assertEqual(headers['Cache-Control'], 'no-store')
        self.assertIn("frame-ancestors 'none'", headers['Content-Security-Policy'])
        self.assertIn("script-src 'nonce-", headers['Content-Security-Policy'])
        self.assertNotIn('__NONCE__', body.decode())

    def test_invalid_host_origin_and_token_are_rejected(self):
        status, _, _ = self.request('GET', '/', headers={'Host': 'evil.example'})
        self.assertEqual(status, 403)
        for header, value in [('Origin', 'http://evil.example'), ('X-WE-Token', 'wrong')]:
            headers = self.auth()
            headers[header] = value
            status, _, _ = self.request('POST', '/chat', body='{}', headers=headers)
            self.assertEqual(status, 403)

    def test_invalid_inputs_are_rejected_before_upstream_call(self):
        cases = [
            '{', '[]', json.dumps({'prompt': ' ', 'model': 'x', 'lang': 'en'}),
            json.dumps({'prompt': 'x' * 4001, 'model': 'x', 'lang': 'en'}),
            json.dumps({'prompt': 'x', 'model': 'x', 'lang': []}),
            'x' * (app.MAX_REQUEST + 1),
        ]
        with patch('app.urllib.request.build_opener') as opener:
            for body in cases:
                with self.subTest(body=body[:40]):
                    status, _, _ = self.request('POST', '/chat', body=body, headers=self.auth())
                    self.assertEqual(status, 400)
            opener.assert_not_called()

    def test_ambiguous_request_framing_is_rejected(self):
        for extra in [('Content-Length', '2'), ('Transfer-Encoding', 'chunked')]:
            with self.subTest(extra=extra):
                connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=5)
                try:
                    connection.putrequest('POST', '/chat')
                    for key, value in self.auth().items():
                        connection.putheader(key, value)
                    connection.putheader('Content-Length', '2')
                    connection.putheader(*extra)
                    connection.endheaders(b'{}')
                    response = connection.getresponse()
                    self.assertEqual(response.status, 400)
                    response.read()
                finally:
                    connection.close()

    def test_successful_chat_sends_only_to_local_ollama(self):
        response = MagicMock()
        response.read.return_value = b'{"message":{"content":"Hello"}}'
        opener = MagicMock()
        opener.open.return_value.__enter__.return_value = response
        with patch('app.urllib.request.build_opener', return_value=opener):
            status, _, body = self.request('POST', '/chat', body=json.dumps({
                'prompt': 'Hi', 'model': 'example', 'lang': 'en',
            }), headers=self.auth())
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {'answer': 'Hello'})
        request = opener.open.call_args.args[0]
        self.assertEqual(request.full_url, 'http://127.0.0.1:11434/api/chat')
        self.assertEqual(json.loads(request.data)['messages'][1]['content'], 'Hi')

    def test_upstream_connection_failure_is_reported(self):
        opener = MagicMock()
        opener.open.side_effect = OSError('unavailable')
        with patch('app.urllib.request.build_opener', return_value=opener):
            status, _, body = self.request('POST', '/chat', body=json.dumps({
                'prompt': 'Hi', 'model': 'example', 'lang': 'en',
            }), headers=self.auth())
        self.assertEqual(status, 503)
        self.assertIn('error', json.loads(body))

    def test_bad_upstream_responses_are_reported(self):
        for upstream in (b'not json', b'{"message":{"content":42}}', b'x' * (app.MAX_RESPONSE + 1)):
            with self.subTest(size=len(upstream)):
                response = MagicMock()
                response.read.return_value = upstream
                opener = MagicMock()
                opener.open.return_value.__enter__.return_value = response
                with patch('app.urllib.request.build_opener', return_value=opener):
                    status, _, body = self.request('POST', '/chat', body=json.dumps({
                        'prompt': 'Hi', 'model': 'example', 'lang': 'en',
                    }), headers=self.auth())
                self.assertEqual(status, 503)
                self.assertIn('error', json.loads(body))


if __name__ == '__main__':
    unittest.main()
