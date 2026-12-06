import math
from collections import deque
from algorithms.s1_framebuffer import *
from algorithms.s2_lines import bresenham_line, dda_line
from algorithms.s3_circle import midpoint_circle
from algorithms.s4_ellipse import midpoint_ellipse
from algorithms.s7_scanline_fill import fill_polygon
from algorithms.s8_transforms import *
from game.track import *
from game.car import draw_car
from game.hud import draw_hud
from game.minimap import build_minimap_layer, draw_minimap, MW, MH

class Input:
    def __init__(self, up=False, down=False, left=False, right=False):
        self.up, self.down, self.left, self.right = up, down, left, right

# Section 7: polygon shapes of the boost pad (orange base and yellow arrow), filled with convex polygon fill in render()
PAD_SHAPE_BASE = [(-12, -9), (12, -9), (12, 9), (-12, 9)]
PAD_SHAPE_ARROW = [(-8, -7), (0, -7), (6, 0), (0, 7), (-8, 7), (-2, 0)]
PAD_T = [0.9, -1.2, -2.6, -4.0]
OBSTACLES = [(0.35, 0.6, "oil"), (-0.5, 0.0, "bomb"), (-0.9, -0.55, "oil"),
             (-1.8, 0.35, "bomb"), (-2.0, -0.6, "bomb"), (-2.9, 0.5, "oil"),
             (-3.3, -0.4, "bomb"), (-3.8, 0.6, "bomb"), (0.6, -0.5, "bomb")]
# the three rivals now start on the same grid as the player, each in its own lane and
# slightly staggered behind the start line, so they race each other from the same place
RIVALS = [(math.pi / 2 + 0.42, -0.45, 145, PINK, WHITE),
          (math.pi / 2 + 0.56, 0.45, 120, BLUE, CYAN),
          (math.pi / 2 + 0.70, 0.45, 134, CYAN, BLACK)]
# the three lanes a rival is allowed to pick from when it wants to go round another car
LANES = (-0.45, 0.0, 0.45)

class Game:
    LAPS = 3
    MAXV, BOOSTV, OFFV = 170.0, 260.0, 50.0
    BOOST_TIME = 1.6
    SKID_LIFE = 3.0   # seconds until a skid mark has completely faded
    MIN_SEP = 26.0    # cars are ~27 px long: keep centres at least this far apart so they never merge

    def __init__(self, autopilot=False):
        self.world = build_world_layer()
        self.mini = build_minimap_layer()
        self.autopilot = autopilot
        self.ghost_on = self.map_on = True
        self.reset()

    def reset(self):
        self.x, self.y, self.heading, self.v = CX - 70, CY + MID[1], 0.0, 0.0
        self.boost_t = self.spin_t = self.shake_t = self.pad_cd = self.oil_cd = self.hit_cd = 0.0
        self.car_scale = 1.0
        self.clock = self.race_time = self.dist = 0.0
        self.laps_done = self.pads_hit = self.bombs_hit = 0
        self.half = self.finished = False
        self.skids = deque()
        self.obstacles = [dict(x=track_point(t, o)[0], y=track_point(t, o)[1], kind=k,
                               r=9 if k == "oil" else 6, alive=True) for t, o, k in OBSTACLES]
        # prog = how far each rival has driven, counted from the start line (negative = still behind it)
        self.final_pos = None
        self.rivals = [dict(t=t, lane=lane, w=spd / 200.0, body=body, cabin=cabin,
                            x=track_point(t, lane)[0], y=track_point(t, lane)[1],
                            h=track_heading(t, lane), prog=math.pi / 2 - t, done=False,
                            slow_t=0.0, spin_t=0.0, spin_ang=0.0,
                            tlane=lane, home=lane, lane_cd=0.0, hold_t=0.0)
                       for t, lane, spd, body, cabin in RIVALS]
        self.cam = (0, 0)
        self.update_cam()

    # 1st, 2nd, 3rd or 4th: how far every car has driven from the start line
    @property
    def pos(self):
        if self.final_pos:
            return self.final_pos
        ta = math.atan2((self.y - CY) / MID[1], (self.x - CX) / MID[0])
        mine = self.laps_done + ((math.pi / 2 - ta) % (2 * math.pi)) / (2 * math.pi)
        return 1 + sum(1 for r in self.rivals if r["prog"] / (2 * math.pi) > mine)

    @property
    def score(self):
        return max(0, int(self.dist / 10) + self.laps_done * 100 + self.pads_hit * 25
                   - self.bombs_hit * 50)

    def update_cam(self):
        self.cam = (min(max(self.x - W / 2, 0), WORLD_W - W),
                    min(max(self.y - H / 2, 0), WORLD_H - H))

    def impact(self, strength=1.0):
        self.shake_t = 0.5 * strength

    def autopilot_controls(self):
        ta = math.atan2((self.y - CY) / MID[1], (self.x - CX) / MID[0])
        tx, ty = track_point(ta - 0.2, 0.0)
        err = (math.atan2(ty - self.y, tx - self.x) - self.heading + math.pi) \
            % (2 * math.pi) - math.pi
        return 1.0, (1.0 if abs(err) > 0.9 and self.v > 60 else 0.0), \
            max(-1.0, min(1.0, err * 3.0))

    # Section 8: translation moves the car every frame along its heading (see translate(...) below)
    def update(self, dt, inp):
        self.clock += dt
        if not self.finished:
            self.race_time += dt
        thr, brk = (1.0 if inp.up else 0.0), (1.0 if inp.down else 0.0)
        steer = (1.0 if inp.right else 0.0) - (1.0 if inp.left else 0.0)
        if self.autopilot:
            thr, brk, steer = self.autopilot_controls()
        if self.finished:
            thr, brk, steer = 0.0, 0.5, 0.0
        road = on_road(self.x, self.y)
        for t in ("boost_t", "pad_cd", "oil_cd", "hit_cd", "shake_t"):
            setattr(self, t, max(0.0, getattr(self, t) - dt))
        skidding = False
        if self.spin_t > 0:
            self.spin_t -= dt
            self.heading += 7.0 * dt
            self.v *= (1 - 0.9 * dt)
            skidding = True
        else:
            boosting = self.boost_t > 0
            if thr:
                self.v += (300.0 if boosting else 140.0) * dt
            elif brk:
                self.v -= (220.0 if self.v > 0 else 70.0) * dt
                skidding = skidding or (self.v > 70 and brk > 0.9)
            else:
                self.v -= math.copysign(min(abs(self.v), 45.0 * dt), self.v)
            vmax = self.BOOSTV if boosting else self.MAXV
            if not road:
                vmax = min(vmax, self.OFFV)
            if self.v > vmax:
                self.v = max(vmax, self.v - 400.0 * dt)
            self.v = max(self.v, -40.0)
            self.heading += steer * 2.6 * min(1.0, abs(self.v) / 45.0) \
                * (1 if self.v >= 0 else -1) * dt
            if steer and self.v > 85:
                skidding = True
        px = self.x
        # Section 8: translation matrix, the car moves by speed*dt along its heading every frame
        self.x, self.y = apply(translate(math.cos(self.heading) * self.v * dt,
                                         math.sin(self.heading) * self.v * dt), (self.x, self.y))
        if self.v > 0:
            self.dist += self.v * dt
        cx, cy = min(max(self.x, 12), WORLD_W - 12), min(max(self.y, 12), WORLD_H - 12)
        if (cx, cy) != (self.x, self.y):
            self.x, self.y = cx, cy
            if abs(self.v) > 40 and self.hit_cd <= 0:
                self.impact(0.8)
                self.hit_cd = 0.5
            self.v *= 0.5
        if px > CX >= self.x and self.y < CY:
            self.half = True
        if px < CX <= self.x and self.y > CY and self.half and not self.finished:
            self.laps_done += 1
            self.half = False
            self.finished = self.laps_done >= self.LAPS
            if self.finished:
                self.final_pos = self.pos
        for t in PAD_T:
            bx, by = track_point(t, 0.0)
            if self.pad_cd <= 0 and math.hypot(self.x - bx, self.y - by) < 13:
                self.boost_t, self.pad_cd = self.BOOST_TIME, 0.8
                self.v = max(self.v, self.MAXV)
                self.pads_hit += 1
        target = 1.25 if self.boost_t > 0 else 1.0
        self.car_scale += (target - self.car_scale) * min(1.0, 8 * dt)
        for o in self.obstacles:
            if not o["alive"]:
                continue
            # the player
            if math.hypot(self.x - o["x"], self.y - o["y"]) < o["r"] + 6:
                if o["kind"] == "bomb":
                    o["alive"] = False
                    self.bombs_hit += 1
                    self.v *= 0.3
                    self.impact()
                elif self.oil_cd <= 0 and self.spin_t <= 0:
                    self.spin_t, self.oil_cd = 0.9, 1.6
            # the rivals: a bomb goes off and slows them down, oil makes them spin out for a moment
            for r in self.rivals:
                if o["alive"] and r["slow_t"] <= 0 and math.hypot(r["x"] - o["x"], r["y"] - o["y"]) < o["r"] + 6:
                    if o["kind"] == "bomb":
                        o["alive"] = False
                        r["slow_t"] = 1.2
                    else:
                        r["slow_t"], r["spin_t"] = 0.9, 0.9
        # where the player is, in lane and lap terms, so a rival can treat him like any other car
        pa = math.atan2((self.y - CY) / MID[1], (self.x - CX) / MID[0])
        p_lap = self.laps_done + ((math.pi / 2 - pa) % (2 * math.pi)) / (2 * math.pi)
        p_off = (math.hypot((self.x - CX) / MID[0], (self.y - CY) / MID[1]) - 1.0) * MID[0] / LANE
        for r in self.rivals:
            # a rival stuck behind another car pulls out into a free lane to go round it
            r["lane_cd"] = max(0.0, r["lane_cd"] - dt)
            r["hold_t"] = max(0.0, r["hold_t"] - dt)
            if not r["done"]:
                blocked = (any(o is not r and o["prog"] > r["prog"]
                              and math.hypot(o["x"] - r["x"], o["y"] - r["y"]) < 33
                              and abs(o["lane"] - r["lane"]) < 0.35
                              for o in self.rivals)
                           # the player counts as one more car to get past
                           or (p_lap > r["prog"] / (2 * math.pi)
                               and math.hypot(self.x - r["x"], self.y - r["y"]) < 33
                               and abs(p_off - r["lane"]) < 0.35))
                if blocked and r["lane_cd"] <= 0:
                    for cand in sorted(LANES, key=lambda L: abs(L - r["lane"])):
                        if abs(cand - r["lane"]) < 0.2:
                            continue
                        if any(abs(o["lane"] - cand) < 0.3 and abs(o["prog"] - r["prog"]) < 0.3
                               for o in self.rivals if o is not r):
                            continue
                        if abs(cand - p_off) < 0.35 and math.hypot(self.x - r["x"], self.y - r["y"]) < 90:
                            continue
                        r["tlane"], r["lane_cd"], r["hold_t"] = cand, 1.2, 2.6
                        break
                elif r["hold_t"] <= 0:
                    r["tlane"] = r["home"]
            r["lane"] += (r["tlane"] - r["lane"]) * min(1.0, 4.0 * dt)
            if not r["done"]:
                sp = 0.2 if r["slow_t"] > 0 else 1.0
                r["t"] -= r["w"] * dt * sp
                r["prog"] += r["w"] * dt * sp
                r["slow_t"] = max(0.0, r["slow_t"] - dt)
                if r["prog"] >= 2 * math.pi * self.LAPS:
                    r["done"] = True
            r["x"], r["y"] = track_point(r["t"], r["lane"])
            # oil makes a rival spin on the spot, then it straightens itself out again
            if r["spin_t"] > 0:
                r["spin_t"] -= dt
                r["spin_ang"] += 7.0 * dt
            else:
                r["spin_ang"] *= 0.85
            r["h"] = track_heading(r["t"], r["lane"]) + r["spin_ang"]
            dx, dy = self.x - r["x"], self.y - r["y"]
            dist = math.hypot(dx, dy)
            if dist < self.MIN_SEP:
                # push-out every frame: move the player along the line between the cars until they are MIN_SEP apart
                n = dist or 1.0
                if dist == 0:
                    dx, dy = 1.0, 0.0
                self.x, self.y = r["x"] + dx / n * self.MIN_SEP, r["y"] + dy / n * self.MIN_SEP
                if self.hit_cd <= 0:
                    self.v *= 0.5
                    self.impact(0.7)
                    self.hit_cd = 0.6
        # the race ends when the player finishes, or when all the rivals have finished and parked
        if not self.finished and all(r["done"] for r in self.rivals):
            self.finished = True
            self.final_pos = self.pos
        # rivals bump into each other: the one behind is shoved back and loses speed
        for i, a in enumerate(self.rivals):
            for b in self.rivals[i + 1:]:
                d = math.hypot(a["x"] - b["x"], a["y"] - b["y"])
                if 0 < d < self.MIN_SEP:
                    ahead, behind = (a, b) if a["prog"] > b["prog"] else (b, a)
                    nudge = (self.MIN_SEP - d) * 0.006
                    ahead["t"] -= nudge
                    ahead["prog"] += nudge
                    behind["t"] += nudge
                    behind["prog"] -= nudge
                    behind["slow_t"] = max(behind["slow_t"], 0.1)
                    for r in (ahead, behind):
                        r["x"], r["y"] = track_point(r["t"], r["lane"])
                        r["h"] = track_heading(r["t"], r["lane"]) + r["spin_ang"]
        if skidding and abs(self.v) > 20:
            # Section 8: rotation + translation place the two rear-wheel points where skid marks are added
            R = compose(translate(self.x, self.y), rotate(self.heading))
            self.skids.extend(apply(R, w) + (self.clock,) for w in ((-8, -5), (-8, 5)))
        # skid marks older than SKID_LIFE seconds are gone
        while self.skids and self.clock - self.skids[0][2] > self.SKID_LIFE:
            self.skids.popleft()
        self.update_cam()

    # render(): draws one frame, in order: world, skid marks, boost pads, obstacles, rivals, ghost, boost streaks, car, shake, HUD, mini-map
    def render(self, fb):
        # Section 1: camera = copy a 400x300 window of the pre-drawn world into the framebuffer
        fb.blit_rows(self.world, int(self.cam[0]), int(self.cam[1]))
        cam = self.cam
        view = translate(-cam[0], -cam[1])
        c, s = abs(math.cos(self.heading)), abs(math.sin(self.heading))
        # Section 4: midpoint ellipse (filled) draws each skid mark, view matrix moves it to screen
        # the mark fades over SKID_LIFE seconds: solid, then every other pixel, then every 4th pixel, then gone
        for sx, sy, born in self.skids:
            a, b = apply(view, (sx, sy))
            age = (self.clock - born) / self.SKID_LIFE
            if age < 0.35:
                col = SHADOW
            elif age < 0.7:
                col = lambda px, py: SHADOW if (px + py) & 1 else None
            else:
                col = lambda px, py: SHADOW if (px & 1) and (py & 1) else None
            midpoint_ellipse(fb, a, b, 2 if c > s else 1, 1 if c > s else 2, col, filled=True)
        # Section 8: scale factor pulses over time, so the boost pads grow and shrink
        pulse = 1.0 + 0.08 * math.sin(self.clock * 8)
        for t in PAD_T:
            bx, by = track_point(t, 0.0)
            # Section 8: translate + rotate + scale place each boost pad on the track
            M = compose(view, translate(bx, by), rotate(track_heading(t)), scale(pulse))
            # Section 7: convex polygon fill for the boost pad (orange base, yellow arrow)
            fill_polygon(fb, apply_all(M, PAD_SHAPE_BASE), ORANGE)
            fill_polygon(fb, apply_all(M, PAD_SHAPE_ARROW), YELLOW)
        for o in self.obstacles:
            if not o["alive"]:
                continue
            a, b = apply(view, (o["x"], o["y"]))
            # Section 3: midpoint circle draws the round obstacles; oil = purple filled disc with outline and shine
            if o["kind"] == "oil":
                midpoint_circle(fb, a, b, o["r"], OIL, filled=True)
                midpoint_circle(fb, a, b, o["r"], BLACK)
                midpoint_circle(fb, a - 3, b - 3, 2, BLUE, filled=True)
                continue
            # Section 3: bomb = black filled midpoint circle, red blinking ring, Bresenham fuse
            midpoint_circle(fb, a, b, o["r"], BLACK, filled=True)
            if int(self.clock * 4) % 2 == 0:
                midpoint_circle(fb, a, b, o["r"] + 2, RED)
            fb.put_pixel(int(a) - 2, int(b) - 2, LGRAY)
            # Section 2: Bresenham line for the bomb fuse
            bresenham_line(fb, a, b - o["r"], a + 3, b - o["r"] - 4, ORANGE)
            fb.put_pixel(int(a) + 3, int(b) - o["r"] - 5, YELLOW)
        # Section 7 (+3,4,8): rival cars use the same draw_car(): convex polygon filled polygons, circle wheels, ellipse shadow
        for r in self.rivals:
            draw_car(fb, r["x"], r["y"], r["h"], cam, r["body"], r["cabin"])
        # Section 8: shear amount for the car lean, strongest right after an impact
        lean = 0.35 * (self.shake_t / 0.5) * math.sin(self.shake_t * 45)
        # Section 8: ghost car = same car drawn with a reflection matrix across the vertical line x = CX, drawn as an outline only
        if self.ghost_on:
            draw_car(fb, self.x, self.y, self.heading, cam, WHITE, CYAN, self.car_scale,
                     pre=reflect_about_vertical_line(CX), ghost=True)
        # Section 2: DDA lines draw the speed streaks behind the car while boosting
        if self.boost_t > 0:
            back = compose(view, translate(self.x, self.y), rotate(self.heading))
            for off in (-5, -2, 2, 5):
                dda_line(fb, *apply(back, (-16, off)), *apply(back, (-30 - abs(off) * 3, off)),
                         LGRAY)
        # Section 8 (+3,4,7): the player car; scale_f grows to 1.25 on boost and shear_x leans it on impact
        draw_car(fb, self.x, self.y, self.heading, cam, RED, YELLOW, self.car_scale, shear_x=lean)
        # Section 8: shearing the whole frame (shear_framebuffer) makes the screen shake on impact
        if self.shake_t > 0:
            shear_framebuffer(fb, 0.16 * (self.shake_t / 0.5) * math.sin(self.shake_t * 40))
        draw_hud(fb, self)
        # Mini-map: same algorithms at scale 0.125, drawn in the top-right corner
        if self.map_on:
            draw_minimap(fb, self.mini, self, W - MW - 4, 4)
