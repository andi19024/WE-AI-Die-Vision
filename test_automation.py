import unittest
from unittest.mock import patch
import automation
class Tests(unittest.TestCase):
    def test_compute(self):
        self.assertEqual(automation.compute(3),14)
    def test_limits(self):
        for n in (0,-1,100001,True,'3'):
            with self.assertRaises(ValueError): automation.compute(n)
    @patch('automation.health', return_value={'ollama_reachable':False,'free_disk_bytes':100})
    def test_report(self, mock):
        r=automation.cycle()
        self.assertTrue(r['compute_verified'])
        self.assertFalse(r['code_changes'])
        self.assertEqual(r['remote_workers'],0)
        self.assertTrue(r['suggestions'])
if __name__=='__main__': unittest.main()
