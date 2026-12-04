import base64
import io
import sys
from PIL import Image


def wrap(src, dst, jpeg):
    im = Image.open(src).convert("RGB")
    buf = io.BytesIO()
    if jpeg:
        im.save(buf, "JPEG", quality=92, subsampling=0)
        mime = "image/jpeg"
    else:
        im.save(buf, "PNG", optimize=True)
        mime = "image/png"
    data = base64.b64encode(buf.getvalue()).decode()
    w, h = im.size
    with open(dst, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><image width="{w}" height="{h}" href="data:{mime};base64,{data}"/></svg>\n')


if __name__ == "__main__":
    jpeg = sys.argv[1] == "jpeg"
    for src in sys.argv[2:]:
        wrap(src, src[:-4] + ".svg", jpeg)
