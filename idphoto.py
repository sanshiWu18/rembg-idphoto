import argparse
import sys
from pathlib import Path

from PIL import Image
from rembg import remove, new_session

COLORS = {"blue": (67, 142, 219), "red": (255, 0, 0), "white": (255, 255, 255)}
SIZES = {"1": (295, 413), "2": (413, 579)}
PAPER = (1500, 1050)
GAP = 30
MARGIN = 40
EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def crop_idphoto(cutout, color, size):
    tw, th = SIZES[size]
    alpha = cutout.getchannel("A").point(lambda p: 255 if p > 10 else 0)
    bbox = alpha.getbbox()
    if bbox is None:
        raise ValueError("未检测到前景主体")
    x0, y0, x1, y1 = bbox
    bw, bh = x1 - x0, y1 - y0
    ch = int(bh * 1.35)
    cw = int(ch * tw / th)
    if cw < bw * 1.15:
        cw = int(bw * 1.15)
        ch = int(cw * th / tw)
    cx = (x0 + x1) // 2
    left = cx - cw // 2
    top = y0 - int(ch * 0.12)
    base = Image.new("RGBA", cutout.size, color + (255,))
    base.alpha_composite(cutout)
    base = base.convert("RGB")
    canvas = Image.new("RGB", (cw, ch), color)
    box = (max(left, 0), max(top, 0), min(left + cw, base.width), min(top + ch, base.height))
    canvas.paste(base.crop(box), (box[0] - left, box[1] - top))
    return canvas.resize((tw, th), Image.LANCZOS)


def make_sheet(photo):
    pw, ph = photo.size
    cols = (PAPER[0] - 2 * MARGIN + GAP) // (pw + GAP)
    rows = (PAPER[1] - 2 * MARGIN + GAP) // (ph + GAP)
    if cols == 0 or rows == 0:
        return None
    sheet = Image.new("RGB", PAPER, (255, 255, 255))
    total_w = cols * pw + (cols - 1) * GAP
    total_h = rows * ph + (rows - 1) * GAP
    ox = (PAPER[0] - total_w) // 2
    oy = (PAPER[1] - total_h) // 2
    for r in range(rows):
        for c in range(cols):
            sheet.paste(photo, (ox + c * (pw + GAP), oy + r * (ph + GAP)))
    return sheet


def process_file(path, outdir, session, colors, size, sheet):
    img = Image.open(path).convert("RGB")
    cutout = remove(img, session=session)
    cutout.save(outdir / f"{path.stem}_cutout.png")
    for name in colors:
        photo = crop_idphoto(cutout, COLORS[name], size)
        out = outdir / f"{path.stem}_{size}inch_{name}.png"
        photo.save(out)
        print(f"已生成 {out}")
        if sheet:
            s = make_sheet(photo)
            if s is not None:
                out2 = outdir / f"{path.stem}_{size}inch_{name}_sheet.png"
                s.save(out2)
                print(f"已生成 {out2}")


def main():
    parser = argparse.ArgumentParser(description="基于rembg的证件照智能处理系统")
    parser.add_argument("input", help="输入图片路径或文件夹")
    parser.add_argument("--color", default="blue", help="底色 blue/red/white/all，可用逗号分隔多个")
    parser.add_argument("--size", default="1", choices=["1", "2"], help="1=一寸 2=二寸")
    parser.add_argument("--model", default="u2net", help="分割模型，如 u2net、u2netp、u2net_human_seg")
    parser.add_argument("--sheet", action="store_true", help="生成5寸相纸排版打印图")
    parser.add_argument("--out", default="output", help="输出文件夹")
    args = parser.parse_args()
    colors = list(COLORS) if args.color == "all" else [c.strip() for c in args.color.split(",")]
    for c in colors:
        if c not in COLORS:
            sys.exit(f"不支持的颜色: {c}")
    src = Path(args.input)
    if not src.exists():
        sys.exit(f"输入不存在: {src}")
    files = [src] if src.is_file() else sorted(p for p in src.iterdir() if p.suffix.lower() in EXTS)
    if not files:
        sys.exit("未找到可处理的图片")
    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    session = new_session(args.model)
    for f in files:
        print(f"处理 {f.name} ...")
        process_file(f, outdir, session, colors, args.size, args.sheet)
    print(f"全部完成，共 {len(files)} 张，结果保存在 {outdir.resolve()}")


if __name__ == "__main__":
    main()