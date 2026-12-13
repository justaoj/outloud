import json, glob, os, csv, sys, statistics as st
OUT = sys.argv[1]
rows = []
for f in sorted(glob.glob(os.path.join(OUT, 'raw', 'pass-*.json'))):
    r = json.load(open(f)); s = r['scores']
    slides = r['result']['slides']
    failed = sorted(int(k) for k, v in slides.items() if v.get('status') == 'failed')
    rows.append({'talk_id': r['case'], 'title': r['title'], 'pass': r['pass'], 'overall': s['overall'],
                 'overall_level': s['overall_level'], 'slide_average': s['slide_average'], 'whole': s['whole'],
                 'withheld': ';'.join(w['reason'] + (':' + ','.join(map(str, w.get('slides', []))) if w.get('slides') else '') for w in s['withheld']),
                 'whole_status': (r['result']['whole'] or {}).get('status'), 'failed_slides': ','.join(map(str, failed)),
                 'calls': r['usage']['calls'], 'input_tokens': r['usage']['input_tokens'], 'output_tokens': r['usage']['output_tokens'],
                 'seconds': r['seconds']})
rows.sort(key=lambda x: (x['talk_id'], x['pass']))
with open(os.path.join(OUT, 'results.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
talks = {}
for r in rows: talks.setdefault((r['talk_id'], r['title']), []).append(r)
summary = []
for (tid, title), rs in talks.items():
    vals = [r['overall'] for r in rs if r['overall'] is not None]
    summary.append({'talk_id': tid, 'title': title, 'scores': ' / '.join(str(r['overall']) if r['overall'] is not None else 'no grade' for r in rs),
                    'graded_runs': len(vals), 'range': (max(vals) - min(vals)) if len(vals) >= 2 else ''})
with open(os.path.join(OUT, 'summary.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)
for s in summary: print(s)
ranges = [s['range'] for s in summary if s['range'] != '']
pairs = []
for rs in talks.values():
    v = [r['overall'] for r in rs]
    for i in range(len(v)):
        for j in range(i+1, len(v)):
            if v[i] is not None and v[j] is not None: pairs.append(abs(v[i]-v[j]))
print('graded', sum(1 for r in rows if r['overall'] is not None), '/', len(rows))
print('all3', sum(1 for s in summary if s['graded_runs'] == 3), '/', len(summary))
if ranges: print('median range', st.median(ranges), 'max range', max(ranges))
if pairs: print('mean abs pair change', round(sum(pairs)/len(pairs), 2), 'pairs', len(pairs))
print('tokens in', sum(r['input_tokens'] for r in rows), 'out', sum(r['output_tokens'] for r in rows), 'calls', sum(r['calls'] for r in rows))
