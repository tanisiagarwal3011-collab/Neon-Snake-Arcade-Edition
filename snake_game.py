import pygame
import random
import sys
import os
import math
import json
import array

pygame.init()
pygame.mixer.init()

# Screen settings
WIDTH = 600
HEIGHT = 600
CELL_SIZE = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neon Snake - Arcade Edition")
clock = pygame.time.Clock()

# Colors
BLACK = (10, 13, 22)
GREEN = (50, 255, 110)
DARK_GREEN = (15, 130, 65)
RED = (255, 55, 80)
WHITE = (245, 250, 255)
YELLOW = (255, 220, 70)
GRID = (24, 34, 45)
BLUE = (40, 170, 255)

# Fonts
title_font = pygame.font.SysFont("Arial", 55, bold=True)
font = pygame.font.SysFont("Arial", 28, bold=True)
small_font = pygame.font.SysFont("Arial", 20)
SAMPLE_RATE = 22050

def create_tone(frequency, duration, volume=0.3):
    samples = array.array("h")

    total_samples = int(SAMPLE_RATE * duration)

    for i in range(total_samples):
        t = i / SAMPLE_RATE

        # Smooth fade at the beginning and end
        fade = min(1, i / 300, (total_samples - i) / 500)
        value = math.sin(2 * math.pi * frequency * t)

        sample = int(
            32767 * volume * fade * value
        )

        samples.append(sample)

    return pygame.mixer.Sound(buffer=samples.tobytes())

# Game sounds
eat_sound = create_tone(850, 0.12)
click_sound = create_tone(500, 0.08)
gameover_sound = create_tone(180, 0.6)

def create_music():
    samples = array.array("h")

    # Peaceful piano-style melody
    notes = [
        523, 659, 784, 659,
        587, 698, 784, 698,
        523, 587, 659, 784,
        659, 587, 523, 392
    ]

    for frequency in notes:
        duration = 0.45
        total = int(SAMPLE_RATE * duration)

        for i in range(total):
            t = i / SAMPLE_RATE
            fade = min(1, i / 1000, (total - i) / 1500)

            wave = (
                math.sin(2 * math.pi * frequency * t)
                + 0.15 * math.sin(2 * math.pi * frequency * 2 * t)
            )

            sample = int(
                32767 * 0.018 * fade * wave
            )

            samples.append(sample)

    return pygame.mixer.Sound(buffer=samples.tobytes())

background_music = create_music()
background_music.set_volume(0.12)
music_on = True
music_volume = 0.12
sfx_volume = 0.15

# Game settings
# Special food settings
SPECIAL_FOOD_DURATION = 6000  # 6 seconds

SPECIAL_FOODS = {"golden": {"color": (255, 200, 30),"points": 30 },
    "blue": {"color": (40, 170, 255), "points": 20},
    "purple": {"color": (180, 60, 255),"points": 50}
}

# Power-up settings
POWERUP_DURATION = 8000  # 8 seconds
POWERUP_SPAWN_DURATION = 8000  # Collectible stays for 8 seconds
POWERUP_COOLDOWN = 15000  # 15 seconds
next_powerup_spawn_time = 0

POWERUPS = {"shield": {"color": (0, 200, 255),"duration": POWERUP_DURATION},
    "slow": {"color": (50, 255, 110),"duration": POWERUP_DURATION},
    "double": {"color": (255, 200, 30),"duration": POWERUP_DURATION}
}

# Obstacle settings
OBSTACLE_COLOR = (180, 60, 255)
# First obstacle wall
OBSTACLES = [(140, 180),(160, 180),(180, 180),

    # Second obstacle wall
    (400, 260),(420, 260),(440, 260),

    # Third obstacle wall
    (200, 420),(220, 420),(240, 420)
]# Maze layouts for different levels

MAZE_LEVELS = {
    1: [
        (140, 180), (160, 180), (180, 180),
        (400, 260), (420, 260), (440, 260),
        (200, 420), (220, 420), (240, 420)
    ],
    2: [
        (100, 160), (120, 160), (140, 160),
        (300, 200), (300, 220), (300, 240),
        (420, 300), (440, 300), (460, 300),
        (160, 400), (180, 400), (200, 400)
    ],
    3: [
        (100, 160), (100, 180), (100, 200),
        (200, 260), (220, 260), (240, 260),
        (360, 160), (360, 180), (360, 200),
        (440, 360), (420, 360), (400, 360),
        (200, 440), (220, 440), (240, 440)
    ],
    4: [
        (80, 160), (100, 160), (120, 160), (140, 160),
        (260, 200), (260, 220), (260, 240), (260, 260),
        (400, 320), (420, 320), (440, 320), (460, 320),
        (160, 420), (180, 420), (200, 420), (220, 420)
    ],
    5: [
        (100, 140), (100, 160), (100, 180), (100, 200),
        (200, 240), (220, 240), (240, 240), (260, 240),
        (400, 160), (400, 180), (400, 200), (400, 220),
        (300, 360), (320, 360), (340, 360), (360, 360),
        (160, 460), (180, 460), (200, 460)
    ],
}
OBSTACLES = MAZE_LEVELS[1]

def generate_random_maze():
    maze = []

    while len(maze) < 18:
        x = random.randrange(40, WIDTH - 40, CELL_SIZE)
        y = random.randrange(120, HEIGHT - 40, CELL_SIZE)

        position = (x, y)

        if position not in maze:
            maze.append(position)

    return maze

powerup = None
powerup_type = None
powerup_time = 0

shield_end_time = 0
slow_end_time = 0
double_end_time = 0

shield_active = False
slow_active = False
double_active = False

special_food = None
special_food_type = None
special_food_time = 0
next_special_food_time = 0

# Difficulty settings
difficulty = "MEDIUM"
MOVE_DELAY = 120

# Level settings
level = 1
LEVEL_SCORE_GAP = 70

# Boss Level Settings
BOSS_LEVEL = 10
BOSS_MAX_HEALTH = 100
boss_active = False
boss_health = BOSS_MAX_HEALTH
boss_victory_message = False
boss_victory_time = 0

level_up_message = ""
level_up_time = 0

EASY_SPEED = 180
MEDIUM_SPEED = 120
HARD_SPEED = 70

countdown_number = 3
countdown_start_time = 0

# Game states
MENU = "menu"
INSTRUCTIONS = "instructions"
PLAYING = "playing"
GAME_OVER = "game_over"
SETTINGS = "settings"
PAUSED = "paused"
COUNTDOWN = "countdown"
ACHIEVEMENTS_SCREEN = "achievements"

game_state = MENU

# High score file
HIGH_SCORE_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "high_score.txt"
)

ACHIEVEMENTS_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "achievements.txt"
)

# Load high score
def load_high_score():
    try:
        with open(HIGH_SCORE_FILE, "r") as file:
            return int(file.read())
    except (FileNotFoundError, ValueError):
        return 0

# Save high score
def save_high_score(value):
    with open(HIGH_SCORE_FILE, "w") as file:
        file.write(str(value))
high_score = load_high_score()

# Save unlocked achievements
def save_achievements():
    with open(ACHIEVEMENTS_FILE, "w") as file:
        json.dump(unlocked_achievements, file)

# Load unlocked achievements
def load_achievements():
    try:
        with open(ACHIEVEMENTS_FILE, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

# Save unlocked achievements
unlocked_achievements = []
achievement_message = ""
achievement_time = 0

# All 15 achievements
ACHIEVEMENTS = {
    "first_bite": ("🍎", "First Bite", "Eat your first food"),
    "getting_started": ("🥉", "Getting Started", "Reach 50 points"),
    "100_club": ("🥈", "100 Club", "Reach 100 points"),
    "score_hunter": ("🥇", "Score Hunter", "Reach 200 points"),
    "snake_master": ("💎", "Snake Master", "Reach 350 points"),
    "legendary_snake": ("👑", "Legendary Snake", "Reach 500 points"),
    "level_3": ("🚀", "Level 3 Champion", "Reach Level 3"),
    "level_5": ("⚡", "Level 5 Expert", "Reach Level 5"),
    "level_10": ("🌟", "Level 10 Legend", "Reach Level 10"),
    "food_10": ("🍏", "Food Collector", "Eat 10 foods"),
    "food_25": ("🍉", "Food Lover", "Eat 25 foods"),
    "food_50": ("🔥", "Food Addict", "Eat 50 foods"),
    "survivor": ("🛡️", "Survivor", "Survive for 2 minutes"),
    "personal_best": ("🏅", "Personal Best", "Beat your previous high score"),
    "food_100": ("🎯", "Century Eater", "Eat 100 foods")
}

def unlock_achievement(achievement_id):
    global achievement_message, achievement_time
    if achievement_id not in unlocked_achievements:
        unlocked_achievements.append(achievement_id)
        achievement_message = (
            "ACHIEVEMENT UNLOCKED: "
            + ACHIEVEMENTS[achievement_id][1]
        )
        achievement_time = pygame.time.get_ticks()
        
# Create background stars
stars = []

for i in range(45):
    stars.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.uniform(0.3, 1.2)
    ])

# Draw animated background
def draw_background():
    screen.fill(BLACK)

    # Grid
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(
            screen, GRID, (x, 0), (x, HEIGHT)
        )

    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(
            screen, GRID, (0, y), (WIDTH, y)
        )

    # Animated stars
    for star in stars:

        star[1] += star[2]

        if star[1] > HEIGHT:
            star[1] = 0
            star[0] = random.randint(0, WIDTH)

        brightness = random.randint(90, 190)

        pygame.draw.circle(
            screen,
            (brightness // 2, brightness, brightness // 2),
            (int(star[0]), int(star[1])),
            1
        )

# Draw text
def draw_text(text, font, color, x, y):

    image = font.render(text, True, color)
    rect = image.get_rect(center=(x, y))
    screen.blit(image, rect)

# Draw glowing title
def draw_glowing_title():
    pulse = (math.sin(pygame.time.get_ticks() * 0.004) + 1) / 2
    green_value = int(180 + pulse * 75)
    color = (20, green_value, 90)

    draw_text(
        "NEON SNAKE",
        title_font,
        color,
        WIDTH // 2,
        140
    )

# Draw buttons
def draw_button(text, rect, mouse_pos, button_color=None):
    if button_color is not None:
        color = button_color
    elif rect.collidepoint(mouse_pos):
        color = GREEN
    else:
        color = DARK_GREEN
    pygame.draw.rect(screen, color, rect, border_radius=12
    )
    pygame.draw.rect(
        screen, WHITE, rect, 2, border_radius=12
    )
    draw_text(
        text, font, WHITE,
        rect.centerx, rect.centery
    )

# Draw glowing food
def draw_food(food):
    pulse = (math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2
    x = food[0] + CELL_SIZE // 2
    y = food[1] + CELL_SIZE // 2
    radius = int(9 + pulse * 3)

    # Outer glow
    pygame.draw.circle(
        screen, (100, 25, 45), (x, y), radius + 5
    )

    # Apple
    pygame.draw.circle(
        screen, RED, (x, y), radius
    )

    # Highlight
    pygame.draw.circle(
        screen, (255, 160, 170),
        (x - 3, y - 3), 3
    )

    # Small leaf
    pygame.draw.ellipse(
        screen, GREEN,
        (x + 2, y - 12, 8, 5)
    )

# Draw snake with neon effect
def draw_snake(snake, direction):
    for index, segment in enumerate(snake):
        x, y = segment

        if index == 0:
            color = GREEN
            glow_color = (15, 90, 45)
        else:
            color = DARK_GREEN
            glow_color = (10, 55, 35)

        # Glow layer
        pygame.draw.rect(
            screen,
            glow_color,
            (x - 3, y - 3, CELL_SIZE + 6, CELL_SIZE + 6),
            border_radius=9
        )

        # Snake body
        pygame.draw.rect(
            screen,
            color,
            (x, y, CELL_SIZE, CELL_SIZE),
            border_radius=7
        )

        # Eyes on the head
        if index == 0:

            if direction[0] > 0:
                eyes = [(x + 14, y + 5), (x + 14, y + 14)]

            elif direction[0] < 0:
                eyes = [(x + 5, y + 5), (x + 5, y + 14)]

            elif direction[1] < 0:
                eyes = [(x + 5, y + 5), (x + 14, y + 5)]

            else:
                eyes = [(x + 5, y + 14), (x + 14, y + 14)]

            for eye in eyes:
                pygame.draw.circle(
                    screen, WHITE, eye, 3
                )

                pygame.draw.circle(
                    screen, BLACK, eye, 1
                )

# Create food
def create_food(snake):
    while True:
        food = (
            random.randrange(0, WIDTH, CELL_SIZE),
            random.randrange(0, HEIGHT, CELL_SIZE)
        )

         # Keep food away from the top information area
        if food[1] >= 100 and food not in snake and food not in OBSTACLES:
            return food
        
# Create special food
def create_special_food(snake, food):
    while True:
        new_food = (
            random.randrange(0, WIDTH, CELL_SIZE),
            random.randrange(100, HEIGHT, CELL_SIZE)
        )

        if (new_food not in snake and new_food != food and new_food not in OBSTACLES):
            return new_food

# Reset game
def reset_game():

    snake = [(300, 300),(280, 300),(260, 300)]
    direction = (CELL_SIZE, 0)
    food = create_food(snake)
    score = 0
    return snake, direction, food, score

snake, direction, food, score = reset_game()
next_direction = direction
last_move = pygame.time.get_ticks()

# Finish game
def finish_game():
    global game_state, high_score
    game_state = GAME_OVER

    if score > high_score:
        unlock_achievement("personal_best")
        high_score = score
        save_high_score(high_score)
    gameover_sound.play()
    background_music.stop()

# Start game
def start_game():
    global snake, direction, food, score
    global next_direction, last_move, game_state
    global countdown_number, countdown_start_time
    global level, foods_eaten, game_start_time
    global achievement_message, achievement_time, unlocked_achievements
    global special_food, special_food_type, special_food_time, next_special_food_time
    global powerup, powerup_type, powerup_time, active_powerup
    global shield_active, slow_active, double_active
    global shield_end_time, slow_end_time, double_end_time
    global OBSTACLES
    global boss_active, boss_health, boss_victory_message, boss_victory_time
    global next_powerup_spawn_time

    powerup = None
    powerup_type = None
    powerup_time = 0
    next_powerup_spawn_time = 0
    achievement_time = 0
    active_powerup = None

    shield_active = False
    slow_active = False
    double_active = False
    unlocked_achievements.clear()
    
    snake, direction, food, score = reset_game()

    special_food = None
    special_food_type = None
    special_food_time = 0

    # Boss Level Settings
    BOSS_LEVEL = 10
    boss_active = False
    boss_health = 100
    BOSS_MAX_HEALTH = 100
    boss_victory_message = False
    boss_victory_time = 0

    next_special_food_time = pygame.time.get_ticks() + random.randint(15000, 25000)

    level = 1
    foods_eaten = 0
    game_start_time = 0

    next_direction = direction
    last_move = pygame.time.get_ticks()

    countdown_number = 3
    countdown_start_time = pygame.time.get_ticks()
    
    game_state = COUNTDOWN

    if music_on:
        background_music.play(loops=-1)

# Button positions
easy_button = pygame.Rect(55, 155, 145, 45)
medium_button = pygame.Rect(225, 155, 145, 45)
hard_button = pygame.Rect(395, 155, 145, 45)
play_button = pygame.Rect(175, 265, 250, 45)
instructions_button = pygame.Rect(175, 320, 250, 45)
achievements_button = pygame.Rect(175, 375, 250, 45)
settings_button = pygame.Rect(175, 430, 250, 45)
quit_button = pygame.Rect(175, 485, 250, 45)
restart_button = pygame.Rect(175, 380, 250, 50)
menu_button = pygame.Rect(175, 445, 250, 50)
back_button = pygame.Rect(175, 550, 250, 40)
music_button = pygame.Rect(175, 225, 250, 45)
music_slider = pygame.Rect(150, 320, 300, 12)
sfx_slider = pygame.Rect(150, 410, 300, 12)
pause_menu_button = pygame.Rect(175, 370, 250, 50)

# Main game loop
running = True

while running:
    mouse_pos = pygame.mouse.get_pos()

    # Events
    for event in pygame.event.get():
        if event.type == pygame.MOUSEMOTION:
            if event.buttons[0] and game_state == SETTINGS:
                if music_slider.collidepoint(event.pos):
                    music_volume = (event.pos[0] - music_slider.x) / music_slider.width
                    music_volume = max(0, min(1, music_volume))
                    background_music.set_volume(music_volume)

                elif sfx_slider.collidepoint(event.pos):
                    sfx_volume = (event.pos[0] - sfx_slider.x) / sfx_slider.width
                    sfx_volume = max(0, min(1, sfx_volume))
                    eat_sound.set_volume(sfx_volume)
                    click_sound.set_volume(sfx_volume)
                    gameover_sound.set_volume(sfx_volume)

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

             # BOSS LEVEL TESTING SHORTCUT
            if event.key == pygame.K_b and game_state == PLAYING:
                level = BOSS_LEVEL
                boss_active = True
                boss_health = BOSS_MAX_HEALTH
                boss_victory_message = False
                boss_victory_time = 0
                OBSTACLES = MAZE_LEVELS[5]

            # PAUSE / RESUME
            if event.key == pygame.K_SPACE:

                if game_state == PLAYING:
                    game_state = PAUSED

                elif game_state == PAUSED:
                    game_state = PLAYING
                
            if game_state == SETTINGS:
                if event.key == pygame.K_LEFT:
                    music_volume = max(0, music_volume - 0.05)
                    background_music.set_volume(music_volume)

                elif event.key == pygame.K_RIGHT:
                    music_volume = min(1, music_volume + 0.05)
                    background_music.set_volume(music_volume)

                elif event.key == pygame.K_DOWN:
                    sfx_volume = max(0, sfx_volume - 0.05)

                elif event.key == pygame.K_UP:
                    sfx_volume = min(1, sfx_volume + 0.05)

                eat_sound.set_volume(sfx_volume)
                click_sound.set_volume(sfx_volume)
                gameover_sound.set_volume(sfx_volume)  

            if event.key == pygame.K_ESCAPE:

                if game_state in (PLAYING, COUNTDOWN, PAUSED, INSTRUCTIONS, SETTINGS, ACHIEVEMENTS_SCREEN):
                    game_state = MENU
                else:
                    running = False

            if game_state == PLAYING:

                if event.key == pygame.K_UP:
                    new_direction = (0, -CELL_SIZE)

                elif event.key == pygame.K_DOWN:
                    new_direction = (0, CELL_SIZE)

                elif event.key == pygame.K_LEFT:
                    new_direction = (-CELL_SIZE, 0)

                elif event.key == pygame.K_RIGHT:
                    new_direction = (CELL_SIZE, 0)

                else:
                    new_direction = next_direction

                if (new_direction[0] != -direction[0]
                    or new_direction[1] != -direction[1]
                ):
                    next_direction = new_direction

            elif game_state == MENU:

                if event.key == pygame.K_RETURN:
                    start_game()
            
            elif game_state == GAME_OVER:

                if event.key == pygame.K_r:
                    start_game()

                elif event.key == pygame.K_m:
                    game_state = MENU

         # Mouse clicks
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:
                if game_state == SETTINGS:

                    if music_slider.collidepoint(event.pos):
                        music_volume = (event.pos[0] - music_slider.x) / music_slider.width
                        music_volume = max(0, min(1, music_volume))
                        background_music.set_volume(music_volume)

                    elif sfx_slider.collidepoint(event.pos):
                        sfx_volume = (event.pos[0] - sfx_slider.x) / sfx_slider.width
                        sfx_volume = max(0, min(1, sfx_volume))

                        eat_sound.set_volume(sfx_volume)
                        click_sound.set_volume(sfx_volume)
                        gameover_sound.set_volume(sfx_volume)

                if game_state == MENU:

                    if play_button.collidepoint(event.pos):
                        start_game()

                    elif instructions_button.collidepoint(event.pos):
                        game_state = INSTRUCTIONS

                    elif achievements_button.collidepoint(event.pos):
                        game_state = ACHIEVEMENTS_SCREEN

                    elif settings_button.collidepoint(event.pos):
                        game_state = SETTINGS

                    elif quit_button.collidepoint(event.pos):
                        running = False
                    
                elif game_state == PAUSED:

                    if pause_menu_button.collidepoint(event.pos):
                         game_state = MENU
                
                elif game_state == SETTINGS:
                    if music_button.collidepoint(event.pos):

                        music_on = not music_on

                        if music_on:
                            background_music.play(loops=-1)
                        else:
                            background_music.stop()
                
                    elif easy_button.collidepoint(event.pos):
                            difficulty = "EASY"
                            MOVE_DELAY = EASY_SPEED

                    elif medium_button.collidepoint(event.pos):
                            difficulty = "MEDIUM"
                            MOVE_DELAY = MEDIUM_SPEED

                    elif hard_button.collidepoint(event.pos):
                            difficulty = "HARD"
                            MOVE_DELAY = HARD_SPEED

                    elif back_button.collidepoint(event.pos):
                            game_state = MENU

                elif game_state == INSTRUCTIONS:

                    if back_button.collidepoint(event.pos):
                        game_state = MENU

                elif game_state == ACHIEVEMENTS_SCREEN:

                    if back_button.collidepoint(event.pos):
                        game_state = MENU

                elif game_state == GAME_OVER:

                    if restart_button.collidepoint(event.pos):
                        start_game()

                    elif menu_button.collidepoint(event.pos):
                        game_state = MENU  
    
    # MENU SCREEN
    if game_state == MENU:

        draw_background()
        draw_glowing_title()

        draw_text(
            "Welcome to the arcade!",
            small_font, WHITE, WIDTH // 2, 205
        )

        draw_text(
            f"BEST SCORE: {high_score}",
            font, YELLOW, WIDTH // 2, 240
        )

        draw_button("PLAY GAME", play_button, mouse_pos)
        draw_button("INSTRUCTIONS", instructions_button, mouse_pos)
        draw_button("ACHIEVEMENTS", achievements_button, mouse_pos)
        draw_button("SETTINGS", settings_button, mouse_pos)
        draw_button("QUIT", quit_button, mouse_pos)

    # SETTINGS SCREEN
    elif game_state == SETTINGS:
        draw_background()
        draw_text("LEFT / RIGHT : MUSIC VOLUME",
            pygame.font.SysFont("Arial", 15),
            WHITE,WIDTH // 2,465
        )
        
        draw_text("DOWN / UP : SFX VOLUME",
            pygame.font.SysFont("Arial", 15),
            WHITE,WIDTH // 2,490
        )
        draw_text("SETTINGS",title_font,GREEN,WIDTH // 2,80)
    
        # Difficulty button colours
        easy_color = RED if difficulty == "EASY" else GREEN
        medium_color = RED if difficulty == "MEDIUM" else GREEN
        hard_color = RED if difficulty == "HARD" else GREEN

        draw_button("EASY", easy_button, mouse_pos, easy_color)
        draw_button("MEDIUM", medium_button, mouse_pos, medium_color)
        draw_button("HARD", hard_button, mouse_pos, hard_color)
        
        # Music toggle
        music_text = "MUSIC: ON" if music_on else "MUSIC: OFF"
        draw_button(music_text, music_button, mouse_pos)

        # Music volume
        draw_text(
            f"MUSIC VOLUME: {int(music_volume * 100)}%",
            small_font,WHITE,WIDTH // 2,290)

        pygame.draw.rect(screen, DARK_GREEN, music_slider)
        pygame.draw.rect(screen, GREEN, music_slider, 2)

        music_fill = int(music_volume * music_slider.width)
        pygame.draw.rect(screen,GREEN,
            (music_slider.x, music_slider.y, music_fill, music_slider.height)
        )

        # Sound effects volume
        draw_text(
            f"SFX VOLUME: {int(sfx_volume * 100)}%",
            small_font,WHITE,WIDTH // 2,380 )

        pygame.draw.rect(screen, DARK_GREEN, sfx_slider)
        pygame.draw.rect(screen, GREEN, sfx_slider, 2)

        sfx_fill = int(sfx_volume * sfx_slider.width)
        pygame.draw.rect(screen,GREEN,
            (sfx_slider.x, sfx_slider.y, sfx_fill, sfx_slider.height))

        # Back button
        draw_button("BACK TO MENU", back_button, mouse_pos)

    # INSTRUCTIONS SCREEN
    elif game_state == INSTRUCTIONS:

        draw_background()

        draw_text("HOW TO PLAY",title_font, GREEN, WIDTH // 2, 45)

        instruction_font = pygame.font.SysFont("Arial", 17)

        instructions = [
            ("MOVEMENT", "Use arrow keys to move the snake."),
            ("NORMAL FOOD", "Eat red food to earn 10 points."),
            ("SPECIAL FOOD", "Blue: +20 | Golden: +30 | Purple: +50"),
            ("BLUE POWER-UP", "SHIELD(Protects against one collision)"),
            ("GREEN POWER-UP", "SLOW MOTION(Reduces the snake's movement speed)"),
            ("YELLOW POWER-UP", "DOUBLE POINTS(Doubles points earned for 8 seconds)"),
            ("OBSTACLES", "Avoid purple blocks or Game Over!"),
            ("LEVELS", "Every 70 points, you advance a level."),
            ("ACHIEVEMENTS", "Complete challenges to unlock achievements."),
            ("PAUSE", "Press SPACE to pause or resume."),
            ("MENU", "Press ESC to return to the main menu.")
        ]

        y = 125

        for heading, description in instructions:

            draw_text(heading,pygame.font.SysFont("Arial", 15, bold=True),YELLOW,145,y)
            draw_text(description,pygame.font.SysFont("Arial", 14),WHITE,375,y)

            y += 38

        draw_button("BACK TO MENU", back_button, mouse_pos)

    # ACHIEVEMENTS SCREEN
    elif game_state == ACHIEVEMENTS_SCREEN:

        draw_background()

        draw_text("ACHIEVEMENTS", title_font,GREEN,WIDTH // 2,65)

        # Display all 15 achievements
        for index, (achievement_id, details) in enumerate(ACHIEVEMENTS.items()):

            emoji, name, description = details

            column = index % 3
            row = index // 3

            x = 20 + column * 190
            y = 130 + row * 75

            card = pygame.Rect(x, y, 180, 65)

            pygame.draw.rect(screen,
                (20, 35, 45),
                card,border_radius=8
            )

            pygame.draw.rect(screen,GREEN,card,2,border_radius=8)

            draw_text(
                f"{emoji} {name}",
                small_font,
                GREEN,
                card.centerx,
                y + 22
            )

            draw_text(
                description,
                pygame.font.SysFont("Arial", 11),
                WHITE,
                card.centerx,
                y + 47
            )

        draw_button("BACK TO MENU", back_button, mouse_pos)
        
     # COUNTDOWN SCREEN
    if game_state == COUNTDOWN:

        current_time = pygame.time.get_ticks()
        
        if current_time - countdown_start_time >= 1000:
            countdown_number -= 1
            countdown_start_time = current_time

        if countdown_number <= 0:
            game_state = PLAYING
            last_move = current_time
            game_start_time = current_time

        else:
            draw_background()

            draw_text(
                str(countdown_number),
                title_font, YELLOW,
                WIDTH // 2, HEIGHT // 2
            ) 

            draw_text(
                "Get Ready!",
                font, WHITE,
                WIDTH // 2, 
                200
            )

    # PLAYING SCREEN
    if game_state == PLAYING:
        
        # Independent power-up expiration
        current_time = pygame.time.get_ticks()

        if shield_active and current_time >= shield_end_time:
            shield_active = False

        if slow_active and current_time >= slow_end_time:
            slow_active = False

        if double_active and current_time >= double_end_time:
            double_active = False

        # Spawn special food randomly
        if special_food is None and current_time >= next_special_food_time:
            special_food_type = random.choice(list(SPECIAL_FOODS.keys()))
            special_food = create_special_food(snake, food)
            special_food_time = current_time
            next_special_food_time = current_time + random.randint(15000, 25000)

               # Remove uncollected power-up after 8 seconds
        if powerup is not None:
            if current_time - powerup_time >= POWERUP_SPAWN_DURATION:
                powerup = None
                powerup_type = None
                next_powerup_spawn_time = current_time + POWERUP_COOLDOWN

        # Spawn power-up independently
        if powerup is None and current_time >= next_powerup_spawn_time and random.random() < 0.02:
            powerup_type = random.choice(list(POWERUPS.keys()))

            while True:
                new_powerup = (
                    random.randrange(0, WIDTH, CELL_SIZE),
                    random.randrange(100, HEIGHT, CELL_SIZE)
                )

                if (
                    new_powerup not in snake
                    and new_powerup != food
                    and new_powerup != special_food
                    and new_powerup not in OBSTACLES
                ):
                    powerup = new_powerup
                    break

            powerup_time = current_time

        # Remove special food after 6 seconds
        if special_food is not None:

            if current_time - special_food_time >= SPECIAL_FOOD_DURATION:

                special_food = None
                special_food_type = None

                next_special_food_time = current_time + random.randint(15000, 25000)
            
        # Survivor achievement
        if current_time - game_start_time >= 120000:
            unlock_achievement("survivor")

        current_move_delay = MOVE_DELAY

        if slow_active:
            current_move_delay = MOVE_DELAY * 2

        if current_time - last_move >= current_move_delay:

            last_move = current_time
            direction = next_direction

            head_x, head_y = snake[0]

            new_head = (
                head_x + direction[0],
                head_y + direction[1]
            )

            eating = new_head == food

            eating_special = (
                special_food is not None
                and new_head == special_food
            )
            eating_powerup = (
                powerup is not None
                and new_head == powerup
            )

            will_grow = eating or eating_special
            # Wall collision
            wall_collision = (
                new_head[0] < 0 or new_head[0] >= WIDTH
                or new_head[1] < 0 or new_head[1] >= HEIGHT
            )

            # Self collision
            self_collision = new_head in (snake if will_grow else snake[:-1])

            # Obstacle collision
            obstacle_collision = new_head in OBSTACLES

            if wall_collision or self_collision or obstacle_collision:
                if shield_active:
                    shield_active = False
                    active_powerup = None

                    # Find a safe direction to continue moving
                    safe_direction = None

                    possible_directions = [
                        (-direction[1], direction[0]),
                        (direction[1], -direction[0]),
                        (-direction[0], -direction[1])
                    ]

                    for test_direction in possible_directions:
                        test_head = (
                            snake[0][0] + test_direction[0],
                            snake[0][1] + test_direction[1]
                        )

                        if (
                            0 <= test_head[0] < WIDTH
                            and 0 <= test_head[1] < HEIGHT
                            and test_head not in snake[1:]
                        ):
                            safe_direction = test_direction
                            break

                    if safe_direction is not None:
                        direction = safe_direction
                        next_direction = safe_direction
                    else:
                        finish_game()

                else:
                    finish_game()

            else:
                snake.insert(0, new_head)
                
                if eating:
                    points = 10

                    if double_active:
                        points *= 2

                    score += points
                    foods_eaten += 1

                    # Food achievements
                    if foods_eaten >= 1:
                        unlock_achievement("first_bite")

                    if foods_eaten >= 10:
                        unlock_achievement("food_10")

                    if foods_eaten >= 25:
                        unlock_achievement("food_25")

                    if foods_eaten >= 50:
                        unlock_achievement("food_50")

                    if foods_eaten >= 100:
                        unlock_achievement("food_100")

                    # Score achievements
                    if score >= 50:
                        unlock_achievement("getting_started")

                    if score >= 100:
                        unlock_achievement("100_club")

                    if score >= 200:
                        unlock_achievement("score_hunter")

                    if score >= 350:
                        unlock_achievement("snake_master")

                    if score >= 500:
                        unlock_achievement("legendary_snake")

                    new_level = (score // LEVEL_SCORE_GAP) + 1

                    if new_level > level:
                        level = new_level
                        # Activate Boss Level
                        if level == BOSS_LEVEL:
                            boss_active = True
                            boss_health = BOSS_MAX_HEALTH

                        # Change maze according to level
                        if level <= 5:
                            OBSTACLES = MAZE_LEVELS[level]
                        else:
                            OBSTACLES = generate_random_maze()
                        # Prevent food from remaining inside new obstacles
                        if food in OBSTACLES:
                            food = create_food(snake)

                        # Remove special food if it overlaps an obstacle
                        if special_food in OBSTACLES:
                            special_food = None
                            special_food_type = None

                        # Remove power-up if it overlaps an obstacle
                        if powerup in OBSTACLES:
                            powerup = None
                            powerup_type = None

                        if level >= 3:
                            unlock_achievement("level_3")

                        if level >= 5:
                            unlock_achievement("level_5")

                        if level >= 10:
                            unlock_achievement("level_10")

                        MOVE_DELAY = max(60, MEDIUM_SPEED - (level - 1) * 10)

                        level_up_message = f"LEVEL {level} UNLOCKED!"
                        level_up_time = pygame.time.get_ticks()

                    eat_sound.play()
                    food = create_food(snake)

                elif eating_special:
                    points = SPECIAL_FOODS[special_food_type]["points"]
                    # Boss damage
                    if boss_active:
                        boss_health -= 20
                        boss_health = max(0, boss_health)
                        if boss_health == 0:
                            boss_active = False
                            boss_victory_message = True
                            boss_victory_time = pygame.time.get_ticks()
                    if double_active:
                        points *= 2

                    score += points

                    eat_sound.play()

                    special_food = None
                    special_food_type = None
                    special_food_time = 0

                    next_special_food_time = pygame.time.get_ticks() + random.randint(15000, 25000)
                elif eating_powerup:
                    current_time = pygame.time.get_ticks()

                    if powerup_type == "shield":
                        shield_active = True
                        shield_end_time = current_time + POWERUP_DURATION

                    elif powerup_type == "slow":
                        slow_active = True
                        slow_end_time = current_time + POWERUP_DURATION

                    elif powerup_type == "double":
                        double_active = True
                        double_end_time = current_time + POWERUP_DURATION

                    powerup = None
                    powerup_type = None

                    eat_sound.play()
                else:
                    snake.pop()
            
        draw_background()
        # Draw obstacles
        for obstacle in OBSTACLES:
            pygame.draw.rect(
                screen,
                OBSTACLE_COLOR,
                (obstacle[0], obstacle[1], CELL_SIZE, CELL_SIZE),
                border_radius=4
            )

            pygame.draw.rect(
                screen,
                WHITE,
                (obstacle[0], obstacle[1], CELL_SIZE, CELL_SIZE),
                1,
                border_radius=4
            )

        def draw_special_food(position, food_type):

            x = position[0] + CELL_SIZE // 2
            y = position[1] + CELL_SIZE // 2

            color = SPECIAL_FOODS[food_type]["color"]

            pygame.draw.circle(screen, color, (x, y), 14)
            pygame.draw.circle(screen, WHITE, (x, y), 8)
            pygame.draw.circle(screen, color, (x, y), 5)

        draw_food(food)
        
        if special_food is not None:
            draw_special_food(special_food, special_food_type)

        # Draw power-up
        if powerup is not None:
            powerup_color = POWERUPS[powerup_type]["color"]

            pygame.draw.circle(
                screen,
                powerup_color,
                (powerup[0] + CELL_SIZE // 2,
                powerup[1] + CELL_SIZE // 2),
                CELL_SIZE // 2
            )

        draw_snake(snake, direction)

        draw_text(
            f"SCORE: {score}",
            font, YELLOW, 90, 25
        ) 
        # Boss Health Bar
        if boss_active:
            boss_text = font.render("BOSS", True, (255, 60, 60))
            screen.blit(boss_text, (220, 105))
                
            pygame.draw.rect(screen, (70, 20, 20), (220, 135, 160, 15))
                
            pygame.draw.rect(screen,(255, 50, 50),(220, 135, int(160 * boss_health / BOSS_MAX_HEALTH), 15)
                        )
        # Boss Victory Message
        if boss_victory_message:
            victory_text = title_font.render(
                "BOSS DEFEATED!",
                True,
                YELLOW
            )

            screen.blit(
                victory_text,
                victory_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            )      

        draw_text(
            f"LEVEL: {level}",
            font, RED, 90, 55
        )

        draw_text(
            f"BEST: {high_score}",
            small_font, WHITE, 300, 25
        )

        draw_text(
            "ESC: MENU",
            small_font, WHITE, 510, 25
        )
    # LEVEL UP MESSAGE
    if level_up_message and pygame.time.get_ticks() - level_up_time < 2000:

        draw_text(
            level_up_message,
            title_font,
            YELLOW,
            WIDTH // 2,
            HEIGHT // 2
        )
        
    # GAME OVER SCREEN
    if game_state == GAME_OVER:

        draw_background()

        draw_text(
            "GAME OVER!",
            title_font, RED,
            WIDTH // 2, 160
        )

        draw_text(
            f"Your Score: {score}",
            font, YELLOW,
            WIDTH // 2, 265
        )

        draw_text(
            f"Best Score: {high_score}",
            font, DARK_GREEN,
            WIDTH // 2, 300
        )

        draw_button("RESTART", restart_button, mouse_pos)
        draw_button("MAIN MENU", menu_button, mouse_pos)

    # PAUSED SCREEN
    if game_state == PAUSED:

        draw_background()

        draw_text(
            "PAUSED",
            title_font,
            YELLOW,
            WIDTH // 2,
            230
        )

        draw_text(
            "Press SPACE to Resume",
            font,
            WHITE,
            WIDTH // 2,
            300
        )

        draw_button(
            "MAIN MENU",
            pause_menu_button,
            mouse_pos
        )

    # Achievement notification
    if achievement_message and pygame.time.get_ticks() - achievement_time < 2000:
        popup_rect = pygame.Rect(30, 85, 540, 50)
        popup_font = pygame.font.SysFont("Arial", 16, bold=True)

        pygame.draw.rect(screen, (10, 80, 45), popup_rect, border_radius=12)
        pygame.draw.rect(screen, GREEN, popup_rect, 2, border_radius=12
        )
        message_surface = popup_font.render(
            achievement_message, True, WHITE
        )

        message_rect = message_surface.get_rect(
            center=popup_rect.center
        )

        screen.blit(message_surface, message_rect)

    pygame.display.update()

    clock.tick(60)

pygame.quit()
sys.exit()