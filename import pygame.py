import pygame
import random
import sys

WIDTH, HEIGHT = 1000, 600
FPS = 60
RAIDER_SIZE = 28
DEFENDER_SIZE = 32
NUM_DEFENDERS = 4
RAIDER_SPEED = 4
RAIDER_SPRINT_MULT = 1.9
SPRINT_MAX = 1.8
SPRINT_RECHARGE_RATE = 0.6
DEFENDER_SPEED = 1.4
DEFENDER_SLOW_VARIANCE = 0.6
MIDLINE_X = WIDTH // 2
SAFE_ZONE_X = WIDTH - 60
LEFT_OUT_X = -10
BONUS_LINE_X = MIDLINE_X - 150
FONT_SIZE = 24
WHITE = (255, 255, 255)
BLACK = (10, 10, 10)
RED = (200, 40, 40)
BLUE = (30, 130, 200)
GREEN = (50, 180, 80)
GRAY = (200, 200, 200)
YELLOW = (235, 200, 60)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Kabaddi — Python")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, FONT_SIZE)

class Raider:
    def __init__(self):
        self.reset()
    def reset(self):
        self.x = SAFE_ZONE_X
        self.y = HEIGHT // 2
        self.size = RAIDER_SIZE
        self.rect = pygame.Rect(self.x, self.y, self.size, self.size)
        self.sprint_left = SPRINT_MAX
        self.speed = RAIDER_SPEED
        self.tagged_this_round = 0
        self.has_crossed_midline = False
    def update(self, dt, keys):
        vx, vy = 0, 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            vx -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            vx += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            vy -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            vy += 1
        sprinting = keys[pygame.K_SPACE] and self.sprint_left > 0
        cur_speed = self.speed * (RAIDER_SPRINT_MULT if sprinting else 1.0)
        if sprinting and (vx != 0 or vy != 0):
            self.sprint_left = max(0.0, self.sprint_left - dt)
        else:
            self.sprint_left = min(SPRINT_MAX, self.sprint_left + SPRINT_RECHARGE_RATE * dt)
        if vx != 0 or vy != 0:
            mag = (vx*vx + vy*vy) ** 0.5
            vx, vy = vx / mag, vy / mag
            self.x += vx * cur_speed * 60 * dt
            self.y += vy * cur_speed * 60 * dt
        self.x = max(-50, min(WIDTH + 50, self.x))
        self.y = max(20, min(HEIGHT - 20 - self.size, self.y))
        self.rect.topleft = (self.x, self.y)
        if self.x < MIDLINE_X:
            self.has_crossed_midline = True
    def draw(self, surf):
        pygame.draw.circle(surf, BLUE, (int(self.x + self.size / 2), int(self.y + self.size / 2)), self.size // 2)
        bar_w = 120
        bar_h = 10
        bx = WIDTH - bar_w - 12
        by = 12
        pygame.draw.rect(surf, GRAY, (bx, by, bar_w, bar_h))
        fill = (self.sprint_left / SPRINT_MAX) * bar_w
        pygame.draw.rect(surf, YELLOW, (bx, by, fill, bar_h))
        txt = font.render("Sprint", True, BLACK)
        surf.blit(txt, (bx - 80, by - 2))

class Defender:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = DEFENDER_SIZE
        self.rect = pygame.Rect(self.x, self.y, self.size, self.size)
        self.vx = random.choice([-1,1]) * (DEFENDER_SPEED + random.random() * DEFENDER_SLOW_VARIANCE)
        self.vy = random.choice([-0.5,0.5]) * (DEFENDER_SPEED + random.random() * DEFENDER_SLOW_VARIANCE)
        self.alive = True
        self.color = RED
    def update(self, dt):
        self.x += self.vx * 60 * dt
        self.y += self.vy * 60 * dt
        if self.x < 20:
            self.x = 20
            self.vx = abs(self.vx)
        if self.x > MIDLINE_X - 40:
            self.x = MIDLINE_X - 40
            self.vx = -abs(self.vx)
        if self.y < 20:
            self.y = 20
            self.vy = abs(self.vy)
        if self.y > HEIGHT - 20 - self.size:
            self.y = HEIGHT - 20 - self.size
            self.vy = -abs(self.vy)
        if random.random() < 0.007:
            self.vx *= -1
        if random.random() < 0.007:
            self.vy *= -1
        self.rect.topleft = (self.x, self.y)
    def draw(self, surf):
        pygame.draw.rect(surf, self.color, self.rect)
        cx = int(self.x + self.size * 0.25)
        cy = int(self.y + self.size * 0.3)
        pygame.draw.circle(surf, BLACK, (cx, cy), 3)
        pygame.draw.circle(surf, BLACK, (cx + int(self.size*0.32), cy), 3)

def new_round():
    raider.reset()
    defenders.clear()
    spacing = (HEIGHT - 80) // NUM_DEFENDERS
    base_y = 40
    for i in range(NUM_DEFENDERS):
        dx = random.randint(60, MIDLINE_X - 120)
        dy = base_y + i * spacing + random.randint(-20, 20)
        defenders.append(Defender(dx, dy))

def draw_arena(surf):
    surf.fill((24, 120, 24))
    pygame.draw.line(surf, WHITE, (MIDLINE_X, 0), (MIDLINE_X, HEIGHT), 3)
    pygame.draw.rect(surf, (15, 90, 15), (SAFE_ZONE_X - 10, 0, WIDTH - (SAFE_ZONE_X - 10), HEIGHT))
    safe_txt = font.render("Raider Safe Zone", True, WHITE)
    surf.blit(safe_txt, (SAFE_ZONE_X - 8 - safe_txt.get_width(), 8))
    pygame.draw.line(surf, YELLOW, (BONUS_LINE_X, 0), (BONUS_LINE_X, HEIGHT), 4)
    btxt = font.render("Bonus Line", True, BLACK)
    surf.blit(btxt, (BONUS_LINE_X + 6, 8))

def draw_ui(surf, raider_score, defender_score, round_no):
    left = 12
    surf.blit(font.render(f"Round: {round_no}", True, BLACK), (left, 8))
    surf.blit(font.render(f"Raider: {raider_score}", True, BLUE), (left, 36))
    surf.blit(font.render(f"Defenders: {defender_score}", True, RED), (left, 64))

raider = Raider()
defenders = []
raider_score = 0
defender_score = 0
round_no = 1
banked_points = 0
new_round()
running = True
round_message = None
round_message_timer = 0.0
ROUND_MSG_DURATION = 2.0

def bank_points_and_reset():
    global raider_score, round_no, banked_points, round_message, round_message_timer
    if raider.tagged_this_round > 0:
        raider_score += raider.tagged_this_round + banked_points
        round_message = f"Raider banked {raider.tagged_this_round + banked_points} point(s)!"
    else:
        round_message = "No tags banked."
    round_message_timer = ROUND_MSG_DURATION
    raider.tagged_this_round = 0
    banked_points = 0
    round_no += 1
    new_round()

while running:
    dt = clock.tick(FPS) / 1000.0
    keys = pygame.key.get_pressed()
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            running = False
        elif ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                running = False
    raider.update(dt, keys)
    for d in defenders:
        d.update(dt)
    tagged_indices = []
    for i, d in enumerate(defenders):
        if d.alive and raider.rect.colliderect(d.rect):
            if raider.has_crossed_midline:
                d.alive = False
                tagged_indices.append(i)
                raider.tagged_this_round += 1
    if tagged_indices:
        for idx in tagged_indices:
            defenders[idx].color = GREEN
        defenders = [d for d in defenders if d.alive]
    if raider.x < BONUS_LINE_X and raider.has_crossed_midline:
        banked_points += 1
        raider.has_crossed_midline = False
        round_message = "Bonus line crossed! +1 banked."
        round_message_timer = ROUND_MSG_DURATION
    if raider.x >= SAFE_ZONE_X:
        if raider.tagged_this_round > 0 or banked_points > 0:
            bank_points_and_reset()
    if raider.x < LEFT_OUT_X:
        defender_score += 1
        round_message = "Raider failed to return. Defender +1."
        round_message_timer = ROUND_MSG_DURATION
        raider.tagged_this_round = 0
        banked_points = 0
        round_no += 1
        new_round()
    if len(defenders) == 0:
        bank_points_and_reset()
    draw_arena(screen)
    for d in defenders:
        d.draw(screen)
    raider.draw(screen)
    draw_ui(screen, raider_score, defender_score, round_no)
    instr = "Move: Arrow keys / WASD   Sprint: SPACE   Return to right safe zone to bank points"
    instr2 = "Tag defenders by entering their half (left) and touching them. Leave on left -> defenders score."
    screen.blit(font.render(instr, True, BLACK), (10, HEIGHT - 48))
    screen.blit(font.render(instr2, True, BLACK), (10, HEIGHT - 24))
    if round_message_timer > 0 and round_message:
        msg_surf = font.render(round_message, True, BLACK)
        screen.blit(msg_surf, (WIDTH // 2 - msg_surf.get_width() // 2, 12))
        round_message_timer -= dt
        if round_message_timer <= 0:
            round_message = None
    pygame.display.flip()
pygame.quit()
sys.exit()
