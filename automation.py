"""Explicitly started, local-only scheduler. No arbitrary commands or remote jobs."""
import argparse, datetime, json, shutil, tempfile, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def health():
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open('http://127.0.0.1:11434/api/tags', timeout=3) as r:
            available = r.status == 200
    except OSError:
        available = False
    return {'ollama_reachable': available, 'free_disk_bytes': shutil.disk_usage(ROOT).free}

def compute(n):
    if type(n) is not int or not 1 <= n <= 100000:
        raise ValueError('invalid workload')
    return sum(i*i for i in range(1,n+1))

def cycle():
    n = 10000
    result = compute(n)
    status = health()
    return {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'health': status,
            'compute_verified': result == n*(n+1)*(2*n+1)//6,
            'suggestions': ([] if status['ollama_reachable'] else ['Check local Ollama installation if chat is needed.']),
            'remote_workers': 0, 'code_changes': False}

def write_report(report):
    temp = None
    try:
        with tempfile.NamedTemporaryFile(
                mode='w', encoding='utf-8', dir=ROOT, prefix='.status-',
                suffix='.tmp', delete=False) as file:
            temp = Path(file.name)
            json.dump(report, file, indent=2)
        temp.replace(ROOT / 'status.json')
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repeat', action='store_true', help='Repeat until Ctrl+C')
    p.add_argument('--interval', type=int, default=3600)
    a = p.parse_args()
    if a.interval < 60: p.error('Minimum interval: 60 seconds')
    try:
        while True:
            report = cycle()
            write_report(report)
            print(json.dumps(report, indent=2), flush=True)
            if not a.repeat: break
            time.sleep(a.interval)
    except KeyboardInterrupt:
        print('WE AI stopped.')

if __name__ == '__main__': main()
