#!/usr/bin/env python3
"""글을 네이버에 올라간 모습과 비슷하게 보여 주는 미리보기를 만든다.

python3 tools/preview.py 글번호 결과.html
글자 크기(본문 19, 소제목 24), 소제목의 꺾쇠 테두리, 색은 자동 입력 도구가 넣는 값에 맞춘 것이고, 지도는 자리만 표시한다.
"""
import colorsys
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAVER = ['#004e82', '#00756a', '#740060', '#823f00']  # 네이버 색상표에서 실제로 들어가는 어두운 색


def hue(c):
    return colorsys.rgb_to_hsv(*(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))[0]


def near(c):
    return min(NAVER, key=lambda n: min(abs(hue(n) - hue(c)), 1 - abs(hue(n) - hue(c))))


def body(d):
    color = {k: near(v) for k, v in d['color'].items()}
    out = []
    for b in d['blocks']:
        if b['k'] == 'hr':
            out.append('<hr>')
        elif b['k'] == 'img':
            out.append(f'<img src="{html.escape(b["src"])}" alt="{html.escape(b["name"])}">')
        else:
            t = ''
            for r in b['r']:
                s = html.escape(r[0])
                if r[0].startswith('http'):
                    s = f'<span class=u>{s}</span><span class=card>링크 카드가 들어가는 자리</span>'
                if r[1]:
                    s = f'<b>{s}</b>' if b.get('h') else f'<b style="color:{color["p" if len(r) > 2 else "w"]}">{s}</b>'
                t += s
            out.append(f'<p{" class=h" if b.get("h") else ""}>{t or "&nbsp;"}</p>')
            if 'map' in b:
                out.append(f'<div class=map>📍 네이버 지도 자리<br>{html.escape(b["map"]["q"][0])}<br>없으면 {html.escape(b["map"]["n"])}</div>')
    return '\n'.join(out)


def main(pid, dest):
    d = json.loads((ROOT / f'{pid}.json').read_text())
    title = html.escape(d.get('head') or d['title'])
    heads = [h['t'] for h in d.get('heads', [])[1:]]
    other = '<p class=g>검색량에 따라 바뀔 수 있는 제목: ' + ' / '.join(map(html.escape, heads)) + '</p>' if heads else ''
    Path(dest).write_text(f'''<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<style>body{{max-width:600px;margin:24px auto;padding:0 12px;text-align:center;font:19px/1.8 "Noto Sans KR",sans-serif;background:#fff;color:#000;word-break:keep-all}}
p{{margin:0}}.h{{font-size:24px;position:relative;width:min(460px,92%);box-sizing:border-box;margin:40px auto 44px;padding:36px 8px}}
.h:before,.h:after{{content:"";position:absolute;width:26px;height:26px;border:solid #4a4a4a;border-width:6px 0 0 6px;left:0;top:0}}.h:after{{border-width:0 6px 6px 0;left:auto;top:auto;right:0;bottom:0}}
h1{{font-size:26px;line-height:1.4;font-weight:400;color:#557a74;text-align:left}}img{{width:100%;margin:10px 0}}
hr{{border:0;border-top:1px solid #ccc;margin:28px 30%}}.map,.card{{display:block;border:1px solid #ccc;background:#f3f5f7;margin:12px 0;font-size:15px;color:#555;padding:14px}}.map{{padding:36px 10px}}
.u{{color:#4a7ab5;text-decoration:underline;overflow-wrap:anywhere}}.g{{color:#666;font-size:14px;margin-top:16px}}</style>
<h1>{title}</h1>
{body(d)}
<p class=g>{html.escape(d["tags"])}</p>
{other}</html>
''')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
