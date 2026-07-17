# -*- coding: utf-8 -*-
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))  # repo root
pay = json.load(open('data/korea_payload.json', encoding='utf-8'))
payload = json.dumps(pay['precise'], ensure_ascii=False, separators=(',',':'))
regions = open('data/regions_index.json', encoding='utf-8').read()
APP = open('apps/atlas_template.html', encoding='utf-8').read()
open('korea_toilet_finder_kakao.html','w',encoding='utf-8').write(APP.replace('__DATA__', payload).replace('__REGIONS__', regions))
print('written', os.path.getsize('korea_toilet_finder_kakao.html')//1024//1024, 'MB')
