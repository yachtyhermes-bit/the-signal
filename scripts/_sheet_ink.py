from PIL import Image
base = '/home/chino/thesignal/public/img/articles/'
names = ['spcx-starmind-orbital-compute-license-2026',
         'sofi-deposit-moat-bank-charter-2026',
         'pstg-all-flash-storage-moat-2026']
imgs = [Image.open(base + n + '.jpg').convert('RGB').resize((860, 484)) for n in names]
sheet = Image.new('RGB', (860, 484 * 3 + 20), (15, 15, 15))
for i, im in enumerate(imgs):
    sheet.paste(im, (0, i * 494))
sheet.save('/tmp/ink_compare.jpg', quality=88)
print('reference top / sofi middle / pstg bottom')
