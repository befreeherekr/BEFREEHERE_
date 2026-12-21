#!/usr/bin/env python3
"""한국 애플뮤직에서 많이 듣는 노래 100곡을 받아 home/chart.json 에 넣는다(첫 화면 노래 고르기의 첫 목록).
blog-sync.yml 이 저절로 돌린다. 못 받으면 있던 목록을 그대로 둔다."""
import json, pathlib, re, sys, urllib.request
OUT = pathlib.Path(__file__).resolve().parent.parent/'home/chart.json'
URL = 'https://rss.marketingtools.apple.com/api/v2/kr/music/most-played/100/songs.json'
try:
    req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
    rows = json.load(urllib.request.urlopen(req, timeout=30))['feed']['results']
    # 30초 미리듣기 주소는 곡 번호로 한 번 더 물어본다. 못 받아도 목록은 그대로 만든다(그 곡만 소리가 안 난다)
    try:
        req = urllib.request.Request('https://itunes.apple.com/lookup?country=kr&id=' + ','.join(x['id'] for x in rows), headers={'User-Agent': 'Mozilla/5.0'})
        heard = {str(x.get('trackId')): x.get('previewUrl', '') for x in json.load(urllib.request.urlopen(req, timeout=30))['results']}
    except Exception as e:
        heard = {}; print('미리듣기 주소를 못 받음:', e)
    songs = [[x['name'], x['artistName'], x.get('releaseDate', '')[:4], re.sub(r'/\d+x\d+', '/400x400', x['artworkUrl100']), heard.get(x['id'], ''), x['id']] for x in rows]
    if len(songs) < 30: raise ValueError(f'{len(songs)}곡뿐')
except Exception as e:
    sys.exit(print('차트를 못 받아 그대로 둡니다:', e))
OUT.write_text(json.dumps(songs, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
print('차트', len(songs), '곡')
