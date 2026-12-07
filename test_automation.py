import unittest
import json
import tempfile
from pathlib import Path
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
    def test_write_report_does_not_follow_fixed_temp_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / 'untouched'
            target.write_text('original', encoding='utf-8')
            (root / 'status.tmp').symlink_to(target)
            with patch('automation.ROOT', root):
                automation.write_report({'ok': True})
            self.assertEqual(target.read_text(encoding='utf-8'), 'original')
            self.assertEqual(json.loads((root / 'status.json').read_text()), {'ok': True})
            self.assertEqual(list(root.glob('.status-*.tmp')), [])
if __name__=='__main__': unittest.main()
