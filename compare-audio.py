"""Run original and patched Glasshouse's audio routes with the same local test fixtures."""
from collections import Counter
from pathlib import Path
import argparse
import json
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('original', type=Path, help='clean Glasshouse checkout')
parser.add_argument('patched', type=Path, help='checkout with the live audio change applied')
options = parser.parse_args()

# Use both the full route and new tests from the candidate with each server.
# Keep its deep equality assertion, and measure calls instead of asserting the reduced count.
source = (options.patched / 'test/test-audio.js').read_text(encoding='utf-8')
stop = '      assert.deepEqual(calls.map'
if source.count(stop) != 1:
    raise SystemExit('Unexpected test-audio.js. Check that the candidate patch is applied.')
probe = source[:source.index(stop)] + """      console.log('PROBE ' + JSON.stringify([task.name, result, calls.length, mapReads - maps, launches - processes]));
      process.nextTick(next);
    }, '/api/audio/now');
  });
}
next();
"""


def measure(label, folder):
    # Keep the fixture's module paths and working directory identical to a normal test run.
    with tempfile.NamedTemporaryFile('w', dir=folder.resolve() / 'test', suffix='.cjs',
                                     encoding='utf-8', delete=False) as file:
        target = Path(file.name)
        file.write(probe)
    try:
        run = subprocess.run(['node', str(target)], text=True, capture_output=True, timeout=90)
    finally:
        target.unlink()
    if run.returncode:
        raise SystemExit(run.stderr[-1800:] or run.stdout[-1200:])
    rows = [json.loads(line[6:]) for line in run.stdout.splitlines() if line.startswith('PROBE ')]
    if len(rows) != 90:
        raise SystemExit(f'{label} returned {len(rows)} samples. Expected the 90 cases at 776774b6.')
    print(f'{label:10}  {len(rows)} results   {sum(r[2] for r in rows)} helper calls   '
          f'{sum(r[3] for r in rows)} map reads   {sum(r[4] for r in rows)} process launches')
    print('  calls per reading -> number of readings', sorted(Counter(r[2] for r in rows).items()))
    return rows


base = measure('Unchanged', options.original)
new = measure('Candidate', options.patched)
if [r[:2] for r in base] != [r[:2] for r in new]:
    raise SystemExit('A response changed or a test was reordered.')
if any(row[2:] != [4, 0, 0] for row in new):
    raise SystemExit('Unexpected query count, map read or process launch in the new route.')
print('PASS. All 90 public responses are identical. Counts measure simulated helper calls, not timing.')
