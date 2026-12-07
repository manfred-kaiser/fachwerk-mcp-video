"""Make the poster image with a play button from one frame of the video.

Usage: python make_poster.py <frame png> <out png> [centre x] [centre y] [radius]
The frame is darkened a little, a play button sits in the middle and a label says what the image is.
The label has no length and no version, so the poster stays valid when the video is replaced.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

frame, out = Path(sys.argv[1]), Path(sys.argv[2])
NAVY = (18, 40, 74)
GOLD = (246, 185, 29)
WHITE = (255, 255, 255)

image = Image.open(frame).convert("RGB")
width, height = image.size

# darken the frame so the button reads
shade = Image.new("RGB", image.size, (7, 20, 43))
image = Image.blend(image, shade, 0.30)

overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)
cx = int(sys.argv[3]) if len(sys.argv) > 3 else width // 2
cy = int(sys.argv[4]) if len(sys.argv) > 4 else height // 2 - 20
radius = int(sys.argv[5]) if len(sys.argv) > 5 else 92
scale = radius / 92

# shadow of the button
shadow = Image.new("RGBA", image.size, (0, 0, 0, 0))
ImageDraw.Draw(shadow).ellipse((cx - radius, cy - radius + 10, cx + radius, cy + radius + 10), fill=(0, 0, 0, 150))
shadow = shadow.filter(ImageFilter.GaussianBlur(14))
overlay = Image.alpha_composite(overlay, shadow)
draw = ImageDraw.Draw(overlay)

# the button: a white disc with a navy outline and a navy triangle
draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=WHITE + (255,), outline=NAVY + (255,), width=8)
triangle = [(cx - 28 * scale, cy - 48 * scale), (cx - 28 * scale, cy + 48 * scale), (cx + 58 * scale, cy)]
draw.polygon(triangle, fill=NAVY + (255,))

# the label under the button
FONTS = (
    "/usr/share/fonts/truetype/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)
font = None
for candidate in FONTS:
    if Path(candidate).exists():
        font = ImageFont.truetype(candidate, int(46 * scale))
        break
if font is None:
    sys.exit("no bold font found, add one to FONTS in make_poster.py")
text = "Watch the video"
box = draw.textbbox((0, 0), text, font=font)
tw, th = box[2] - box[0], box[3] - box[1]
pad_x, pad_y = int(34 * scale), int(16 * scale)
x0, y0 = cx - tw // 2 - pad_x, cy + radius + 34
x1, y1 = cx + tw // 2 + pad_x, y0 + th + 2 * pad_y
draw.rounded_rectangle((x0, y0, x1, y1), radius=26, fill=GOLD + (255,), outline=NAVY + (255,), width=6)
draw.text((cx - tw // 2 - box[0], y0 + pad_y - box[1]), text, font=font, fill=NAVY + (255,))

result = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
result.save(out, optimize=True)
print(out, result.size, out.stat().st_size, "bytes")
