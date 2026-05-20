import random
import sys

import pygame

WIDTH = 900
HEIGHT = 480
GROUND_Y = 380
PLAYER_SIZE = 12
PLAYER_X = 110

GRAVITY = 0.6
JUMP_VELOCITY = -11.5

BG_TOP = (16, 18, 34)
BG_BOTTOM = (6, 6, 14)
PANEL_BG = (26, 28, 44)
PANEL_BORDER = (70, 72, 105)
TEXT_PRIMARY = (240, 242, 250)
TEXT_DIM = (150, 154, 180)
TEXT_ACCENT = (140, 180, 250)
GROUND_LIGHT = (55, 60, 88)
GROUND_DARK = (35, 38, 60)
OBSTACLE_FILL = (95, 105, 145)
OBSTACLE_HIGHLIGHT = (135, 145, 180)
OBSTACLE_SHADOW = (55, 60, 90)
GLOW = (90, 140, 240)

BASE_SPEED = 5.0
SPEED_RAMP = 0.30
MAX_SPEED = 12.0

OBSTACLE_MIN_GAP = 260
OBSTACLE_MAX_GAP = 480

POINTS_PER_FRAME = 0.5
POINTS_PER_LEVEL = 200
MAX_LEVEL = 10


def lerp_color(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def player_color(level):
    t = min(1.0, (level - 1) / (MAX_LEVEL - 1))
    return lerp_color((18, 18, 28), (250, 250, 255), t)


def draw_background(surface):
    for y in range(HEIGHT):
        t = y / max(1, HEIGHT - 1)
        r = int(BG_TOP[0] * (1 - t) + BG_BOTTOM[0] * t)
        g = int(BG_TOP[1] * (1 - t) + BG_BOTTOM[1] * t)
        b = int(BG_TOP[2] * (1 - t) + BG_BOTTOM[2] * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def make_stars():
    return [
        {
            "x": random.uniform(0, WIDTH),
            "y": random.uniform(20, GROUND_Y - 60),
            "speed": random.uniform(0.15, 0.6),
            "size": random.choice([1, 1, 1, 2]),
            "tone": random.randint(140, 220),
        }
        for _ in range(60)
    ]


def update_stars(stars, dx):
    for st in stars:
        st["x"] -= st["speed"] * dx
        if st["x"] < -2:
            st["x"] = WIDTH + 2
            st["y"] = random.uniform(20, GROUND_Y - 60)


def draw_stars(surface, stars):
    for st in stars:
        c = (st["tone"], st["tone"] + 5, st["tone"] + 20)
        pygame.draw.rect(surface, c, (int(st["x"]), int(st["y"]),
                                      st["size"], st["size"]))


def draw_ground(surface, offset):
    pygame.draw.line(surface, GROUND_LIGHT,
                     (0, GROUND_Y), (WIDTH, GROUND_Y), 2)
    dash_w = 28
    gap = 18
    total = dash_w + gap
    start_x = -(offset % total)
    y = GROUND_Y + 10
    while start_x < WIDTH:
        pygame.draw.line(surface, GROUND_DARK,
                         (start_x, y), (start_x + dash_w, y), 2)
        start_x += total
    y2 = GROUND_Y + 24
    start_x = -((offset * 0.6) % total)
    while start_x < WIDTH:
        pygame.draw.line(surface, (28, 30, 48),
                         (start_x, y2), (start_x + dash_w, y2), 1)
        start_x += total


def new_obstacle(x):
    t = random.random()
    if t < 0.55:
        w = random.choice([16, 20, 22])
        h = random.choice([22, 28, 34])
    elif t < 0.85:
        w = 18
        h = random.choice([46, 56, 64])
    else:
        w = random.choice([36, 50])
        h = 24
    return pygame.Rect(int(x), GROUND_Y - h, w, h)


def draw_obstacle(surface, rect):
    pygame.draw.rect(surface, OBSTACLE_FILL, rect)
    pygame.draw.rect(surface, OBSTACLE_HIGHLIGHT,
                     (rect.x + 2, rect.y + 2, rect.width - 4, 3))
    pygame.draw.rect(surface, OBSTACLE_SHADOW,
                     (rect.x, rect.bottom - 3, rect.width, 3))
    pygame.draw.rect(surface, (60, 70, 100), rect, 1)


def draw_player(surface, x, y, level):
    color = player_color(level)
    glow_size = 22
    surf_w = glow_size * 2 + PLAYER_SIZE
    gs = pygame.Surface((surf_w, surf_w), pygame.SRCALPHA)
    cx = surf_w // 2
    cy = surf_w // 2
    for r in range(glow_size, 4, -2):
        alpha = int(45 * (1 - r / glow_size))
        pygame.draw.circle(gs, (*GLOW, alpha), (cx, cy), r)
    surface.blit(gs, (x + PLAYER_SIZE // 2 - cx, y + PLAYER_SIZE // 2 - cy))
    pygame.draw.rect(surface, color, (x, y, PLAYER_SIZE, PLAYER_SIZE))


def load_fonts():
    candidates = ["menlo", "consolas", "couriernew", "monospace"]
    mono = None
    for name in candidates:
        path = pygame.font.match_font(name)
        if path:
            mono = path
            break
    return {
        "title": pygame.font.Font(mono, 38) if mono else pygame.font.SysFont(None, 42),
        "big": pygame.font.Font(mono, 22) if mono else pygame.font.SysFont(None, 26),
        "small": pygame.font.Font(mono, 13) if mono else pygame.font.SysFont(None, 16),
    }


def draw_hud(surface, fonts, state):
    score_label = fonts["small"].render("SCORE", True, TEXT_DIM)
    score_value = fonts["big"].render(f"{int(state['score']):06d}",
                                      True, TEXT_PRIMARY)
    surface.blit(score_label, (24, 18))
    surface.blit(score_value, (24, 34))

    hi_label = fonts["small"].render("HI", True, TEXT_DIM)
    hi_value = fonts["big"].render(f"{int(state['high_score']):06d}",
                                   True, TEXT_ACCENT)
    surface.blit(hi_label, (WIDTH - hi_value.get_width() - 24, 18))
    surface.blit(hi_value, (WIDTH - hi_value.get_width() - 24, 34))

    lvl_label = fonts["small"].render("LEVEL", True, TEXT_DIM)
    lvl_value = fonts["big"].render(f"{state['level']}/{MAX_LEVEL}",
                                    True, TEXT_PRIMARY)
    lvl_x = WIDTH // 2 - (lvl_value.get_width() + 30) // 2
    surface.blit(lvl_label, (lvl_x, 18))
    surface.blit(lvl_value, (lvl_x, 34))

    color = player_color(state["level"])
    sx = lvl_x + lvl_value.get_width() + 12
    sy = 38
    pygame.draw.rect(surface, color, (sx, sy, 18, 18), border_radius=3)
    pygame.draw.rect(surface, PANEL_BORDER, (sx, sy, 18, 18), 1, border_radius=3)


def draw_centered_overlay(surface, fonts, title, sub):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    surface.blit(overlay, (0, 0))
    big = fonts["title"].render(title, True, TEXT_PRIMARY)
    glow = fonts["title"].render(title, True, GLOW)
    rect = big.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 22))
    surface.blit(glow, (rect.x + 2, rect.y + 2))
    surface.blit(big, rect)
    if sub:
        sm = fonts["small"].render(sub, True, TEXT_ACCENT)
        sm_rect = sm.get_rect(center=(WIDTH // 2, rect.bottom + 18))
        surface.blit(sm, sm_rect)


def reset_state(high_score=0):
    return {
        "player_y": float(GROUND_Y - PLAYER_SIZE),
        "player_vy": 0.0,
        "on_ground": True,
        "obstacles": [],
        "speed": BASE_SPEED,
        "elapsed": 0.0,
        "score": 0.0,
        "level": 1,
        "high_score": high_score,
        "game_over": False,
        "paused": False,
        "started": False,
        "ground_offset": 0.0,
        "stars": make_stars(),
    }


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pixel Runner")
    clock = pygame.time.Clock()
    fonts = load_fonts()
    bg = pygame.Surface((WIDTH, HEIGHT))
    draw_background(bg)

    state = reset_state()

    while True:
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_r and not state["game_over"]:
                    state = reset_state(int(state["high_score"]))
                    continue
                if state["game_over"]:
                    if event.key == pygame.K_RETURN:
                        state = reset_state(int(state["high_score"]))
                    continue
                if event.key == pygame.K_p and state["started"]:
                    state["paused"] = not state["paused"]
                    continue
                if state["paused"]:
                    continue
                if event.key in (pygame.K_SPACE, pygame.K_UP):
                    if not state["started"]:
                        state["started"] = True
                    if state["on_ground"]:
                        state["player_vy"] = JUMP_VELOCITY

        if state["started"] and not state["game_over"] and not state["paused"]:
            state["elapsed"] += dt
            state["speed"] = min(MAX_SPEED,
                                 BASE_SPEED + state["elapsed"] * SPEED_RAMP)

            state["player_vy"] += GRAVITY
            state["player_y"] += state["player_vy"]
            ground = GROUND_Y - PLAYER_SIZE
            if state["player_y"] >= ground:
                state["player_y"] = ground
                state["player_vy"] = 0
                state["on_ground"] = True
            else:
                state["on_ground"] = False

            for obs in state["obstacles"]:
                obs.x -= state["speed"]
            state["obstacles"] = [o for o in state["obstacles"] if o.right > 0]

            if (not state["obstacles"] or
                state["obstacles"][-1].x <
                    WIDTH - random.randint(OBSTACLE_MIN_GAP, OBSTACLE_MAX_GAP)):
                state["obstacles"].append(new_obstacle(WIDTH + 30))

            state["ground_offset"] += state["speed"]
            update_stars(state["stars"], state["speed"])

            state["score"] += POINTS_PER_FRAME * (state["speed"] / BASE_SPEED)
            state["level"] = min(
                MAX_LEVEL,
                int(state["score"] // POINTS_PER_LEVEL) + 1,
            )

            player_rect = pygame.Rect(PLAYER_X, int(state["player_y"]),
                                      PLAYER_SIZE, PLAYER_SIZE)
            for obs in state["obstacles"]:
                if player_rect.colliderect(obs):
                    state["game_over"] = True
                    state["high_score"] = max(state["high_score"],
                                              state["score"])
                    break

        screen.blit(bg, (0, 0))
        draw_stars(screen, state["stars"])
        draw_ground(screen, state["ground_offset"])
        for obs in state["obstacles"]:
            draw_obstacle(screen, obs)
        draw_player(screen, PLAYER_X, int(state["player_y"]), state["level"])
        draw_hud(screen, fonts, state)

        if not state["started"] and not state["game_over"]:
            draw_centered_overlay(screen, fonts, "PIXEL RUNNER",
                                  "Press SPACE to start  •  ESC to quit")
        elif state["paused"] and not state["game_over"]:
            draw_centered_overlay(screen, fonts, "PAUSED", "Press P to resume")
        elif state["game_over"]:
            draw_centered_overlay(
                screen, fonts, "GAME OVER",
                f"Score {int(state['score'])}  •  Level {state['level']}  "
                f"•  Press ENTER to restart")

        pygame.display.flip()


if __name__ == "__main__":
    main()
