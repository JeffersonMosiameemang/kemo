from __future__ import annotations

import math
import random
import struct
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
random.seed(7)


def blend(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def put(pixels: list[tuple[int, int, int]], w: int, h: int, x: int, y: int, color: tuple[int, int, int], alpha: float = 1) -> None:
    if x < 0 or y < 0 or x >= w or y >= h:
        return
    old = pixels[y * w + x]
    pixels[y * w + x] = tuple(int(old[i] * (1 - alpha) + color[i] * alpha) for i in range(3))


def rect(pixels: list[tuple[int, int, int]], w: int, h: int, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int], alpha: float = 1) -> None:
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            put(pixels, w, h, x, y, color, alpha)


def line(pixels: list[tuple[int, int, int]], w: int, h: int, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int], alpha: float = 1, thickness: int = 3) -> None:
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    radius = max(1, thickness // 2)
    for i in range(steps + 1):
        t = i / steps
        x = round(x0 + (x1 - x0) * t)
        y = round(y0 + (y1 - y0) * t)
        rect(pixels, w, h, x - radius, y - radius, x + radius + 1, y + radius + 1, color, alpha)


def heart(pixels: list[tuple[int, int, int]], w: int, h: int, cx: int, cy: int, size: int, color: tuple[int, int, int], alpha: float = 1) -> None:
    half = size // 2
    for yy in range(-half, half + 1):
        for xx in range(-half, half + 1):
            x = xx / (size * 0.48)
            y = -yy / (size * 0.48)
            if (x * x + y * y - 1) ** 3 - x * x * y**3 <= 0:
                put(pixels, w, h, cx + xx, cy + yy, color, alpha)


def diamond(pixels: list[tuple[int, int, int]], w: int, h: int, cx: int, cy: int, size: int, color: tuple[int, int, int], alpha: float = 1) -> None:
    for yy in range(-size, size + 1):
        span = size - abs(yy)
        for xx in range(-span, span + 1):
            put(pixels, w, h, cx + xx, cy + yy, color, alpha)


def write_png(path: Path, w: int, h: int, pixels: list[tuple[int, int, int]]) -> None:
    raw = b"".join(
        bytes([0]) + b"".join(bytes(pixels[y * w + x]) for x in range(w))
        for y in range(h)
    )

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack("!I", len(data)) + kind + data + struct.pack("!I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    path.write_bytes(png)


def background(w: int, h: int, stops: list[tuple[int, int, int]]) -> list[tuple[int, int, int]]:
    pixels = []
    for y in range(h):
        for x in range(w):
            t = (x / max(1, w - 1) * 0.55) + (y / max(1, h - 1) * 0.45)
            color = blend(stops[0], stops[1], t * 2) if t < 0.5 else blend(stops[1], stops[2], (t - 0.5) * 2)
            texture = int(8 * math.sin((x + y) / 31) + 5 * math.sin(x / 17))
            pixels.append(tuple(max(0, min(255, c + texture)) for c in color))
    return pixels


def draw_photo(pixels: list[tuple[int, int, int]], w: int, h: int, x: int, y: int, pw: int, ph: int, accent: tuple[int, int, int]) -> None:
    rect(pixels, w, h, x + 12, y + 16, x + pw + 12, y + ph + 16, (92, 62, 78), 0.18)
    rect(pixels, w, h, x, y, x + pw, y + ph, (255, 252, 250), 0.94)
    rect(pixels, w, h, x + 18, y + 18, x + pw - 18, y + ph - 58, accent, 0.82)
    line(pixels, w, h, x + 22, y + ph - 44, x + pw - 28, y + ph - 44, (239, 216, 223), 1, 2)
    heart(pixels, w, h, x + pw - 54, y + 52, 42, (255, 255, 255), 0.82)
    diamond(pixels, w, h, x + 48, y + 48, 16, (255, 255, 255), 0.7)


def make_cover() -> None:
    w, h = 1600, 1100
    pixels = background(w, h, [(255, 220, 230), (235, 252, 242), (255, 207, 191)])
    for offset in range(-h, w, 130):
        line(pixels, w, h, offset, h, offset + h, 0, (255, 255, 255), 0.18, 12)
    for offset in range(-h, w, 210):
        line(pixels, w, h, offset, 0, offset + h, h, (243, 184, 79), 0.16, 8)

    draw_photo(pixels, w, h, 150, 150, 430, 540, (245, 93, 143))
    draw_photo(pixels, w, h, 690, 108, 470, 500, (22, 107, 112))
    draw_photo(pixels, w, h, 360, 675, 450, 330, (255, 134, 101))
    draw_photo(pixels, w, h, 980, 640, 390, 350, (182, 155, 241))

    for cx, cy, size, color in [
        (1250, 210, 96, (245, 93, 143)),
        (1320, 330, 54, (255, 134, 101)),
        (245, 820, 68, (22, 107, 112)),
        (900, 840, 46, (243, 184, 79)),
        (1125, 520, 38, (245, 93, 143)),
    ]:
        heart(pixels, w, h, cx, cy, size, color, 0.72)

    write_png(ASSETS / "cover.png", w, h, pixels)


def make_placeholder(index: int, stops: list[tuple[int, int, int]], accent: tuple[int, int, int]) -> None:
    w, h = 900, 760
    pixels = background(w, h, stops)
    rect(pixels, w, h, 56, 52, w - 56, h - 52, (255, 255, 255), 0.42)
    rect(pixels, w, h, 96, 92, w - 96, h - 138, accent, 0.58)

    for y in range(140, h - 180, 54):
        line(pixels, w, h, 128, y, w - 138, y + random.randint(-18, 18), (255, 255, 255), 0.22, 5)

    for _ in range(9):
        heart(
            pixels,
            w,
            h,
            random.randint(145, w - 145),
            random.randint(135, h - 210),
            random.randint(28, 64),
            random.choice([(245, 93, 143), (255, 134, 101), (22, 107, 112), (243, 184, 79)]),
            0.52,
        )

    diamond(pixels, w, h, 150, h - 102, 18, (182, 155, 241), 0.78)
    diamond(pixels, w, h, w - 150, h - 102, 18, (157, 223, 199), 0.78)
    write_png(ASSETS / f"memory-placeholder-{index}.png", w, h, pixels)


if __name__ == "__main__":
    make_cover()
    make_placeholder(1, [(255, 218, 229), (255, 245, 248), (157, 223, 199)], (245, 93, 143))
    make_placeholder(2, [(231, 255, 247), (255, 243, 219), (255, 214, 205)], (22, 107, 112))
    make_placeholder(3, [(251, 225, 255), (255, 245, 248), (243, 184, 79)], (182, 155, 241))
    make_placeholder(4, [(255, 234, 216), (233, 255, 246), (255, 215, 229)], (255, 134, 101))
    print("Generated cover and memory placeholder PNGs in assets/")
