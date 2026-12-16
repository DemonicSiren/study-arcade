"""Build the made-up demo arcade (2 systems, marked [Sample]) for a student who wants to look before setting up.

Usage: python3 make_demo.py <empty-or-new-folder>
Copies ../demo-work into the folder, builds it, and prints the path of the finished page.
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.join(HERE, '..', 'demo-work')


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    work = os.path.abspath(sys.argv[1])
    if os.path.exists(work) and os.listdir(work):
        sys.exit(f'{work} is not empty; give a new folder')
    shutil.copytree(DEMO, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns('site', 'build', 'shot_*.png'))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'build_final.py')],
                       env=dict(os.environ, ARCADE_WORK=work, PYTHONUTF8='1'), capture_output=True, text=True)
    if r.returncode:
        sys.exit('demo build failed:\n' + r.stdout[-1500:] + r.stderr[-1500:])
    print(os.path.join(work, 'site', 'index.html'))


if __name__ == '__main__':
    main()
