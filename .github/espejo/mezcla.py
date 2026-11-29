# Valida el JSON del Worker y, si no trae avances de participación, usa los de avances.json (rama live).
import json, os, sys
d = json.load(open('n.json'))
if not isinstance(d, dict):
    sys.exit(1)
if not d.get('avances') and os.path.exists('avances.json'):
    d['avances'] = json.load(open('avances.json'))
json.dump(d, open('n.json', 'w'), ensure_ascii=False, separators=(',', ':'))
