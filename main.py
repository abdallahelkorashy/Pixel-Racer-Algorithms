import sys
import pygame
from algorithms.s1_framebuffer import PALETTE, W, H, Framebuffer
from game.game import Game, Input

SCALE = 2

def main():
    pygame.init()
    pygame.display.set_caption("Pixel Racer")
    screen = pygame.display.set_mode((W * SCALE, H * SCALE))
    clock = pygame.time.Clock()
    print("Building track...")
    game = Game(autopilot="--autopilot" in sys.argv)
    # Section 1: the one 400x300 framebuffer; pygame only displays it, scaled 2x
    fb = Framebuffer(W, H)
    surf = pygame.image.frombuffer(fb.data, (W, H), "P")
    surf.set_palette(PALETTE)
    # convert() once, before the loop: a display-format frame we copy the 8-bit framebuffer into
    frame = pygame.Surface((W, H)).convert()
    big = pygame.Surface((W * SCALE, H * SCALE)).convert()
    running = True
    while running:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_g:
                    game.ghost_on = not game.ghost_on
                elif e.key == pygame.K_m:
                    game.map_on = not game.map_on
                elif e.key == pygame.K_r:
                    game.reset()
        k = pygame.key.get_pressed()
        game.update(dt, Input(k[pygame.K_UP] or k[pygame.K_w], k[pygame.K_DOWN] or k[pygame.K_s],
                              k[pygame.K_LEFT] or k[pygame.K_a], k[pygame.K_RIGHT] or k[pygame.K_d]))
        # All drawing happens in game.render(fb), which uses only our algorithms through put_pixel
        game.render(fb)
        frame.blit(surf, (0, 0))
        pygame.transform.scale(frame, (W * SCALE, H * SCALE), big)
        screen.blit(big, (0, 0))
        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()
