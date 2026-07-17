# -*- coding: utf-8 -*-
import json
pay = json.load(open('korea_payload.json', encoding='utf-8'))
payload = json.dumps(pay['precise'], ensure_ascii=False, separators=(',',':'))
regions = open('regions_index.json', encoding='utf-8').read()
APP = open('atlas_template.html', encoding='utf-8').read()
open('korea_toilet_finder_kakao.html','w',encoding='utf-8').write(APP.replace('__DATA__', payload).replace('__REGIONS__', regions))
import os
print('written', os.path.getsize('korea_toilet_finder_kakao.html')//1024//1024, 'MB')
