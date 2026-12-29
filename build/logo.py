"""The logo: a Roman capital L with one gold star of the vault in its angle. Writes icon.svg and, into icons/, the SVG
that each PNG is made from: icon-192/512 (rounded), maskable-192/512 (smaller, for round masks), apple-touch-icon (180, square)."""
import math
B, G = '#2549b4', '#ffd257'
def star(cx, cy, R, r, alt):  # eight points, long and short by turns
    p = []
    for i in range(16):
        a = math.radians(-90 + i * 22.5); q = r if i % 2 else (alt if (i // 2) % 2 else R); p.append(f'{cx + q * math.cos(a):.1f} {cy + q * math.sin(a):.1f}')
    return 'M' + 'L'.join(p) + 'Z'
L = 'M116 108H248V117C222 120 214 128 214 152V356C214 372 220 378 236 378H290C338 378 366 358 384 312L396 315L382 404H116V395C142 392 150 384 150 360V152C150 128 142 120 116 117Z'
def logo(scale, corner=0):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="{corner}" fill="{B}"/>'
            f'<g transform="translate(256 256) scale({scale}) translate(-256 -256)"><path fill="#fff" d="{L}"/><path fill="{G}" d="{star(314, 214, 82, 33, 56)}"/></g></svg>\n')
for name, args in {'icon.svg': (1.3, 112), 'icons/icon.svg': (1.14, 112), 'icons/maskable.svg': (1,), 'icons/apple-touch-icon.svg': (1.14,)}.items(): open(name, 'w').write(logo(*args))
