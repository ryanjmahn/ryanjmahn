"""Build showcase.svg: floating windows of papers and hackathons.
usage: python3 showcase.py folder_of_images
"""
import sys
from base64 import b64encode
from io import BytesIO
from pathlib import Path
from PIL import Image

W, H, BAR = 900, 590, 20
# file, label, x, y, width, crop as fractions (left, top, right, bottom); later rows sit on top
WINDOWS = [
    ("contaminated-ancestors.png", "neurips '26 · trust-ai-eval", 24, 24, 262, (.13, .08, .87, .72)),
    ("cartographic-generalization.png", "neurips '26 · aidar", 612, 30, 262, (.13, .08, .87, .72)),
    ("kras-g12d-switch-ii-benchmark.png", "cjsj · honorable mention", 316, 12, 266, (.06, .06, .94, .82)),
    ("univabio-home.webp", "univabio.org", 594, 326, 304, (0, 0, 1, 1)),
    ("dsh-home.webp", "dshhacks.org", 14, 316, 320, (0, 0, 1, 1)),
    ("stemise-home.webp", "stemise.org", 286, 348, 306, (0, 0, 1, 1)),
]

def window(i, folder, name, label, x, y, w, crop):
    img = Image.open(folder / name).convert("RGB")
    img = img.crop([round(f * s) for f, s in zip(crop, img.size * 2)])
    ih = round(w * img.height / img.width)
    img.thumbnail((w * 2, ih * 2))  # 2x for retina
    buf = BytesIO()
    img.save(buf, "JPEG", quality=85)
    h = ih + BAR
    assert x >= 0 and x + w <= W and y >= 7 and y + h + 5 <= H, f"{name} leaves the canvas"
    return f'''<g class="f" style="animation-delay:-{i * .7:.1f}s"><g transform="translate({x},{y})">
<rect x="3" y="5" width="{w}" height="{h}" rx="8" opacity=".25"/>
<clipPath id="c{i}"><rect width="{w}" height="{h}" rx="8"/></clipPath>
<g clip-path="url(#c{i})"><rect width="{w}" height="{h}" fill="#1c1c1c"/>
<circle cx="12" cy="10" r="3" fill="#8c8c8c"/><circle cx="22" cy="10" r="3" fill="#8c8c8c"/><circle cx="32" cy="10" r="3" fill="#8c8c8c"/>
<text x="44" y="13.5" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10" fill="#fff">{label}</text>
<image y="{BAR}" width="{w}" height="{ih}" href="data:image/jpeg;base64,{b64encode(buf.getvalue()).decode()}"/></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="7.5" fill="none" stroke="#8c8c8c" stroke-opacity=".5"/>
</g></g>'''

if __name__ == "__main__":
    body = "\n".join(window(i, Path(sys.argv[1]), *row) for i, row in enumerate(WINDOWS))
    Path("showcase.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>@keyframes f{{50%{{transform:translateY(-6px)}}}}.f{{animation:f 4.2s ease-in-out infinite}}@media(prefers-reduced-motion:reduce){{.f{{animation:none}}}}</style>
{body}
</svg>
''')
