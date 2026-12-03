import json
import base64
from pathlib import Path

root = Path(__file__).resolve().parent.parent
path = root / 'flows' / 'supervision-poc.json'
flow = json.loads(path.read_text(encoding='utf-8'))
# Keep the custom DYNEO app as the only operator UI; retain MQTT acquisition and its API,
# but strip the duplicate Dashboard 2 widgets from the imported network flow.
legacy_ui_types = {'ui-base', 'ui-page', 'ui-group', 'ui-gauge', 'ui-text', 'ui-chart'}
legacy_ui_ids = {'glb0000000000013', 'glb0000000000014', 'glb000000000001a'}
flow = [item for item in flow if item.get('type') not in legacy_ui_types and item.get('id') not in legacy_ui_ids]
network_tab = next((item for item in flow if item.get('id') == 'glb0000000000001'), None)
if network_tab:
    network_tab['label'] = 'Poste 1 · MQTT acquisition'
    network_tab['info'] = 'Acquisition MQTT Aedes pour le Poste 1. Les mesures alimentent l’API utilisée par le tableau de bord DYNEO.'
parser_node = next((item for item in flow if item.get('id') == 'glb000000000000c'), None)
if parser_node:
    parser_node['wires'] = [[], [], [], []]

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

OPERATOR_STATE_FUNC = """const ids=['ST01','ST02','ST03','ST04'];
const empty=()=>({run_id:null,phase:'idle',active_station:null,started_at:null,completed_at:null,version:0,steps:ids.map(station_id=>({station_id,status:'pending',started_at:null,cycle_started_at:null,completed_at:null,elapsed_s:null,start_source:null})),history:[]});
const state=flow.get('operator_run_state')||empty();
msg.payload={ok:true,state};return msg;"""

OPERATOR_ACTION_FUNC = """const ids=['ST01','ST02','ST03','ST04'];
const input=msg.payload&&typeof msg.payload==='object'?msg.payload:{};
const action=input.action;
const station=String(input.station_id||'');
const fail=(code,error)=>{msg.statusCode=code;msg.payload={ok:false,error};return msg;};
if(!['start','handoff','finish','camera_start'].includes(action))return fail(400,'Unsupported operator action.');
if(!ids.includes(station))return fail(400,'Unknown station.');
const fresh=()=>({run_id:null,phase:'idle',active_station:null,started_at:null,completed_at:null,version:0,steps:ids.map(station_id=>({station_id,status:'pending',started_at:null,cycle_started_at:null,completed_at:null,elapsed_s:null,start_source:null})),history:[]});
let prior=flow.get('operator_run_state')||fresh();
let state={...prior,steps:(prior.steps||fresh().steps).map(s=>({...s})),history:[...(prior.history||[])]};
const now=new Date().toISOString();
const elapsedSince=start=>Math.max(0,Math.floor((Date.parse(now)-Date.parse(start||now))/1000));
const beginRun=source=>{state.run_id='POC-'+Date.now();state.phase='running';state.active_station='ST01';state.started_at=now;state.completed_at=null;state.steps=ids.map((station_id,i)=>({station_id,status:i===0?'active':'pending',started_at:i===0?now:null,cycle_started_at:i===0?now:null,completed_at:null,elapsed_s:null,start_source:i===0?source:null}));};
let entry;
if(action==='camera_start'){
  const count=Number(input.camera_count),previous=Number(input.previous_count);
  if(station!=='ST01'||!Number.isInteger(count)||count<0||!Number.isInteger(previous)||previous!==count+1)return fail(400,'Camera cycle requires a one-count decrease at Poste 1.');
  if(state.phase==='running'){
    if(state.active_station!=='ST01')return fail(409,'Poste 1 is not the active station.');
    state.steps[0]={...state.steps[0],cycle_started_at:now,elapsed_s:null,start_source:'camera'};
    entry={action:'camera_cycle_start',station_id:'ST01',previous_count:previous,camera_count:count,label:'Camera count decreased · Poste 1 cycle started',timestamp:now,run_id:state.run_id};
  }else{
    beginRun('camera');
    entry={action:'camera_start',station_id:'ST01',previous_count:previous,camera_count:count,label:'Camera count decreased · sequence started at Poste 1',timestamp:now,run_id:state.run_id};
  }
}else if(action==='start'){
  if(state.phase==='running')return fail(409,'A sequence is already active.');
  beginRun('operator');
  entry={action,station_id:'ST01',label:'Sequence started · Poste 1',timestamp:now,run_id:state.run_id};
}else if(action==='handoff'){
  if(state.phase!=='running'||state.active_station!==station)return fail(409,'Only the active post can be completed.');
  const i=ids.indexOf(station);if(i<0||i>=ids.length-1)return fail(409,'Use the final completion action for Poste 4.');
  const started=state.steps[i].cycle_started_at||state.steps[i].started_at;
  state.steps[i]={...state.steps[i],status:'complete',completed_at:now,elapsed_s:elapsedSince(started)};
  state.steps[i+1]={...state.steps[i+1],status:'active',started_at:now,cycle_started_at:now,elapsed_s:null,start_source:'handoff'};
  state.active_station=ids[i+1];
  entry={action,station_id:station,next_station_id:ids[i+1],label:'Poste '+(i+1)+' complete · Poste '+(i+2)+' started',timestamp:now,run_id:state.run_id};
}else{
  if(state.phase!=='running'||state.active_station!=='ST04'||station!=='ST04')return fail(409,'Complete the posts in sequence before finishing.');
  const started=state.steps[3].cycle_started_at||state.steps[3].started_at;
  state.steps[3]={...state.steps[3],status:'complete',completed_at:now,elapsed_s:elapsedSince(started)};
  state.phase='complete';state.active_station=null;state.completed_at=now;
  entry={action,station_id:'ST04',label:'Sequence complete · Poste 4',timestamp:now,run_id:state.run_id};
}
state.version=(state.version||0)+1;state.history=[...state.history,entry].slice(-100);
flow.set('operator_run_state',state);
msg.payload={ok:true,state,message:entry.label};return msg;"""

def operator_endpoint_nodes(prefix, tab_id, base_path, x, y):
    def make(node_id, node_type, name, nx, ny, wires, **extra):
        return {'id':node_id,'type':node_type,'z':tab_id,'name':name,'x':nx,'y':ny,'wires':wires,**extra}
    specs=[
        (f'{prefix}-state-in','http in','Read operator sequence',base_path+'/state','get',f'{prefix}-state-fn',f'{prefix}-state-out',OPERATOR_STATE_FUNC),
        (f'{prefix}-action-in','http in','Operator sequence action',base_path+'/action','post',f'{prefix}-action-fn',f'{prefix}-action-out',OPERATOR_ACTION_FUNC),
    ]
    nodes=[]
    for i,(req_id,_,name,url,method,fn_id,out_id,func) in enumerate(specs):
        yy=y+i*100
        nodes.extend([
            make(req_id,'http in',name,x,yy,[[fn_id]],url=url,method=method,upload=False,swaggerDoc=''),
            make(fn_id,'function',name+' · validate and update',x+250,yy,[[out_id]],func=func,outputs=1,timeout=0,noerr=0,initialize='',finalize='',libs=[]),
            make(out_id,'http response',name+' · response',x+500,yy,[]),
        ])
    return nodes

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
new_nodes.extend(operator_endpoint_nodes('operator', 'tab-supervision-poc', '/api/operator', 140, 1300))
network_tab = next((item['id'] for item in flow if item.get('type') == 'tab' and item.get('id') != 'tab-supervision-poc'), 'glb0000000000001')
new_nodes.extend(operator_endpoint_nodes('p1-operator', network_tab, '/api/poste1/operator', 160, 1280))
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
ids = [item.get('id') for item in flow if item.get('id')]
if len(ids) != len(set(ids)):
    raise ValueError('Flow IDs must be unique before writing the consolidated Node-RED flow.')
path.write_text(json.dumps(flow, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
combined_path = root / 'flows' / 'raspberry-pi.json'
combined_path.write_text(json.dumps(flow, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'Embedded dashboard and operator APIs in consolidated flow ({len(flow)} nodes): {path}')
print(f'Synchronized Raspberry Pi deployment flow: {combined_path}')
