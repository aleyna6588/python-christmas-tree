import math
import random
import sys
import time

# Animated ASCII Christmas tree for the terminal. Only the standard library, no pygame.
# Run it, press Ctrl+C to stop.

W, H = 64, 30
random.seed(7)

RED, GRN, YEL, BLU, MAG, CYN, WHT, BRN, DIM = (
    "\033[91m", "\033[92m", "\033[93m", "\033[94m", "\033[95m", "\033[96m", "\033[97m", "\033[33m", "\033[90m")
RESET = "\033[0m"
LIGHTS = [RED, YEL, BLU, MAG, CYN]

SLEIGH = [
    r"     .-.     ",
    r"    (o o)    ",
    r"  ,--\=/--,  ",
    r" /___|#|___\ ",
    r" \_________/~",
]
DEER = [
    [r" \|/ ", r" ,^o>@", r"<==#/ ", r"  /|  "],
    [r" \|/ ", r" ,^o>@", r"<==#/ ", r"  |\  "],
]

# tree shape: row -> half width
TREE_TOP = 5
TREE_ROWS = 16
CX = W // 2
bulbs = []
for r in range(TREE_ROWS):
    half = 1 + r * 1.5 if r < TREE_ROWS else 0
    for dx in range(-int(half), int(half) + 1):
        if random.random() < 0.13 and abs(dx) < half:
            bulbs.append((TREE_TOP + r, CX + dx, random.choice(LIGHTS), random.random() * 6.28))

snow = [[random.uniform(0, W), random.uniform(0, H), random.uniform(4, 9)] for _ in range(50)]


def put(g, y, x, ch, col):
    if 0 <= y < H and 0 <= x < W:
        g[y][x] = (ch, col)


def sprite(g, art, y0, x0, col, nose=False):
    for r, line in enumerate(art):
        for c, ch in enumerate(line):
            if ch == "@":
                if nose:
                    put(g, y0 + r, x0 + c, "@", RED)
            elif ch != " ":
                put(g, y0 + r, x0 + c, ch, col)


def frame(t, dt):
    g = [[(" ", "")] * W for _ in range(H)]

    # stars
    for i in range(18):
        sx, sy = (i * 37) % W, (i * 11) % 9
        put(g, sy, sx, "+" if math.sin(t * 2 + i) > 0.7 else ".", DIM)

    # ground
    for x in range(W):
        put(g, H - 1, x, "=" if x % 2 else "-", WHT)

    # star on top
    put(g, TREE_TOP - 2, CX, "*", YEL if int(t * 3) % 2 else WHT)
    put(g, TREE_TOP - 1, CX, "^", YEL)
    for dx in (-2, 2):
        put(g, TREE_TOP - 2, CX + dx, "-", YEL)

    # foliage
    for r in range(TREE_ROWS):
        half = int(1 + r * 1.5)
        for dx in range(-half, half + 1):
            edge = abs(dx) == half
            ch = "/" if (edge and dx < 0) else "\\" if edge else random.Random(r * 99 + dx).choice("*#&%")
            put(g, TREE_TOP + r, CX + dx, ch, GRN)

    # trunk
    for r in range(3):
        for dx in (-1, 0, 1):
            put(g, TREE_TOP + TREE_ROWS + r, CX + dx, "#", BRN)

    # gifts
    for x0, col in ((CX - 9, RED), (CX + 6, BLU), (CX - 5, MAG)):
        for r in range(2):
            for c in range(4):
                put(g, H - 3 + r, x0 + c, "[" if c == 0 else "]" if c == 3 else "=" if r == 0 else "_", col)

    # twinkling lights
    for y, x, col, ph in bulbs:
        v = math.sin(t * 3 + ph)
        put(g, y, x, "O" if v > 0.5 else "o" if v > -0.3 else ".", col)

    # sleigh and reindeer flying across
    u = (t % 14) / 14
    x = int(-45 + u * (W + 55))
    y = 2 + int(1.5 * math.sin(u * 9))
    for i in range(8):
        put(g, y + 2, x - 2 - 2 * i, "*" if i % 3 == 0 else ".", YEL)
    sprite(g, SLEIGH, y, x, RED)
    for i in range(3):
        dx = x + 14 + 7 * i
        for gx in range(dx - 2, dx + 1):
            put(g, y + 2, gx, "=", YEL)
        sprite(g, DEER[int(t * 4 + i) % 2], y + int(round(math.sin(t * 3 + i))), dx, BRN, nose=(i == 2))

    # snow
    for s in snow:
        s[1] += s[2] * dt
        s[0] += math.sin(t + s[2]) * 2 * dt
        if s[1] >= H - 1:
            s[0], s[1] = random.uniform(0, W), 0
        xi, yi = int(s[0]) % W, int(s[1])
        if g[yi][xi][0] == " ":
            put(g, yi, xi, "*" if s[2] > 7 else ".", WHT)

    out = []
    for row in g:
        line, last = [], ""
        for ch, col in row:
            if col != last:
                line.append(col or RESET)
                last = col
            line.append(ch)
        out.append("".join(line) + RESET)
    return "\n".join(out)


def main():
    sys.stdout.write("\033[2J\033[?25l")     # clear screen, hide cursor
    t0 = last = time.time()
    try:
        while True:
            now = time.time()
            sys.stdout.write("\033[H" + frame(now - t0, now - last))
            sys.stdout.write(f"\n{YEL}   MERRY CHRISTMAS 2026{RESET}   {DIM}Ctrl+C to quit{RESET}\033[K")
            sys.stdout.flush()
            last = now
            time.sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[?25h\033[0m\n")   # show cursor again


if __name__ == "__main__":
    main()