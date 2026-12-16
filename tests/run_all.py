"""Run every test suite with all add-ons loaded. Prints PASS only if all pass.

Usage: python tests/run_all.py [--quick]   (--quick skips the all-presets pass)
Each suite builds into its own temp copy of skills/study-arcade/references/demo-work, except run_tests.py.
"""
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
env = dict(os.environ, PYTHONUTF8='1'); env.pop('ARCADE_ADDONS', None)
suites = [['run_tests.py'] + ([] if '--quick' in sys.argv else ['--all-presets'])]
suites += [[f] for f in sorted(os.listdir(HERE)) if f.startswith('test_') and f.endswith('.py')]
bad = []
for s in suites:
    t = time.time()
    r = subprocess.run([sys.executable, os.path.join(HERE, s[0])] + s[1:], env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    ok = r.returncode == 0 and r.stdout.rstrip().endswith('PASS')
    print(f"{'PASS' if ok else 'FAIL'}  {' '.join(s)}  ({time.time() - t:.0f}s)")
    if not ok:
        bad.append(s[0]); print('\n'.join((r.stdout + r.stderr).strip().splitlines()[-25:]))
print('FAIL: ' + ', '.join(bad) if bad else 'PASS')
sys.exit(1 if bad else 0)
