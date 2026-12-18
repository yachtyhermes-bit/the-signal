import os

from PIL import Image

src = '/home/chino/thesignal/drive_inbox/nvda-hero.jpg'
im = Image.open(src)
print('in', im.size, im.mode)
w, h = im.size
target = 16 / 9
if w / h > target:
    nw = int(h * target)
    im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
else:
    nh = int(w / target)
    im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
im = im.resize((1920, 1080), Image.LANCZOS).convert('RGB')
size = 0
for q in (82, 78, 74, 70):
    im.save('/tmp/nvda_hero.jpg', 'JPEG', quality=q, optimize=True, progressive=True)
    size = os.path.getsize('/tmp/nvda_hero.jpg')
    print('q', q, 'bytes', size)
    if size < 400000:
        break
print('final', Image.open('/tmp/nvda_hero.jpg').size, size)
