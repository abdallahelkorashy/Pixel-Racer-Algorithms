import os, subprocess, sys
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame
from algorithms.s1_framebuffer import PALETTE, W, H, Framebuffer
from game.game import Game, Input

SCALE, secs = 2, float(sys.argv[1]) if len(sys.argv) > 1 else 30
pygame.init()
pygame.display.set_mode((W * SCALE, H * SCALE))
g, fb = Game(autopilot=True), Framebuffer(W, H)
surf = pygame.image.frombuffer(fb.data, (W, H), "P")
surf.set_palette(PALETTE)
frame = pygame.Surface((W, H)).convert()  # convert() once, outside the loop
os.makedirs("shots", exist_ok=True)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                       "-s", "%dx%d" % (W * SCALE, H * SCALE), "-r", "30", "-i", "-",
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "demo.mp4"], stdin=subprocess.PIPE)
done = set()
for i in range(int(secs * 30)):
    g.update(1 / 30, Input())
    g.render(fb)
    frame.blit(surf, (0, 0))
    big = pygame.transform.scale(frame, (W * SCALE, H * SCALE))
    ff.stdin.write(pygame.image.tostring(big, "RGB"))
    for name, cond in (("boost", g.boost_t > 1.0), ("impact", g.shake_t > 0.35),
                       ("oil_spin", g.spin_t > 0.5), ("late", i == int(secs * 30) - 40)):
        if cond and name not in done and g.clock > 3.1:
            done.add(name)
            pygame.image.save(big, "shots/%s.png" % name)
ff.stdin.close(); ff.wait()
print("laps", g.laps_done, "score", g.score, "shots", sorted(done))
