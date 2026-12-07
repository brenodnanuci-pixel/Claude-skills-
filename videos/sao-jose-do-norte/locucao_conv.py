# words.json (ElevenLabs) -> locucao/palavras.json [{w,s,e}] usado pelo build.py
import json, pathlib, sys
R = pathlib.Path(__file__).parent / 'locucao'
d = json.load(open(R / 'words.json', encoding='utf8'))
if isinstance(d, dict): d = d.get('words') or next(v for v in d.values() if isinstance(v, list))
out = []
for x in d:
    w = (x.get('text') or x.get('word') or '').strip()
    if not w or x.get('type') in ('spacing', 'audio_event'): continue
    out.append({'w': w, 's': float(x.get('start', x.get('s'))), 'e': float(x.get('end', x.get('e')))})
assert len(out) > 400 and out[-1]['e'] > 170, (len(out), out[-1])
json.dump(out, open(R / 'palavras.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(out), 'palavras, fim', out[-1]['e'])
