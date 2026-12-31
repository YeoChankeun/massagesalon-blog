"""블로그 글 자동 검수. 글쓰기 기준은 tools/README.md에 있다.
사용: python3 tools/check.py            모든 글
      python3 tools/check.py 006-roro  글 하나 (여러 개도 된다)
❌는 고친 뒤에 올리고, ⚠는 사람이 읽고 판단한다. ❌가 하나라도 있으면 종료 코드가 1이다.
사진 속 글자, 사실이 맞는지, 말투는 검사하지 못한다."""
import base64, hashlib, json, re, sys
from pathlib import Path

from preview import near

ROOT = Path(__file__).resolve().parent.parent
LINK = 'https://link.massagesalon.co.kr'
AI = '※ AI 이미지 (실제 매장 아님)'
squash = lambda s: re.sub(r'\s', '', s)
width = lambda s: sum(1 if '가' <= c <= '힣' else .5 for c in s)

# (이름, 정규식): 글, 제목, 태그 어디에도 있으면 안 되는 것
BANNED = [
    ('금액', r'\d[\d,.]*\s*(?:천|만|십만|백만)?\s*원(?!권)|\d+\s*만\s*\d*\s*천|₩'),
    ('층이나 호수', r'(?:지하|지상)?\s*\d+\s*층|\d+\s*호(?!선|점|차|\s*출구)|몇\s*층|몇\s*호(?!선)|층과\s*호수|올라갈\s*층|층수'),
    ('전화번호', r'(?<!\d)0\d{1,3}[-.\s]?\d{3,4}[-.\s]?\d{4}(?!\d)'),
    ('이메일', r'(?!help@massagesalon\.co\.kr)(?<![\w.+-])[\w.+-]+@[\w-]+\.\w+'),
    ('쓰지 않기로 한 문구', r'찾으세요\?|저장하고 방문 전에 확인|오늘도 .{1,12} 하루 보내세요|✔'),
    ('반영구 시술', r'반영구'),
    ('앱에서 결제된다는 말', r'앱(?:에서|으로|\s*안에서)[^.\n]{0,12}(?:결제(?!는|가 안)|예약\s*완료|예약이 끝)'),
]
# 맥락에 따라 괜찮을 수도 있어서 사람이 봐야 하는 것
DOUBT = [
    ('치료 효과처럼 읽히는 말', r'치료(?!\s*중)|완치|효능|교정|디톡스|독소|혈액순환|통증(?:이|을)?\s*(?:없|사라|줄|완화)|면역'),
    ('직접 다녀온 것처럼 읽히는 말', r'(?:제가|직접|저도)\s*(?:가\s*봤|다녀왔|받아\s*봤|방문)|내돈내산'),
]


def text_lines(d):
    return [(''.join(r[0] for r in b['r']), b.get('h')) for b in d['blocks'] if b['k'] == 'p']


def check(e, d, app, recent, kw):
    bad, warn = [], []
    B = d['blocks']
    T = text_lines(d)
    body = '\n'.join(t for t, _ in T)
    title = d.get('head') or d['title']
    heads = d.get('heads', [])
    tags = d['tags'].split()

    # 목록과 글 파일
    if d.get('rev') != e.get('rev'):
        bad.append(f"rev가 다름: 목록 {e.get('rev')}, 글 {d.get('rev')}")
    if not e.get('area'):
        bad.append('목록에 area(지역)가 없음')
    if not app and not e.get('name'):
        bad.append('목록에 name(매장 이름)이 없음')
    c = d.get('color', {})
    if not all(re.fullmatch(r'#[0-9a-fA-F]{6}', c.get(k, '')) for k in 'wp'):
        bad.append('글자 색 color의 w, p가 없음')
    else:
        for k in 'wp':
            r, g, b = (int(c[k][i:i + 2], 16) for i in (1, 3, 5))
            if .3 * r + .59 * g + .11 * b > 120 or max(r, g, b) - min(r, g, b) > 120:
                warn.append(f'글자 색 {c[k]}이 밝거나 쨍함')

    # 쓰면 안 되는 말
    places = [('본문', body), ('제목', title), ('태그', d['tags'])] + [('제목 후보', h['t']) for h in heads]
    for where, s in places:
        for name, rx in BANNED:
            for m in re.finditer(rx, s):
                bad.append(f'{where}에 {name}: "{m.group().strip()}"')
    for name, rx in DOUBT:
        for t, _ in T:
            if re.search(rx, t):
                warn.append(f'{name}: "{t}"')
    for t in {title, *(h['t'] for h in heads)}:
        if '가격' in t:
            bad.append(f'제목에 "가격": "{t}"')
        if not 18 <= len(t) <= 32:
            warn.append(f'제목이 25자 안팎이 아님({len(t)}자): "{t}"')

    # 모양
    for t, h in T:
        if 'http' not in t and width(t) > (12 if h else 16) + .5:
            warn.append(f'{"소제목" if h else "줄"}이 김({width(t):g}자): "{t}"')
    empty = lambda b: b['k'] == 'p' and not ''.join(r[0] for r in b['r']).strip()
    for i, b in enumerate(B):
        if b['k'] == 'hr' and ((i and empty(B[i - 1])) or (i + 1 < len(B) and empty(B[i + 1]))):
            bad.append(f'구분선 바로 앞뒤에 빈 줄이 있음({i + 1}번째 블록)')
        if b.get('h') and i and B[i - 1]['k'] != 'hr':
            warn.append(f'소제목 앞에 구분선이 없음: "{b["r"][0][0]}"')
        if b['k'] == 'p' and not empty(b) and not b.get('h') and b.get('a') != 'c':
            bad.append(f'가운데 정렬이 아님: "{b["r"][0][0]}"')
        m = b.get('map')
        if m and '병원' in m['n'] and re.search(m['road'], m['n'] + ' 장례식장'):
            bad.append('지도가 병원 장례식장을 고를 수 있음: road에 (?!.*장례)를 넣기')
        if b.get('map', {}).get('only'):
            bad.append('지도에 only를 쓰지 않음(옛 규칙)')

    side = sum(1 for b in B if b.get('h') and b.get('a') != 'c')
    if side:
        warn.append(f'가운데 정렬 표시가 없는 소제목 {side}개')

    # 그림
    pics = [(i, b) for i, b in enumerate(B) if b['k'] == 'img']
    for i, b in pics:
        try:
            raw = base64.b64decode(b['src'].split(',', 1)[1], validate=True)
            assert raw[:2] == b'\xff\xd8' or raw[:4] in (b'\x89PNG', b'RIFF')
        except Exception:
            bad.append(f'그림이 깨짐: {b["name"]}')
        if '사진' in b['name'] and not app:
            after = next((''.join(r[0] for r in x['r']) for x in B[i + 1:i + 3] if x['k'] == 'p' and not empty(x)), '')
            if after != AI:
                warn.append(f'{b["name"]} 아래에 AI 이미지 표시가 없음(실제 매장 사진이면 괜찮음)')
    if not any(b['name'] == '썸네일' for _, b in pics):
        bad.append('썸네일이 없음')

    # 태그
    if len(tags) > 30:
        bad.append(f'태그가 30개를 넘음({len(tags)}개)')
    if len(set(tags)) != len(tags):
        bad.append('태그가 겹침: ' + ' '.join(sorted({t for t in tags if tags.count(t) > 1})))
    if tags[-1:] != ['#마사지살롱']:
        bad.append('마지막 태그가 #마사지살롱이 아님')
    if LINK not in body:
        bad.append('앱 설치 링크가 없음')

    n = len(squash(body))
    if app:
        return n, len(pics), bad, warn

    # 매장 글에만 있는 기준
    if not 1300 <= n <= 1900:
        bad.append(f'글자 수가 1,300~1,900자가 아님({n:,}자)')
    if not 5 <= len(pics) <= 8:
        bad.append(f'그림이 5~8장이 아님({len(pics)}장)')
    if not any(b['name'] == '정보카드' for _, b in pics):
        bad.append('정보카드가 없음')
    name = e.get('name', '')
    if name and squash(name) not in squash(title):
        bad.append(f'제목에 상호({name})가 없음')
    if tags[-2:-1] != ['#' + name]:
        bad.append(f'끝에서 두 번째 태그가 #{name}이 아님')
    for what, rx in [('영업시간', r'영업\s*시간|\d+시'), ('주차', '주차'), ('위치', r'위치|주소|인근|근처'),
                     ('앱 안내', '마사지살롱 앱'), ('안심번호 안내', '안심번호'), ('제휴 매장 소개 표시', r'제휴')]:
        if not re.search(rx, body):
            bad.append(f'{what} 내용이 없음')
    if '제휴' not in '\n'.join([t for t, _ in T if t.strip()][-4:]):
        warn.append('제휴 매장 소개 표시가 맨 끝에 없음')
    front = squash(''.join(t for t, _ in T)[:260])
    if heads:
        if heads[0]['t'] != title:
            bad.append('첫 제목 후보가 title과 다름')
        for h in heads:
            for k in h['kw']:
                if not all(p in squash(h['t']) for p in ({k} if k in squash(h['t']) else split_kw(k, kw))):
                    warn.append(f'노리는 말 "{k}"가 제목 후보에 없음: "{h["t"]}"')
        for k in dict.fromkeys(k for h in heads for k in h['kw']):
            if k not in squash(body):
                warn.append(f'노리는 말 "{k}"가 본문에 이어서 나오지 않음')
        firsts = [h['t'].split()[1] if len(h['t'].split()) > 1 else '' for h in heads]
        for w in dict.fromkeys(firsts):
            if w not in front:
                warn.append(f'제목 후보 앞쪽 말 "{w}"가 본문 앞부분에 없음')
    if not kw:
        bad.append('keywords.json에 이 매장이 없음')
    else:
        if kw['name'] != name:
            bad.append(f'keywords.json의 name({kw["name"]})이 목록과 다름')
        for t in tags:
            if t[1:] in kw.get('look', []):
                bad.append(f'{t}: 검색량만 볼 말(look)이 태그에 들어감')

    # 최근 글 5편과 비교
    mine = {t for t, h in T if width(t) >= 7 and 'http' not in t and t != AI}
    for oid, od in recent:
        same = [t for t, _ in dict.fromkeys(text_lines(od)) if t in mine]
        if len(same) > 2:
            warn.append(f'{oid}와 같은 줄 {len(same)}개: ' + ' / '.join(same[:5]))
        if not (od.get('color') and d.get('color')):
            pass
        elif od['color'] == d['color']:
            warn.append(f'{oid}와 글자 색이 같음')
        elif oid == recent[-1][0] and [near(d['color'][k]) for k in 'wp'] == [near(od['color'][k]) for k in 'wp']:
            warn.append(f'{oid}와 네이버에 들어간 뒤의 글자 색이 같음')
        ot = [t for t, _ in text_lines(od) if t.strip()]
        if ot and ot[0] == next(t for t, _ in T if t.strip()):
            bad.append(f'{oid}와 첫 줄이 같음: "{ot[0]}"')
    return n, len(pics), bad, warn


def split_kw(k, kw):
    """상도동스웨디시 → 상도동, 스웨디시. 나눌 수 없으면 그대로."""
    p = (kw or {}).get('pick', {})
    for a in sorted(p.get('area', []), key=len, reverse=True):
        if k.startswith(a) and k[len(a):]:
            return {a, k[len(a):]}
    return {k}


def main(want):
    load = lambda f: json.loads((ROOT / f).read_text(encoding='utf-8'))
    shop, promo, kws = load('index.json'), load('promo.json'), {k['id']: k for k in load('keywords.json')}
    total, posts, pics = 0, {}, {}
    items = [(e, False) for e in shop] + [(e, True) for e in promo]
    known = {e['id'] for e, _ in items}
    if want - known:
        print('목록에 없는 글: ' + ', '.join(sorted(want - known)))
        return 1

    whole = []
    if len(known) != len(items):
        whole.append('목록에 같은 id가 두 번 있음')
    for f in sorted(ROOT.glob('*-*.json')):
        if f.name not in {e['file'] for e, _ in items}:
            whole.append(f'{f.name}: 목록에 없는 글 파일')
    for e, _ in items:
        try:
            posts[e['id']] = load(e['file'])
        except FileNotFoundError:
            whole.append(f"{e['file']}: 목록에는 있는데 파일이 없음")
        except json.JSONDecodeError as x:
            whole.append(f"{e['file']}: 파일 형식이 깨짐({x.lineno}줄)")
    # 같은 그림을 두 번 쓰지 않았는지
    for i, d in posts.items():
        for b in d['blocks']:
            if b['k'] == 'img':
                pics.setdefault(hashlib.md5(b['src'].encode()).digest(), []).append(f'{i} {b["name"]}')
    whole += ['같은 그림: ' + ' = '.join(v) for v in pics.values() if len(v) > 1]
    for w in whole:
        print('❌ ' + w)
    total += len(whole)

    ids = [e['id'] for e in shop]
    for e, app in items:
        i = e['id']
        if i not in posts or (want and i not in want):
            continue
        recent = [] if app else [(o, posts[o]) for o in ids[max(0, ids.index(i) - 5):ids.index(i)] if o in posts]
        try:
            n, p, bad, warn = check(e, posts[i], app, recent, kws.get(i))
        except (KeyError, IndexError, TypeError, StopIteration) as x:
            n, p, bad, warn = 0, 0, [f'글 파일에 빠진 항목이 있음: {x!r}'], []
        total += len(bad)
        print(f"\n{'❌' if bad else '⚠ ' if warn else '✅'} {i}  {n:,}자, 그림 {p}장")
        for s in dict.fromkeys(bad):
            print('   ❌ ' + s)
        for s in dict.fromkeys(warn):
            print('   ⚠  ' + s)
        for s in posts[i].get('manual', []):
            print('   · 직접 확인: ' + s)
    print(f'\n고칠 것 {total}개' if total else '\n고칠 것 없음')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main(set(sys.argv[1:])))
