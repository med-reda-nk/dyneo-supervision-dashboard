import json
import base64
from pathlib import Path

root = Path(__file__).resolve().parent.parent
path = root / 'flows' / 'supervision-poc.json'
flow = json.loads(path.read_text(encoding='utf-8'))

def node(id, type, name, x, y, wires, **extra):
    return {'id': id, 'type': type, 'z': 'tab-supervision-poc', 'name': name,
            'x': x, 'y': y, 'wires': wires, **extra}

html = (root / 'dashboard' / 'index.html').read_text(encoding='utf-8')
dashboard_func = "msg.headers = {'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store'};\nmsg.payload = " + json.dumps(html, ensure_ascii=False) + ";\nreturn msg;"

def static_asset_nodes(asset_id, name, url, file_path, content_type, x, y):
    encoded = base64.b64encode(file_path.read_bytes()).decode('ascii')
    handler = (f"msg.headers = {{'Content-Type':'{content_type}','Cache-Control':'no-cache'}};\n"
               f"msg.payload = Buffer.from('{encoded}','base64');\nreturn msg;")
    request_id, function_id, response_id = f'http-{asset_id}', f'fn-{asset_id}', f'http-{asset_id}-response'
    return [
        node(request_id, 'http in', name, x, y, [[function_id]], url=url, method='get', upload=False, swaggerDoc=''),
        node(function_id, 'function', f'Servir {name}', x + 260, y, [[response_id]],
             func=handler, outputs=1, timeout=0, noerr=0, initialize='', finalize='', libs=[]),
        node(response_id, 'http response', f'Réponse {name}', x + 520, y, []),
    ]

dashboard_root = root / 'dashboard'
asset_specs = [
    ('scene-bundle', 'Three.js scene', '/assets/scene.bundle.js', dashboard_root / 'assets' / 'scene.bundle.js', 'text/javascript; charset=utf-8', 140, 900),
    ('table-long', 'Modèle GLB table longue', '/assets/models/prep-table-long.glb', dashboard_root / 'assets' / 'models' / 'prep-table-long.glb', 'model/gltf-binary', 140, 980),
    ('table-short', 'Modèle GLB table courte', '/assets/models/prep-table-short.glb', dashboard_root / 'assets' / 'models' / 'prep-table-short.glb', 'model/gltf-binary', 140, 1060),
    ('basis-js', 'Basis texture decoder', '/assets/basis/basis_transcoder.js', dashboard_root / 'node_modules' / 'three' / 'examples' / 'jsm' / 'libs' / 'basis' / 'basis_transcoder.js', 'text/javascript; charset=utf-8', 140, 1140),
    ('basis-wasm', 'Basis texture transcoder', '/assets/basis/basis_transcoder.wasm', dashboard_root / 'node_modules' / 'three' / 'examples' / 'jsm' / 'libs' / 'basis' / 'basis_transcoder.wasm', 'application/wasm', 140, 1220),
]

new_nodes = [
    node('http-dashboard', 'http in', 'DYNEO Production Dashboard', 140, 640, [['fn-dashboard']],
         url='/dashboard', method='get', upload=False, swaggerDoc=''),
    node('fn-dashboard', 'function', 'Servir l’interface web', 390, 640, [['http-dashboard-response']],
         func=dashboard_func, outputs=1, timeout=0, noerr=0, initialize='', finalize='', libs=[]),
    node('http-dashboard-response', 'http response', 'Dashboard HTML', 630, 640, []),
    node('http-config-get', 'http in', 'Lire la configuration', 140, 720, [['fn-config-get']],
         url='/api/config', method='get', upload=False, swaggerDoc=''),
    node('fn-config-get', 'function', 'Retourner la configuration active', 400, 720, [['http-config-get-response']],
         func="const defaults={takt_s:75,cycle_alert_s:75,wip_alert:4,max_events:200,version:1};\nconst cfg=flow.get('config')||defaults;\nmsg.payload={...cfg}; return msg;",
         outputs=1, timeout=0, noerr=0, initialize='', finalize='', libs=[]),
    node('http-config-get-response', 'http response', 'Réponse configuration', 650, 720, []),
    node('http-config-put', 'http in', 'Mettre à jour la configuration', 150, 800, [['fn-config-put']],
         url='/api/config', method='put', upload=False, swaggerDoc=''),
    node('fn-config-put', 'function', 'Valider et enregistrer les seuils', 420, 800, [['http-config-put-response']],
         func="const c=msg.payload||{};\nconst keys=['takt_s','cycle_alert_s','wip_alert','max_events'];\nconst limits={takt_s:[1,3600],cycle_alert_s:[1,3600],wip_alert:[1,1000],max_events:[20,5000]};\nfor(const k of keys){const v=Number(c[k]);if(!Number.isFinite(v)||v<limits[k][0]||v>limits[k][1]||(k==='max_events'&&!Number.isInteger(v))){msg.statusCode=400;msg.payload={ok:false,error:'Invalid '+k+'; value out of allowed range.'};return msg;}}\nconst old=flow.get('config')||{version:0};\nconst next={takt_s:Number(c.takt_s),cycle_alert_s:Number(c.cycle_alert_s),wip_alert:Number(c.wip_alert),max_events:Number(c.max_events),version:(old.version||0)+1,updated_at:new Date().toISOString()};\nflow.set('config',next);\nlet events=flow.get('events')||[];flow.set('events',events.slice(0,next.max_events));\nmsg.payload={ok:true,config:next};return msg;",
         outputs=1, timeout=0, noerr=0, initialize='', finalize='', libs=[]),
    node('http-config-put-response', 'http response', 'Réponse sauvegarde configuration', 690, 800, []),
]
for spec in asset_specs:
    if spec[3].is_file():
        new_nodes.extend(static_asset_nodes(*spec))
    else:
        raise FileNotFoundError(f'Missing dashboard asset: {spec[3]}')
for item in new_nodes:
    existing = next((i for i, current in enumerate(flow) if current['id'] == item['id']), None)
    if existing is None:
        flow.append(item)
    else:
        flow[existing] = item
path.write_text(json.dumps(flow, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
network_path = root / 'dashboard' / 'flow_dashboard_poste1_reseau.json'
network_flow = json.loads(network_path.read_text(encoding='utf-8'))
combined = flow + network_flow
ids = [item.get('id') for item in combined if item.get('id')]
if len(ids) != len(set(ids)):
    raise ValueError('Flow IDs must be unique before generating the Raspberry Pi flow.')
combined_path = root / 'flows' / 'raspberry-pi.json'
combined_path.write_text(json.dumps(combined, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Embedded dashboard ({len(html):,} characters) and synchronized dashboard/config endpoints in {path}')
print(f'Built combined Raspberry Pi flow with {len(combined)} nodes: {combined_path}')
