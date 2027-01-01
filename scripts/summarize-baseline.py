import json
from pathlib import Path

root=Path('reports/raw/baseline')
out={}
for name in ('juice-shop','crapi'):
 base=root/name
 info={}
 for label,filename in [('sast','semgrep-code.json'),('secrets','gitleaks.json'),('sca','trivy-fs.json'),('dast','zap-expanded.json')]:
  p=base/filename
  if not p.exists() or not p.stat().st_size:
   info[label]={'status':'missing'}
   continue
  try: data=json.loads(p.read_text())
  except (ValueError,UnicodeError):
   info[label]={'status':'invalid'}
   continue
  if label=='sast':
   info[label]={'status':'partial' if data.get('errors') else 'complete','candidates':len(data.get('results',[])),'errors':len(data.get('errors',[])),'files_scanned':len(data.get('paths',{}).get('scanned',[]))}
  elif label=='secrets':
   info[label]={'status':'complete','candidates':len(data)}
  elif label=='sca':
   results=data.get('Results') or []
   info[label]={'status':'complete' if results else 'limited','candidates':sum(len(x.get('Vulnerabilities') or []) for x in results),'targets_with_results':len(results),'note':'resolved dependencies recorded in image report and CycloneDX SBOM' if not results else ''}
  else:
   sites=data.get('site') or []
   info[label]={'status':'limited','candidates':sum(len(x.get('alerts') or []) for x in sites),'sites':len(sites),'scope':'bounded spider or OpenAPI import, unauthenticated passive checks'}
 image_files=[p for p in base.glob('trivy-image*.json') if not p.name.endswith('.cdx.json')]
 image_counts=[]
 for p in image_files:
  try:
   data=json.loads(p.read_text())
   image_counts.append(sum(len(x.get('Vulnerabilities') or []) for x in data.get('Results') or []))
  except (ValueError,UnicodeError): pass
 info['containers']={'status':'complete' if len(image_counts)==(1 if name=='juice-shop' else 10) else 'partial','images_scanned':len(image_counts),'images_expected':1 if name=='juice-shop' else 10,'candidates':sum(image_counts)}
 active_status_file=base/'zap-active-api-status.json'
 active_report_file=base/'zap-active-api.json'
 if active_status_file.exists():
  active=json.loads(active_status_file.read_text())
  if active_report_file.exists() and active.get('status') in ('completed','stopped_at_limit'):
   info['dast_active']={'status':active['status'],'progress_percent':active.get('active_progress_percent'),'alert_categories':active.get('alert_categories')}
  else:
   info['dast_active']={'status':'incomplete','reason':active.get('error','no usable report')}
 else:
  info['dast_active']={'status':'incomplete','reason':'no usable active report'}
 out[name]=info
Path('reports/baseline/summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
