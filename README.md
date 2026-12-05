# Pixel Racer (documented version)

This is the same game as Pixel-Racer, with every course algorithm labelled in the code and in the table below.

A top-down racing game where **every pixel is drawn by our own course algorithms** through one function, `put_pixel()`.
Pygame is used only for: the window, the frame clock, the keyboard, and showing the finished 400x300 buffer scaled 2x.
It never draws a line, circle, polygon or text.

## Screenshots

![Boost and speed](assets/boost.png)

![Impact with rivals](assets/impact.png)

![Finish screen after 3 laps](assets/finish.png)

## Demo video

[Watch the demo (autopilot run, full 3 laps, 34 s)](assets/demo.mp4). Download it from the `assets` folder if it does not play inline.

## Run (Windows)

1. Install Python 3.9+ from python.org (tick "Add Python to PATH").
2. Open cmd in this folder and run:

```
pip install pygame
python main.py
```

(or just double-click `run.bat`). Add `--autopilot` to watch the car drive itself: `python main.py --autopilot`.

## Controls

| Key | Action |
| --- | --- |
| Up / W | Accelerate |
| Down / S | Brake / reverse |
| Left / Right (A / D) | Steer |
| G | Ghost car on/off |
| M | Mini-map on/off |
| R | Restart |
| Esc | Quit |

Goal: finish 3 laps. Drive over the yellow **boost pads**, avoid **bombs** (slow you down, -50 score) and **oil** (spins you out). Grass slows you down. Hitting rivals or walls shakes the screen.

## Course sections on screen (explain-it-out-loud table)

| Section | Algorithm function(s) | What appears on screen |
| --- | --- | --- |
| 1. Pixel grid | `put_pixel` (`Framebuffer.put_pixel`) | The whole 400x300 pixel framebuffer and the 16-colour retro palette. Every other algorithm ends up calling `put_pixel`. |
| 2. Line drawing | `dda_line`, `bresenham_line` | Track borders (outer wall), dashed centre line, start/finish checkered line, speedometer needle (Bresenham) and its tail (DDA). Also tick marks, bomb fuses, boost bar frame, boost speed streaks (DDA), the ghost car's outline (Bresenham lines along its body and cabin edges) and mini-map border. |
| 3. Midpoint circle | `midpoint_circle` | Wheels and tyres, round obstacles (oil slicks and bombs), the speedometer dial and its tick marks (placed around the dial), bushes, mini-map dots. |
| 4. Midpoint ellipse | `midpoint_ellipse` | The car's shadow, the oval track corners (the road edges are ellipses), skid marks, and the pond in the middle. |
| 7. Convex polygon fill | `fill_polygon` (scan-line style) | The car body polygon (plus cabin, stripe, spoiler) and the rival cars, the grass, road and ground fills, boost pads, boost bar, mini-map ground and road. |
| 8. Transformations | `translate`, `rotate`, `scale`, `shear`, `reflect_about_vertical_line`, `compose`, `apply_all`, `shear_framebuffer` | Rotation of the car around its centre, translation every frame (the car moves along its heading), scaling (car grows on boost, boost pads pulse, the mini-map), reflection for the ghost car (the path mirrored across the vertical line x = CX), shearing for the car lean and the screen shake when you hit something. |

Note on Section 7: every shape filled with `fill_polygon` is convex (rectangles, the car hexagons, ellipse outlines used as polygons) except the small yellow chevron arrow on the boost pads. That arrow has a notch on its left side, but each scan line still crosses it exactly twice, so the same smaller-x-to-larger-x fill gives the right result. The file is still called `s7_scanline_fill.py` because the file names are kept from the first version.

The **mini-map** (top-right corner, toggle with M) runs the same algorithms at **scale 0.125** (80x60 pixels): the world is scaled by a 0.125 scaling matrix, then drawn with `fill_polygon`, `bresenham_line`, `dda_line` and `midpoint_circle`.

### How to explain each section in 20 seconds

- **Section 1:** "The screen is an array of 400x300 colour numbers. `put_pixel(x, y, colour)` is the only way anything is drawn."
- **Section 2:** "DDA steps along the longer axis adding a float increment. Bresenham does the same with integer error only. I use them for the track lines, the finish line and the needle."
- **Section 3:** "The midpoint circle computes one eighth of the circle and mirrors it 8 ways. I use it for the wheels, bombs, oil and the speedometer dial."
- **Section 4:** "The midpoint ellipse has two regions, one where the curve is flatter and one where it is steeper. I use it for the oval track, the shadow and the skid marks."
- **Section 7:** "For each scan line, a convex polygon is crossed exactly twice, so I fill from the smaller x to the larger x. I use it for the car body, rivals, grass, road and boost pads."
- **Section 8:** "Each transform is a 3x3 matrix, and `compose` multiplies them. Rotation turns the car, translation moves it, scaling grows it on boost, reflection makes the ghost car, shearing leans it and shakes the screen."

Every algorithm call in the code has a comment starting with `# Section N:` so you can search for it (for example search `Section 4`).

## Code layout

```
main.py                       window, loop, keyboard
algorithms/  s1..s8           the course algorithms (nothing else draws)
game/track.py                 track geometry and the static world layer
game/car.py                   car polygons + matrix placement
game/game.py                  physics, laps, obstacles, render order
game/hud.py, minimap.py, font.py   HUD, mini-map, 3x5 pixel font
record_demo.py                optional: renders demo.mp4 (needs ffmpeg)
```

Note: the static track is drawn once into a bigger buffer with our algorithms, and the camera copies a 400x300 window of it each frame (a plain memory copy of pixels our algorithms already produced).

## بالعربي
كل حاجة في اللعبة بتترسم من `put_pixel()` بس عن طريق الخوارزميات بتاعة الكورس. الجدول فوق بيقول كل خوارزمية متستخدمة فين على الشاشة وفي أنهي ملف. للتشغيل: `pip install pygame` وبعدين `python main.py`.
