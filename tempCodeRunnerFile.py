import pygame
import random
import sys
import math

pygame.init()

# Screen setup
WIDTH, HEIGHT = 900, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Kabaddi Game - Circle Version with Bonus Line")

# Colors
RED = (255, 50, 50)
BLUE = (30, 144, 255)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
BLACK = (0, 0, 0)
YELLOW = (255, 215, 0)
GREY = (200, 200, 200)

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 22)

# Game variables
score_raider = 0
score_defenders = 0
raid_active = False
raid_timer = 0
RAID_TIME_LIMIT = 12
caught = False
touched_anyone = False
returned_successfully = False
result_text = ""
manual_mode = False

# Bonus line setup
bonus_line_x = int(WIDTH * 0.75)
bonus_earned = False

# Player class (CIRCLE version)
class Player:
    def __init__(self, x, y, color, speed=5, role="raider"):
        self.x = x
        self.y = y
        self.radius = 15
        self.color = color
        self.speed = speed
        self.role = role

    def move_raider(self, keys):
        if keys[pygame.K_UP]:
            self.y -= self.speed
        if keys[pygame.K_DOWN]:
            self.y += self.speed
        if keys[pygame.K_LEFT]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.x += self.speed
        # Stay within screen
        self.x = max(self.radius, min(WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y))

    def move_manual_defender(self, keys):
        if keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_s]:
            self.y += self.speed
        if keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_d]:
            self.x += self.speed
        # Can't cross midline
        if self.x < WIDTH // 2 + self.radius + 10:
            self.x = WIDTH // 2 + self.radius + 10

    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), self.radius, 2)

    def collides_with(self, other):
        dist = math.hypot(self.x - other.x, self.y - other.y)
        return dist < self.radius + other.radius

# Initialize players
raider = Player(100, HEIGHT // 2, RED, speed=5, role="raider")
defenders = []
gap = HEIGHT // 8
for i in range(7):
    defenders.append(Player(WIDTH - 200 + random.randint(-20, 20), gap * (i + 1), BLUE, speed=2, role="defender"))
manual_defender_index = 0

def reset_round():
    global raider, defenders, raid_active, raid_timer, caught, touched_anyone, returned_successfully, result_text, bonus_earned
    raider = Player(100, HEIGHT // 2, RED, speed=5)
    defenders.clear()
    for i in range(7):
        defenders.append(Player(WIDTH - 200 + random.randint(-20, 20), gap * (i + 1), BLUE, speed=2))
    raid_active = False
    raid_timer = 0
    caught = False
    touched_anyone = False
    returned_successfully = False
    bonus_earned = False
    result_text = ""

def start_raid():
    global raid_active, raid_timer, result_text, touched_anyone, bonus_earned
    if not raid_active:
        raid_active = True
        raid_timer = RAID_TIME_LIMIT
        result_text = "Raid started! Touch or cross bonus line!"
        touched_anyone = False
        bonus_earned = False

def draw_text(text, x, y, color=BLACK):
    t = font.render(text, True, color)
    screen.blit(t, (x, y))

# Game loop
run = True
while run:
    dt = clock.tick(30) / 1000
    screen.fill(WHITE)

    # Field lines
    pygame.draw.line(screen, GREEN, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 5)
    pygame.draw.line(screen, YELLOW, (bonus_line_x, 0), (bonus_line_x, HEIGHT), 3)
    draw_text("Raider Side", 60, 10)
    draw_text("Defender Side", WIDTH // 2 + 80, 10)
    draw_text("Bonus Line", bonus_line_x - 40, 20, YELLOW)

    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                start_raid()
            if event.key == pygame.K_r:
                reset_round()
            if event.key == pygame.K_m:
                manual_mode = not manual_mode
                result_text = f"Manual Defender: {'ON' if manual_mode else 'OFF'}"

    keys = pygame.key.get_pressed()

    # Raider movement
    if raid_active and not caught:
        raider.move_raider(keys)
        # Bonus detection
        if not bonus_earned and raider.x > bonus_line_x:
            bonus_earned = True
            result_text = "Bonus achieved! +1 potential point"

    # Manual defender
    if manual_mode:
        defenders[manual_defender_index].move_manual_defender(keys)

    # AI defenders
    if raid_active:
        for i, d in enumerate(defenders):
            if manual_mode and i == manual_defender_index:
                continue
            if raider.x > WIDTH // 2:
                dx = raider.x - d.x
                dy = raider.y - d.y
                dist = max(1, math.hypot(dx, dy))
                d.x += dx / dist * d.speed * 0.8
                d.y += dy / dist * d.speed * 0.8
                if d.x < WIDTH // 2 + d.radius + 10:
                    d.x = WIDTH // 2 + d.radius + 10
            else:
                # Go back to formation
                home_x = WIDTH - 200
                home_y = gap * (i + 1)
                if d.x < home_x: d.x += 1
                elif d.x > home_x: d.x -= 1
                if d.y < home_y: d.y += 1
                elif d.y > home_y: d.y -= 1

    # Touch detection
    for d in defenders:
        if raider.collides_with(d) and raid_active:
            touched_anyone = True
            d.color = (0, 255, 0)

    # Catch detection
    nearby_defenders = 0
    for d in defenders:
        if raider.collides_with(d) and raid_active:
            nearby_defenders += 1
        if nearby_defenders >= 2:
            caught = True
            raid_active = False
            score_defenders += 1
            result_text = "Caught! Defenders get 1 point!"
            break

    # Raider returns successfully
    if touched_anyone and raider.x < WIDTH // 2 and raid_active:
        returned_successfully = True
        raid_active = False
        score_raider += 1
        if bonus_earned:
            score_raider += 1
            result_text = "Touch + Bonus! Raider +2"
        else:
            result_text = "Successful Touch & Return! Raider +1"

    # Timer check
    if raid_active:
        raid_timer -= dt
        if raid_timer <= 0:
            raid_active = False
            if touched_anyone and raider.x < WIDTH // 2:
                score_raider += 1
                if bonus_earned:
                    score_raider += 1
                    result_text = "Time Up! Touch + Bonus! Raider +2"
                else:
                    result_text = "Time Up! Successful Touch & Return! Raider +1"
            elif bonus_earned and raider.x < WIDTH // 2:
                score_raider += 1
                result_text = "Time Up! Bonus Only! Raider +1"
            else:
                result_text = "Time Up! No action! No points awarded."

    # Draw players
    raider.draw()
    for d in defenders:
        d.draw()

    # Timer bar
    if raid_active:
        bar_width = int((raid_timer / RAID_TIME_LIMIT) * 200)
        pygame.draw.rect(screen, YELLOW, (WIDTH // 2 - 100, 20, bar_width, 15))

    # Display info
    draw_text(f"Raider: {score_raider}", 20, HEIGHT - 40)
    draw_text(f"Defenders: {score_defenders}", WIDTH - 200, HEIGHT - 40)
    draw_text("SPACE=Raid | R=Reset | M=Manual Defender", WIDTH//2 - 180, HEIGHT - 40)
    if result_text:
        draw_text(result_text, WIDTH//2 - 200, HEIGHT//2 - 20)

    pygame.display.update()

pygame.quit()
sys.exit()
