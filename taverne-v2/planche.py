import sys
from PIL import Image
o, n, *f = sys.argv[1:]; n = int(n); I = [Image.open(x).convert('RGB') for x in f]; w, h = I[0].size; J = Image.new('RGB', (w * n, h * -(-len(I) // n)))
for i, x in enumerate(I): J.paste(x, (i % n * w, i // n * h))
J.save(o, quality=88)
