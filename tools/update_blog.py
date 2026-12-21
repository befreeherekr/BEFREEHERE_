#!/usr/bin/env python3
"""네이버 블로그 새 글 목록(RSS)을 받아 read/blog.json 에 쌓고, 글 모음 페이지와 llms.txt 에도 넣는다.
GitHub Actions(.github/workflows/blog-sync.yml)가 하루 몇 번 저절로 돌린다.
글 내용은 옮기지 않고 제목과 링크만 넣는다(같은 글이 두 군데 있으면 검색에 불리함).
시험용: python3 tools/update_blog.py --json 파일  → 그 파일만 만들고 끝낸다"""
import email.utils, html, json, pathlib, re, subprocess, sys, urllib.request
import xml.etree.ElementTree as ET
ROOT = pathlib.Path(__file__).resolve().parent.parent
RSS = 'https://rss.blog.naver.com/everleeday.xml'
OUT = ROOT/'read/blog.json'
SKIP = {'일기장'}          # 개인 글 칸은 빼고, 아래 낱말이 제목에 있으면 넣는다
KEEP = re.compile('장례|부의|발인|조문')
GROUPS = [('장례식', '발인|입관식|상주를'),
          ('반려동물', '강아지|고양이|반려|펫로스|무지개'),
          ('장례 뒤 할 일', '상속|통장|계좌|자동차|상조 가입|카카오톡|49재|답례|기일|사망신고'),
          ('유골과 묘지', '유골|수목장|산분장|봉안|묘지|납골'),
          ('조문과 예절', '조문|부의|조의|상복|복장|부고|초대'),
          ('마음과 준비', '유언|호스피스|요양원|독거|후회|꿈|존엄사|혼자 사시는'),
          ('장례식', '.')]

def split(t):
    """'질문? 자세한 설명 (검색어)' → 질문 / 설명"""
    t = re.sub(r'\s*\([^()]*\)\s*$', '', t.strip())
    m = re.match(r'(.+?\?)\s+(.+)', t)
    return (m[1], m[2]) if m else (t, '')

def fetch():
    req = urllib.request.Request(RSS, headers={'User-Agent': 'Mozilla/5.0'})
    root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read().strip())
    out = []
    for i in root.iter('item'):
        g = lambda k: (i.findtext(k) or '').strip()
        title, cat = g('title'), g('category')
        if cat in SKIP and not KEEP.search(title): continue
        t, s = split(title)
        u = g('link').split('?')[0]
        if not re.fullmatch(r'https://blog\.naver\.com/everleeday/\d+', u): continue
        out.append({'t': t, 's': s, 'd': email.utils.parsedate_to_datetime(g('pubDate')).strftime('%Y-%m-%d'),
                    'u': u, 'g': next(n for n, k in GROUPS if re.search(k, title))})
    return out

new = fetch()
if len(new) < 5: sys.exit('글이 너무 적게 받아져서 그대로 둡니다')
alone = '--json' in sys.argv
path = pathlib.Path(sys.argv[sys.argv.index('--json')+1]) if alone else OUT
old = json.loads(path.read_text(encoding='utf-8'))['posts'] if path.exists() else []
oldest = min(p['d'] for p in new)
have = {p['u'] for p in new}
# RSS 는 최근 50편만 준다. 그보다 오래된 글은 쌓아 둔 것을 쓴다(최근 글이 없어졌으면 블로그에서 지운 것)
posts = sorted(new + [p for p in old if p['u'] not in have and p['d'] < oldest], key=lambda p: (p['d'], p['u']), reverse=True)
path.write_text(json.dumps({'posts': posts}, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
print('블로그 글', len(posts), '편')
if alone: sys.exit()

# AI 가 읽는 안내 파일
p = ROOT/'llms.txt'; s = p.read_text(encoding='utf-8')
block = '## 최근 블로그 글\n' + ''.join(f'- {x["d"]} [{x["t"]}]({x["u"]}){": " + x["s"] if x["s"] else ""}\n' for x in posts[:20])
s = re.sub(r'\n*## 최근 블로그 글\n(?:- .*\n?)*', '\n', s).rstrip('\n') + '\n\n' + block
p.write_text(s, encoding='utf-8')
subprocess.run([sys.executable, str(ROOT/'tools/build_read.py')], check=True)
