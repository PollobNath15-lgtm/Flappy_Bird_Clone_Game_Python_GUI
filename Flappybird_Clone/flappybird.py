import pygame
import random
import sys
pygame.init()

WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Clone")

# NOW load images
pipe_width = 60
pipe_gap = 150
pipe_speed = 3

pipe_raw = pygame.image.load("pipe.png").convert_alpha()

# Crop the useful part (adjust these numbers if needed)
pipe_cropped = pipe_raw.subsurface((150, 0, 60, pipe_raw.get_height()))

# Resize to fit your game
pipe_img = pygame.transform.scale(pipe_cropped, (pipe_width, 400))

pipe_top_img = pygame.transform.flip(pipe_img, False, True)

bird_img = pygame.image.load("bird.png").convert_alpha()
bird_img = pygame.transform.scale(bird_img, (40, 40))

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 40)

WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
BLUE = (135, 206, 250)
RED = (200, 0, 0)

# Bird
bird_x = 80
bird_radius = 15

# Game variables
gravity = 0.4
jump_strength = -8

# Pipes


def reset_game():
    return {
        "bird_y": HEIGHT // 2,
        "velocity": 0,
        "pipes": [],
        "frame": 0
    }

game_data = reset_game()
state = "start"

def create_pipe():
    height = random.randint(100, 400)
    return {"x": WIDTH, "top": height, "bottom": height + pipe_gap}

def draw_pipes(pipes):
    for pipe in pipes:
        # Top pipe (flipped)
        top_y = pipe["top"] - pipe_img.get_height()
        screen.blit(pipe_top_img, (pipe["x"], top_y))

        # Bottom pipe
        screen.blit(pipe_img, (pipe["x"], pipe["bottom"]))

def move_pipes(pipes):
    for pipe in pipes:
        pipe["x"] -= pipe_speed
    return [p for p in pipes if p["x"] > -pipe_width]

def check_collision(bird_y, pipes):
    bird_rect = pygame.Rect(bird_x, int(bird_y), 40, 40)

    for pipe in pipes:
        top_rect = pygame.Rect(pipe["x"], 0, pipe_width, pipe["top"])
        bottom_rect = pygame.Rect(pipe["x"], pipe["bottom"], pipe_width, HEIGHT)

        if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bottom_rect):
            return True

    if bird_y <= 0 or bird_y >= HEIGHT:
        return True

    return False

def draw_text(text, x, y):
    img = font.render(text, True, WHITE)
    screen.blit(img, (x, y))

def draw_button(text, rect):
    pygame.draw.rect(screen, RED, rect)
    label = font.render(text, True, WHITE)
    screen.blit(label, (rect.x + 10, rect.y + 10))

# Button
retry_button = pygame.Rect(WIDTH//2 - 80, HEIGHT//2, 160, 50)

running = True
while running:
    screen.fill(BLUE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if state == "start":
                state = "playing"
                game_data = reset_game()
            elif state == "playing":
                game_data["velocity"] = jump_strength

        if event.type == pygame.MOUSEBUTTONDOWN:
            if state == "start":
                state = "playing"
                game_data = reset_game()
            elif state == "game_over":
                if retry_button.collidepoint(event.pos):
                    state = "start"

    # GAME STATES
    if state == "start":
        draw_text("Tap to Start", WIDTH//2 - 100, HEIGHT//2)

    elif state == "playing":
        # Bird physics
        game_data["velocity"] += gravity
        game_data["bird_y"] += game_data["velocity"]

        # Pipes
        if game_data["frame"] % 90 == 0:
            game_data["pipes"].append(create_pipe())

        game_data["pipes"] = move_pipes(game_data["pipes"])

        # Draw
        screen.blit(bird_img, (bird_x, int(game_data["bird_y"])))
        draw_pipes(game_data["pipes"])

        # Collision
        if check_collision(game_data["bird_y"], game_data["pipes"]):
            state = "game_over"

        game_data["frame"] += 1

    elif state == "game_over":
        draw_text("Game Over", WIDTH//2 - 90, HEIGHT//2 - 60)
        draw_button("Try Again", retry_button)

    pygame.display.update()
    clock.tick(60)