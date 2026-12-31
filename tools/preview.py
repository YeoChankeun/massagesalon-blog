#!/usr/bin/env python3
"""글을 네이버에 올라간 모습과 비슷하게 보여 주는 미리보기를 만든다.

python3 tools/preview.py 글번호 결과.html
결과.html과 함께 결과-1.jpg, 결과-2.jpg ... 사진도 만든다. 사용자에게는 어디서나 열리는 사진을 보낸다.
fonttools와 brotli가 있으면 쓰는 글자만 넣어 파일이 작아진다.

실제로 게시된 글의 PC 캡처(2026-12-31, 006-roro)를 재서 맞춘 값이다. 글 너비 886, 나눔바른고딕,
제목 32, 본문 19(줄 간격 34.2), 소제목 24, 꺾쇠 460x119, 구분선 220. 강조 색은 자동 입력 도구 0.64가
네이버 색상표에서 고르는 색이다. 지도와 링크 카드는 자리와 크기만 표시한다.
휴대폰 화면은 실제 캡처로 재지 않았다.
"""
import base64
import colorsys
import html
import io
import json
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAVER = ['#004e82', '#00756a', '#740060', '#823f00']  # 네이버 색상표에서 실제로 들어가는 어두운 색

SKIN = '#557a74'  # 블로그 스킨의 기본 글자색. 도구가 색을 넣지 않는 글 제목에 나온다


def subset(b, text):
    try:
        from fontTools import subset as fs
        from fontTools.ttLib import TTFont
        f = TTFont(io.BytesIO(b))
        o = fs.Options(flavor='woff2')
        w = fs.Subsetter(o)
        w.populate(text=text)
        w.subset(f)
        f.flavor = 'woff2'
        out = io.BytesIO()
        f.save(out)
        return out.getvalue()
    except ImportError:
        return b


def fonts(text):
    """글씨체를 npm에서 받아 파일 안에 넣는다. 못 받으면 비슷한 글씨체로 보인다."""
    with tempfile.TemporaryDirectory() as d:
        try:
            name = subprocess.run(['npm', 'pack', '--silent', '@kfonts/nanum-barun-gothic@0.3.0'], cwd=d,
                                  capture_output=True, text=True, timeout=60, check=True).stdout.split()[-1]
            with tarfile.open(Path(d) / name) as t:
                read = {w: t.extractfile(f'package/NanumBarunGothic{n}.woff2').read() for n, w in (('', 400), ('Bold', 700))}
        except (OSError, KeyError, IndexError, subprocess.SubprocessError, tarfile.TarError) as e:
            print(f'⚠ 글씨체를 못 받아서 글자 모양과 폭이 실제와 다름: {e}', file=sys.stderr)
            return ''
    return ''.join(f'@font-face{{font-family:NB;font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(subset(b, text)).decode()})}}' for w, b in read.items())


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
    text = title + d['tags'] + ''.join(r[0] for b in d['blocks'] if b['k'] == 'p' for r in b['r']) + ' '.join(heads) + '링크카드가들어는자리네이버지도없으면검색량에따라바뀔수있제목: /' + json.dumps([b['map'] for b in d['blocks'] if 'map' in b], ensure_ascii=False)
    Path(dest).write_text(f'''<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<style>{fonts(text)}
body{{max-width:886px;margin:24px auto;padding:0 12px;text-align:center;font:19px/34.2px NB,"NanumBarunGothic","Nanum Gothic",sans-serif;background:#fff;color:#000;word-break:keep-all}}
p{{margin:0}}h1{{font-size:32px;line-height:1.4;font-weight:400;color:{SKIN};text-align:left;margin:0 0 24px;padding:0 0 24px 8px;border-bottom:1px solid #e5e5e5}}
img{{display:block;width:100%;margin:30px 0 15px}}hr{{border:0;border-top:1px solid #ddd;width:220px;margin:60px auto 59px}}
.h{{font-size:24px;line-height:43px;position:relative;width:min(460px,92%);height:119px;box-sizing:border-box;margin:79px auto 49px;padding:36px 0}}hr+.h{{margin-top:79px}}
.h:before,.h:after{{content:"";position:absolute;width:26px;height:26px;border:solid #4a4a4a;border-width:6px 0 0 6px;left:0;top:0}}.h:after{{border-width:0 6px 6px 0;left:auto;top:auto;right:0;bottom:0}}
.map,.card{{display:flex;flex-direction:column;justify-content:center;border:1px solid #ddd;background:#f7f8f9;font-size:15px;line-height:1.7;color:#666;box-sizing:border-box}}.map{{height:470px;margin:31px 0 30px}}.card{{height:112px;width:min(452px,100%);margin:31px auto 24px}}
.u{{color:#608cba;text-decoration:underline;overflow-wrap:anywhere}}.g{{color:#666;font-size:14px;line-height:1.7;margin-top:20px}}@media(max-width:600px){{.map{{height:220px}}}}</style>
<h1>{title}</h1>
{body(d)}
<p class=g>{html.escape(d["tags"])}</p>
{other}</html>
''')


SHOT = '''const {chromium}=require('playwright');(async()=>{const [f,o]=process.argv.slice(-2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:910,height:1000}});await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);
const [H,Y]=await p.evaluate(()=>[document.documentElement.scrollHeight,[...document.querySelectorAll('hr')].map(e=>e.getBoundingClientRect().top)]);
const cut=[0];for(const y of Y)if(y-cut.at(-1)>1900)cut.push(Math.round(y)+20);if(H-cut.at(-1)<700&&cut.length>1)cut.pop();cut.push(H);
await p.setViewportSize({width:910,height:H});for(let i=1;i<cut.length;i++)await p.screenshot({path:o+'-'+i+'.jpg',type:'jpeg',quality:88,clip:{x:0,y:cut[i-1],width:910,height:cut[i]-cut[i-1]}});
console.log('사진 '+(cut.length-1)+'장');await b.close()})()'''


def shots(dest):
    dest = Path(dest).resolve()
    for old in dest.parent.glob(dest.stem + '-[0-9].jpg'):
        old.unlink()
    subprocess.run(['node', '-e', SHOT, '--', str(dest), str(dest.with_suffix(''))], check=True, timeout=90)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
    shots(sys.argv[2])
