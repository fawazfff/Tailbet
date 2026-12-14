"""Cut the official BB Boy poses and props out of their flat white backgrounds.
Background = near-pure-white pixels, kept only where they form large regions (so white glove/shoe
highlights stay), plus the soft floor shadow turned into a transparent drop shadow."""
from PIL import Image, ImageFilter, ImageChops, ImageDraw
import numpy as np

def big_regions(mask, k=11, iters=40):
    """Morphological reconstruction: keep the parts of mask that survive an erosion of size k."""
    m = Image.fromarray(mask)
    seed = m.filter(ImageFilter.MinFilter(k))
    for _ in range(iters):
        seed = ImageChops.darker(seed.filter(ImageFilter.MaxFilter(3)), m)
    return np.asarray(seed) > 0

def cut(src, dst, pad=6):
    src_im = Image.open(src)
    if src_im.mode == "RGBA" and src_im.getpixel((0, 0))[3] == 0:          # already transparent
        bb = src_im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
        src_im.crop(bb).save(dst); return src_im.crop(bb).size
    rgb = np.asarray(src_im.convert("RGB")).astype(np.int16)
    H, W, _ = rgb.shape
    lo, hi = rgb.min(axis=2), rgb.max(axis=2)
    def flood(mask, seeds):
        m = Image.fromarray(mask.astype(np.uint8) * 255).copy()
        for x, y in seeds:
            if m.getpixel((x, y)) == 255:
                ImageDraw.floodfill(m, (x, y), 128)
        return np.asarray(m) == 128
    border = [(0, 0), (W-1, 0), (0, H-1), (W-1, H-1), (W//2, 0), (W//2, H-1), (0, H//2), (W-1, H//2)]
    # seeds also between the legs (that patch is closed off by the floor shadow)
    legs = [(W//2 + dx, int(H*f)) for dx in (-6, 0, 6) for f in (0.70, 0.76, 0.82)]
    bg = flood((lo >= 250) & (hi - lo <= 4), border + legs)
    alpha = np.where(bg, 0, 255).astype(np.float32)
    # The floor shadow and reflection under the shoes can't be separated from the white soles by colour,
    # so cut a clean line just below the soles; the renderer draws its own soft shadow.
    dark_rows = np.where(((lo < 60) & (np.arange(H)[:, None] > H * 0.7)).any(axis=1))[0]
    floor = int(dark_rows.max()) + 5
    band = slice(floor - 40, floor)
    cols = ((lo[floor - 70:floor] < 60).any(axis=0)).astype(np.uint8) * 255   # columns with black shoe parts
    cols = np.asarray(Image.fromarray(cols[None, :].repeat(3, 0)).filter(ImageFilter.MaxFilter(9)))[1] > 0
    light = lo[band] >= 200
    alpha[band][:, :][light & ~cols[None, :]] = 0     # floor sliver beside / between the shoes
    alpha[floor:, :] = 0
    shadow = np.zeros_like(bg)
    out = rgb.astype(np.uint8).copy()
    out[shadow] = 0
    a = Image.fromarray(alpha.astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.6))  # eat the white halo
    im = Image.fromarray(out, "RGB").convert("RGBA"); im.putalpha(a)
    bb = a.point(lambda v: 255 if v > 12 else 0).getbbox()
    im = im.crop((max(bb[0]-pad, 0), max(bb[1]-pad, 0), min(bb[2]+pad, W), min(bb[3]+pad, H)))
    im.save(dst); return im.size

if __name__ == "__main__":
    for k in range(1, 7):
        print(k, cut(f"assets/bbboy_pose{k}.png", f"assets/cut/pose{k}.png"))
    print("wallet", cut("assets/prop_wallet.webp", "assets/cut/wallet.png"))
    print("house", cut("assets/prop_glasshouse.webp", "assets/cut/glasshouse.png"))
