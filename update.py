import urllib.request, urllib.parse, xml.etree.ElementTree as ET, json, datetime, email.utils, re
from pathlib import Path
queries={'Tecnología':'bolsa tecnología semiconductores resultados','Salud':'bolsa farmacéuticas biotecnología resultados','Energía':'bolsa energía petróleo eléctricas resultados','Industria':'bolsa industria defensa resultados','Consumo':'bolsa consumo empresas resultados','Finanzas':'bolsa bancos aseguradoras resultados','Macro':'bolsa inflación tipos interés BCE Fed'}
items=[];errors=[];seen=set()
for sector,q in queries.items():
 try:
  url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q+' when:3d','hl':'es','gl':'ES','ceid':'ES:es'})
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'MarketRadar/1.0'}),timeout=20) as r: root=ET.fromstring(r.read())
  for i in root.findall('.//item')[:25]:
   title=i.findtext('title','');link=i.findtext('link','');source=i.findtext('source','');date=i.findtext('pubDate','');
   if not title or not link or title in seen:continue
   seen.add(title);t=title.lower();signal='Contexto'
   if re.search(r'cae|caída|desplom|recorta|pérdidas|profit warning',t):signal='Presión bajista / revisar'
   elif re.search(r'sube|eleva|contrato|aprobación|supera|recupera',t):signal='Catalizador potencial'
   elif re.search(r'resultados|dividendo|fusión|adquisición',t):signal='Evento empresarial'
   try:date=email.utils.parsedate_to_datetime(date).isoformat()
   except Exception:date=None
   items.append(dict(title=title,url=link,source=source,date=date,sector=sector,signal=signal))
 except Exception as e:errors.append(sector+': '+str(e))
if not items:raise SystemExit('No se pudieron obtener noticias; se conserva el archivo anterior')
items.sort(key=lambda x:x['date'] or '',reverse=True)
Path('news.json').write_text(json.dumps(dict(updated=datetime.datetime.now(datetime.timezone.utc).isoformat(),items=items,errors=errors),ensure_ascii=False),encoding='utf-8')
