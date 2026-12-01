#!/usr/bin/env python3
"""Add serialization entries to Freerouting's GraalVM metadata (src/main/resources/META-INF/native-image/
reachability-metadata.json). Inputs: the class list from ListSer.java and the tracing-agent output of SerProbe.java.

usage: merge_metadata.py <freerouting-src> <ser_classes.txt> <agent-dir>/reachability-metadata.json
"""
import json
import sys

EXTRA = {'java.util.ArrayList', 'java.util.HashMap', 'java.util.HashSet', 'java.util.TreeMap', 'java.util.TreeSet',
         'java.util.LinkedHashMap', 'java.util.LinkedHashSet', 'java.lang.Integer', 'java.lang.Long', 'java.lang.Double',
         'java.lang.Boolean', 'java.lang.Number', 'java.lang.Float', 'java.util.EnumMap', 'java.util.ArrayDeque',
         'long[]', 'float[]', 'java.lang.String[]', 'java.util.BitSet'}

src, listing, agent = sys.argv[1:4]
p = src + '/src/main/resources/META-INF/native-image/reachability-metadata.json'
d = json.load(open(p))
want = {x['type'] for x in json.load(open(agent))['reflection'] if x.get('serializable')}
want |= {l.strip() for l in open(listing) if l.strip()} | EXTRA
by = {x['type']: x for x in d['reflection'] if isinstance(x.get('type'), str)}
changed = 0
for t in sorted(want):
    if t in by:
        if not by[t].get('serializable'):
            by[t]['serializable'] = True
            changed += 1
    else:
        d['reflection'].append({'type': t, 'serializable': True})
        changed += 1
with open(p, 'w') as f:
    json.dump(d, f, indent=2)
    f.write('\n')
print('serializable types', sum(1 for x in d['reflection'] if x.get('serializable')), 'changed', changed)
