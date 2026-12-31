"""Build showcase/*.svg: papers with sites floating in front, one linkable tile per window.
GitHub allows one link per image, so the README lays six tiles edge to edge.
usage: python3 showcase.py folder_of_images
"""
import sys
from base64 import b64encode
from io import BytesIO
from pathlib import Path
from PIL import Image

W, TOP, BOTTOM, BAR = 300, 276, 236, 20  # tile width, row heights, title bar
NEURIPS, CJSJ, FULL = (.13, .08, .87, .72), (.06, .06, .94, .82), (0, 0, 1, 1)  # crops: left, top, right, bottom
# per column: (file, label, y, crop) for the paper, then for the site in front of it
COLUMNS = [
    (("contaminated-ancestors.png", "neurips '26 · trust-ai-eval", 22, NEURIPS), ("dsh-home.webp", "dshhacks.org", 8, FULL)),
    (("kras-g12d-switch-ii-benchmark.png", "cjsj · honorable mention", 8, CJSJ), ("stemise-home.webp", "stemise.org", 28, FULL)),
    (("cartographic-generalization.png", "neurips '26 · aidar", 22, NEURIPS), ("univabio-home.webp", "univabio.org", 8, FULL)),
]

def window(folder, name, label, y, crop, x, w):
    """Return (svg, bottom edge)."""
    img = Image.open(folder / name).convert("RGB")
    img = img.crop([round(f * s) for f, s in zip(crop, img.size * 2)])
    ih = round(w * img.height / img.width)
    img.thumbnail((w * 2, ih * 2))  # 2x for retina
    buf = BytesIO()
    img.save(buf, "JPEG", quality=85)
    h, c = ih + BAR, f"c{x}"
    return f'''<g transform="translate({x},{y})">
<rect x="3" y="5" width="{w}" height="{h}" rx="8" opacity=".25"/>
<clipPath id="{c}"><rect width="{w}" height="{h}" rx="8"/></clipPath>
<g clip-path="url(#{c})"><rect width="{w}" height="{h}" fill="#1c1c1c"/>
<circle cx="12" cy="10" r="3" fill="#8c8c8c"/><circle cx="22" cy="10" r="3" fill="#8c8c8c"/><circle cx="32" cy="10" r="3" fill="#8c8c8c"/>
<text x="44" y="13.5" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10" fill="#fff">{label}</text>
<image y="{BAR}" width="{w}" height="{ih}" href="data:image/jpeg;base64,{b64encode(buf.getvalue()).decode()}"/></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="7.5" fill="none" stroke="#8c8c8c" stroke-opacity=".5"/>
</g>''', y + h

def tile(name, y, h, body):
    Path("showcase", Path(name).stem + ".svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {y} {W} {h}" width="{W}" height="{h}">\n{body}\n</svg>\n')

if __name__ == "__main__":
    folder = Path(sys.argv[1])
    Path("showcase").mkdir(exist_ok=True)
    for i, (paper, site) in enumerate(COLUMNS):
        back, back_end = window(folder, *paper, x=22, w=256)
        front, front_end = window(folder, *site, x=6, w=286)
        assert TOP + site[2] < back_end < TOP + front_end and front_end + 5 <= BOTTOM, "site must cover the paper's end"
        tile(paper[0], 0, TOP, back)
        # papers stay still so the piece repeated here always lines up with the tile above
        tile(site[0], TOP, BOTTOM, f'''<style>@keyframes f{{50%{{transform:translateY(-6px)}}}}.f{{animation:f 4.2s ease-in-out -{i * 1.4:.1f}s infinite}}@media(prefers-reduced-motion:reduce){{.f{{animation:none}}}}</style>
{back}
<g transform="translate(0,{TOP})"><g class="f">{front}</g></g>''')
