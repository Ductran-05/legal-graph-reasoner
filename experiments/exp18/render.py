from prepare import *
payload=json.dumps([read(x+'.json') for x in ('questions','citations','gold','report')],ensure_ascii=False)
(base/'index.html').write_text((base/'template.html').read_text().replace('PAYLOAD',payload.replace('<',r'\u003c')))
