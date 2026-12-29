"""Writes the list of the site's files into sw.js. Run it from the root of the repository before every push
that changes the site: installed copies only take a new version when this list has changed."""
import hashlib, json, re, subprocess
files = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', 'index.html', 'manifest.json', 'icon.svg', 'icons', 'css', 'js', 'data', 'audio'], capture_output=True, text=True, check=True).stdout.split()
out = {}
for f in sorted(files):
    b = open(f, 'rb').read(); out[f] = [hashlib.sha256(b).hexdigest()[:12], len(b)]
s = open('sw.js').read()
s, n = re.subn(r'^const FILES = .*;$', lambda m: 'const FILES = ' + json.dumps(out, separators=(',', ':')) + ';', s, count=1, flags=re.M); assert n
open('sw.js', 'w').write(s); print(len(out), 'files,', round(sum(x[1] for x in out.values()) / 1e6, 1), 'MB')
