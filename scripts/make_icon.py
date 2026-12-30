"""Generate the application icon (ui/app_icon.ico) with Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw

SIZE = 512
OUT = Path(__file__).resolve().parent.parent / "ui" / "app_icon.ico"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    px = img.load()
    for y in range(SIZE):
        for x in range(SIZE):
            t = (x + y) / (2 * SIZE)
            r = int(122 * (1 - t) + 79 * t)
            g = int(92 * (1 - t) + 55 * t)
            b = int(196 * (1 - t) + 139 * t)
            px[x, y] = (r, g, b, 255)
    mask = Image.new("L", (SIZE, SIZE), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, SIZE - 1, SIZE - 1), radius=120, fill=255)
    img.putalpha(mask)
    d = ImageDraw.Draw(img)
    d.polygon([(256, 72), (448, 400), (364, 400), (256, 216), (148, 400), (64, 400)], fill=(255, 255, 255, 255))
    d.polygon([(178, 344), (334, 344), (304, 400), (208, 400)], fill=(255, 216, 228, 255))
    img.save(OUT, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print(f"Icon written: {OUT}")


if __name__ == "__main__":
    main()
