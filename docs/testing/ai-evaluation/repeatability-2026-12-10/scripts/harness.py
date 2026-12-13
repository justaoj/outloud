"""Replay saved inputs through the current feedback_v3 whole-talk scoring path (no DB, no Celery)."""
import json, os, sys, time, csv
from concurrent.futures import ThreadPoolExecutor, as_completed
BACKEND, PACK, MODE = sys.argv[1], sys.argv[2], sys.argv[3]   # MODE: plan | run
OUT = sys.argv[4] if len(sys.argv) > 4 else None
sys.path.insert(0, BACKEND)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
os.environ['OUTLOUD_PUBLIC_SERVICE'] = '0'
import django; django.setup()
from rehearsals.feedback_v3 import pipeline as P, transcript, measurements, llm
import httpx

SKIP = {'07-css-architecture'}
cases = [c for c in json.load(open(os.path.join(PACK, 'inputs.json')))['cases'] if c['id'] not in SKIP]

def inputs_for(c):
    s = c['source']
    speech = transcript.build(s['transcript']['words'], c['slide_events'], s['duration_ms'], [])
    profiles = {d['slide_index']: d for d in c['descriptions']['slides']}
    slides = []
    for sl in sorted(s['slides'], key=lambda x: x['slide_index']):
        p = profiles.get(sl['slide_index'], {})
        f = lambda k: [x['text'] for x in p.get(k, []) if isinstance(x, dict) and not x.get('uncertain')]
        slides.append({'index': sl['slide_index'], 'text': (sl['extracted_text'] or '').strip(), 'kind': 'unknown',
                       'summary': (p.get('summary') or {}).get('text', ''), 'key_ideas': f('key_ideas'),
                       'visual_facts': f('visual_facts'), 'must_cover': []})
    req = c['requirements']
    audience, required = (req.get('audience') or '').strip(), req.get('required_duration_seconds')
    m = measurements.measure(speech, [x['text'] for x in slides], s['duration_ms'], required)
    return P.Inputs(None, audience, required, slides, speech, m, '')

def grade(c, config, http):
    inp = inputs_for(c)
    result = {'slides': {}, 'whole': None}
    work = []
    for i in range(len(inp.slides)):
        status, reason = P.plan_slide_reason(inp, i)
        result['slides'][str(i)] = {'status': status or 'pending'}
        if not status: work.append(('slide', i, P.slide_payload(inp, i)))
    if P.presentation_complete(inp): work.append(('whole', None, P.whole_payload(inp)))
    else: result['whole'] = {'status': 'not_recorded', 'reason': 'presentation_incomplete'}
    if MODE == 'plan':
        return inp, work, None
    everything = inp.speech.by_id()
    measures = {m['id']: m['what'] for m in P.measurement_items(inp) if m['value'] is not None}
    usage = {'input_tokens': 0, 'output_tokens': 0, 'calls': 0}
    deadline = time.monotonic() + P.RUN_BUDGET_SECONDS
    with ThreadPoolExecutor(max_workers=max(1, min(config.max_parallel, len(work)))) as pool:
        futs = {pool.submit(P.call_llm, http, config, k, pl, deadline): (k, i) for k, i, pl in work}
        for fu in as_completed(futs):
            k, i = futs[fu]
            try:
                a = fu.result()
                if k == 'whole':
                    part = P.normalize_whole(a.data, everything, len(inp.slides), measures, inp.speech.language)
                else:
                    own = {s.id: s for s in inp.speech.slides[i].sentences}
                    part = P.normalize_slide(a.data, own, inp.speech.language, supplied_points=[])
                usage['input_tokens'] += a.input_tokens; usage['output_tokens'] += a.output_tokens; usage['calls'] += a.tries
            except llm.LLMError as e:
                part = {'status': 'failed', 'error': e.code}
            if k == 'whole': result['whole'] = part
            else: result['slides'][str(i)] = part
    result['scores'] = P.score(result)
    return inp, work, (result, usage)

if __name__ == '__main__':
    if MODE == 'plan':
        total = 0
        for c in cases:
            inp, work, _ = grade(c, None, None)
            chars = sum(len(json.dumps(pl)) for _, _, pl in work)
            print(c['id'], 'slides', len(inp.slides), 'calls', len(work), 'payload_chars', chars,
                  [k if i is None else i for k, i, _ in work])
            total += len(work)
        print('calls per pass', total)
    else:
        config = llm.Config.from_env()
        passno = int(sys.argv[5])
        os.makedirs(OUT, exist_ok=True)
        with httpx.Client() as http:
            for c in cases:
                t = time.monotonic()
                _, work, (result, usage) = grade(c, config, http)
                rec = {'case': c['id'], 'title': c['title'], 'pass': passno, 'seconds': round(time.monotonic() - t, 1),
                       'usage': usage, 'scores': result['scores'], 'result': result}
                with open(os.path.join(OUT, f"pass-{passno}-{c['id']}.json"), 'w') as fh:
                    json.dump(rec, fh, ensure_ascii=False, indent=1)
                print(passno, c['id'], result['scores']['overall'], result['scores']['withheld'], usage, flush=True)
