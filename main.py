import pygame
import sys
import random
import math

WIDTH, HEIGHT = 480, 640
FPS = 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tamaire Arc")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 32)

# 玉入れの位置
BASKET_W = 120
basket_cx = WIDTH // 2
basket_top_y = HEIGHT // 2 - 35

GRAVITY = 0.25
BALL_RADIUS = 14
TIME_LIMIT = 30


def spawn_ball(balls):
    side = random.choice(["left", "right"])
    y0 = random.randint(80, HEIGHT // 2 - 40)
    target_x = basket_cx
    target_y = basket_top_y + 40
    vx = 4.0 if side == "left" else -4.0
    x0 = -20 if side == "left" else WIDTH + 20
    t = abs((target_x - x0) / vx)
    vy = (target_y - y0 - 0.5 * GRAVITY * t * t) / t
    balls.append({"x": x0, "y": y0, "vx": vx, "vy": vy})


# ==================== 背景 ====================
def draw_vertical_gradient(surface, top_color, bottom_color):
    """空の淡い水色グラデーション"""
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(top_color[0] * (1 - ratio) + bottom_color[0] * ratio)
        g = int(top_color[1] * (1 - ratio) + bottom_color[1] * ratio)
        b = int(top_color[2] * (1 - ratio) + bottom_color[2] * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def draw_background(surface):
    # 上がほぼ白、下が淡い水色のグラデーション
    draw_vertical_gradient(surface, (235, 245, 255), (170, 210, 250))

    # 太陽
    pygame.draw.circle(surface, (255, 223, 145), (70, 65), 32)

    # 山（奥・中・手前の3層）
    pygame.draw.polygon(surface, (135, 160, 145), [(-60, HEIGHT - 70), (90, 290), (210, HEIGHT - 70)])
    pygame.draw.polygon(surface, (135, 160, 145), [(160, HEIGHT - 70), (310, 300), (460, HEIGHT - 70)])
    pygame.draw.polygon(surface, (135, 160, 145), [(330, HEIGHT - 70), (520, 290), (660, HEIGHT - 70)])

    pygame.draw.polygon(surface, (150, 185, 160), [(-30, HEIGHT - 80), (100, 330), (240, HEIGHT - 80)])
    pygame.draw.polygon(surface, (150, 185, 160), [(150, HEIGHT - 80), (300, 340), (460, HEIGHT - 80)])
    pygame.draw.polygon(surface, (150, 185, 160), [(330, HEIGHT - 80), (520, 340), (660, HEIGHT - 80)])

    # 草
    pygame.draw.rect(surface, (172, 214, 160), (0, HEIGHT - 90, WIDTH, 90))
    for x in range(-30, WIDTH, 80):
        pygame.draw.ellipse(surface, (161, 204, 150), (x, HEIGHT - 115, 130, 55))

    # 雲（淡い白〜グレーで層を増やす）
    cloud_layers = [
        ((240, 55, 150, 50), (248, 250, 253)),
        ((310, 40, 120, 48), (242, 246, 252)),
        ((320, 85, 110, 40), (251, 252, 255)),
        ((130, 95, 120, 45), (240, 244, 250)),
        ((80, 120, 150, 55), (235, 241, 248)),
    ]
    for rect, color in cloud_layers:
        pygame.draw.ellipse(surface, color, rect)


# ==================== 玉入れ ====================
def draw_basket(surface):
    cx = basket_cx
    r = BASKET_W // 2
    top_y = basket_top_y
    depth = 42
    pole_color = (150, 110, 70)
    pole_thickness = 5

    # 棒
    pole_top_y = top_y + r + 30
    pole_bottom_y = HEIGHT - 90
    pygame.draw.rect(surface, pole_color, (cx - pole_thickness // 2, pole_top_y, pole_thickness, pole_bottom_y - pole_top_y))

    # 三脚
    base_y = pole_bottom_y + 3
    base_w = 70
    pygame.draw.line(surface, pole_color, (cx, pole_bottom_y), (cx - base_w // 2, base_y + 56), pole_thickness)
    pygame.draw.line(surface, pole_color, (cx, pole_bottom_y), (cx + base_w // 2, base_y + 56), pole_thickness)
    pygame.draw.line(surface, pole_color, (cx - base_w // 2, base_y + 56), (cx + base_w // 2, base_y + 56), pole_thickness)

    # 網
    mouth_rect = pygame.Rect(cx - r, top_y, 2 * r, 2 * r)
    left_top = (cx - r, top_y + r)
    right_top = (cx + r, top_y + r)
    left_bottom = (cx - r + 18, top_y + r + depth)
    right_bottom = (cx + r - 18, top_y + r + depth)
    pygame.draw.polygon(surface, (250, 250, 250), [left_top, right_top, right_bottom, left_bottom])

    # 網線（クリップ内）
    clip_rect = pygame.Rect(left_bottom[0], top_y + r, right_bottom[0] - left_bottom[0], depth)
    old_clip = surface.get_clip()
    surface.set_clip(clip_rect)
    grid_color = (225, 215, 215)
    for x in range(left_bottom[0], right_bottom[0] + 1, 12):
        pygame.draw.line(surface, grid_color, (x, top_y + r), (x, top_y + r + depth), 1)
    for y in range(int(top_y + r), int(top_y + r + depth) + 1, 8):
        pygame.draw.line(surface, grid_color, (left_bottom[0], y), (right_bottom[0], y), 1)
    surface.set_clip(old_clip)

    # 赤い縁
    rim_color = (210, 60, 60)
    pygame.draw.arc(surface, rim_color, mouth_rect, math.pi, 2 * math.pi, 5)
    pygame.draw.line(surface, rim_color, left_top, left_bottom, 5)
    pygame.draw.line(surface, rim_color, right_top, right_bottom, 5)


# ==================== 玉 ====================
def draw_ball(surface, x, y):
    pygame.draw.circle(surface, (255, 255, 255), (int(x), int(y)), BALL_RADIUS)
    pygame.draw.circle(surface, (0, 0, 0), (int(x), int(y)), BALL_RADIUS, 1)


def ball_in_basket(ball):
    cx = basket_cx
    r = BASKET_W // 2
    top_y = basket_top_y
    depth = 42
    if (cx - (r - 20)) < ball["x"] < (cx + (r - 20)) and (top_y + r) < ball["y"] < (top_y + r + depth):
        return True
    return False


def draw_text(surface, text, x, y, color=(20, 20, 20)):
    img = font.render(text, True, color)
    surface.blit(img, (x, y))


# ==================== ゲームループ ====================
def run_game():
    balls = []
    score = 0
    start_ticks = pygame.time.get_ticks()
    game_over = False

    while True:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        keys = pygame.key.get_pressed()

        if not game_over:
            if keys[pygame.K_SPACE] and len(balls) == 0:
                spawn_ball(balls)
        else:
            if keys[pygame.K_r]:
                return True

        if not game_over:
            remove_idx = None
            for i, b in enumerate(balls):
                b["x"] += b["vx"]
                b["y"] += b["vy"]
                b["vy"] += GRAVITY

                if ball_in_basket(b):
                    score += 1
                    remove_idx = i
                if b["x"] < -120 or b["x"] > WIDTH + 120 or b["y"] > HEIGHT + 120:
                    remove_idx = i

            if remove_idx is not None:
                balls.pop(remove_idx)

        draw_background(screen)
        draw_basket(screen)

        for b in balls:
            draw_ball(screen, b["x"], b["y"])

        elapsed_sec = (pygame.time.get_ticks() - start_ticks) / 1000
        remain = max(0, int(TIME_LIMIT - elapsed_sec))

        draw_text(screen, f"Score: {score}", 20, 20)
        draw_text(screen, f"Time: {remain}", WIDTH - 140, 20)

        if not game_over and remain <= 0:
            game_over = True

        if game_over:
            draw_text(screen, "TIME UP!", WIDTH // 2 - 80, 50, (200, 40, 40))
            draw_text(screen, "Press R to retry", WIDTH // 2 - 110, 90, (40, 40, 40))

        pygame.display.flip()


def main():
    while True:
        retry = run_game()
        if not retry:
            break


if __name__ == "__main__":
    main()
