"""사진 2~3장을 같은 크기의 정사각형으로 잘라 한 줄로 붙인다.
사용: python3 row.py 결과.jpg 사진1 사진2 [사진3]   (사진 뒤에 @0.3 을 붙이면 자르는 가로 위치를 0~1로 정한다)"""
import sys
from PIL import Image

def strip(items, W=1200, G=12):
    n = len(items); w = (W - G * (n - 1)) // n
    out = Image.new('RGB', (W, w), '#fff')
    for i, (im, pos) in enumerate(items):
        im = im.convert('RGB'); a = min(im.size)
        x = round((im.width - a) * pos); y = round((im.height - a) * .5)
        out.paste(im.crop((x, y, x + a, y + a)).resize((w, w), Image.LANCZOS), (i * (w + G), 0))
    return out

if __name__ == '__main__':
    items = []
    for a in sys.argv[2:]:
        f, _, p = a.partition('@'); items.append((Image.open(f), float(p or .5)))
    assert 2 <= len(items) <= 3
    strip(items).save(sys.argv[1], quality=90)
