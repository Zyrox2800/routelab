import json
import threading
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from routelab.server import Handler

class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.url=f'http://127.0.0.1:{cls.server.server_port}'
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.thread.join();cls.server.server_close()
    def post(self,data):
        return urlopen(Request(self.url+'/api/search',data=json.dumps(data).encode(),headers={'Content-Type':'application/json'}),timeout=3)
    def test_home(self):
        with urlopen(self.url,timeout=3) as r:
            self.assertIn(b'RouteLab',r.read())
    def test_search(self):
        with self.post({'grid':[[1,2]],'start':0,'goal':1}) as r:
            self.assertEqual(json.load(r)['astar']['cost'],2)
    def test_bad_request(self):
        with self.assertRaises(HTTPError) as e: self.post({'grid':[[0]],'start':0,'goal':0})
        self.assertEqual(e.exception.code,400)
    def test_unknown_path(self):
        with self.assertRaises(HTTPError) as e: urlopen(self.url+'/../search.py',timeout=3)
        self.assertEqual(e.exception.code,404)
