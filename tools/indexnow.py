#!/usr/bin/env python3
"""사이트맵의 모든 주소를 IndexNow(빙·네이버·얀덱스 등)에 알린다. 새 글 올린 뒤 실행."""
import json, re, urllib.request
KEY = "30672b14c5b64dbb94a907b8d803ed32"
xml = open(__file__.rsplit('/tools/',1)[0] + '/sitemap.xml').read()
urls = re.findall(r'<loc>(.*?)</loc>', xml)
body = json.dumps({"host": "befreeherekr.com", "key": KEY,
  "keyLocation": f"https://befreeherekr.com/{KEY}.txt", "urlList": urls}).encode()
for ep in ["https://api.indexnow.org/indexnow", "https://searchadvisor.naver.com/indexnow"]:
    req = urllib.request.Request(ep, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        r = urllib.request.urlopen(req, timeout=20); print(ep, r.status, len(urls), "개")
    except Exception as e: print(ep, e)
