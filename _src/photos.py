# -*- coding: utf-8 -*-
"""Download Pexels originals and write the crops this site uses.

  3:2 landscape -> assets/img/{name}-{480,800,1200,1600}.jpg
  4:5 portrait  -> assets/img/{name}-p{480,700,900}.jpg
  1.91:1 OGP    -> assets/img/og.jpg
"""
import os
import urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, 'raw')
OUT = os.path.abspath(os.path.join(ROOT, '..', 'assets', 'img'))
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126.0 Safari/537.36')

# name: (pexels id, focus x, focus y)
PHOTOS = {
    'hero-woman':  (6968508, 0.50, 0.42),
    'ribbon-flat': (15305989, 0.50, 0.50),
    'satin-fold':  (8426344, 0.50, 0.50),
}

LAND = [480, 800, 1200, 1600]
PORT = [480, 700, 900]


def crop_to(im, ratio, fx, fy):
    w, h = im.size
    if w / h > ratio:
        nw = int(h * ratio)
        nh = h
    else:
        nw = w
        nh = int(w / ratio)
    cx, cy = int(w * fx), int(h * fy)
    left = min(max(cx - nw // 2, 0), w - nw)
    top = min(max(cy - nh // 2, 0), h - nh)
    return im.crop((left, top, left + nw, top + nh))


def save(im, path, width):
    h = round(width * im.size[1] / im.size[0])
    im.resize((width, h), Image.LANCZOS).save(path, 'JPEG', quality=84,
                                              optimize=True, progressive=True)


def main():
    os.makedirs(RAW, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for name, (pid, fx, fy) in PHOTOS.items():
        raw = os.path.join(RAW, name + '.jpg')
        if not os.path.exists(raw):
            url = (f'https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg'
                   f'?auto=compress&cs=tinysrgb&w=2400')
            req = urllib.request.Request(url, headers={'User-Agent': UA,
                                                       'Referer': 'https://www.pexels.com/'})
            data = urllib.request.urlopen(req, timeout=90).read()
            open(raw, 'wb').write(data)
            print('downloaded', name, len(data))

        im = Image.open(raw).convert('RGB')
        land = crop_to(im, 3 / 2, fx, fy)
        port = crop_to(im, 4 / 5, fx, fy)
        for w in LAND:
            save(land, os.path.join(OUT, f'{name}-{w}.jpg'), w)
        for w in PORT:
            save(port, os.path.join(OUT, f'{name}-p{w}.jpg'), w)
        print('wrote', name, 'landscape', land.size, 'portrait', port.size)

    og = crop_to(Image.open(os.path.join(RAW, 'ribbon-flat.jpg')).convert('RGB'),
                 1.91, 0.5, 0.5)
    save(og, os.path.join(OUT, 'og.jpg'), 1200)
    print('wrote og.jpg')


if __name__ == '__main__':
    main()
