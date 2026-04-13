import pygame
import random
import os

pygame.init()

# Constants
SCREEN_WIDTH, SCREEN_HEIGHT = 400, 600
BIRD_WIDTH, BIRD_HEIGHT = 50, 50
NAIL_WIDTH, NAIL_HEIGHT = 40, 150
NAIL_GAP = 200
GRAVITY = 0.3
JUMP_HEIGHT = -6
JUMP_DELAY = 100  # Time delay in milliseconds between bird jumps
HIGHSCORE_FILE = "highscore.txt"

# Colors
PINK1 = (255, 192, 203)
PINK2 = (255, 182, 193)
PINK3 = (255, 153, 204)
PINK4 = (255, 105, 180)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Initialize the display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Nails - Thandeka's World")

clock = pygame.time.Clock()

def draw_girl(x, y):
    pygame.draw.circle(screen, PINK2, (x + BIRD_WIDTH//2, y + BIRD_HEIGHT//2), BIRD_WIDTH//2)
    pygame.draw.rect(screen, PINK3, (x + BIRD_WIDTH//2 - BIRD_WIDTH//6, y + BIRD_HEIGHT//2, BIRD_WIDTH//3, BIRD_HEIGHT//2))
    pygame.draw.circle(screen, BLACK, (x + BIRD_WIDTH//3, y + BIRD_HEIGHT//3), BIRD_WIDTH//6)
    pygame.draw.circle(screen, BLACK, (x + 2*BIRD_WIDTH//3, y + BIRD_HEIGHT//3), BIRD_WIDTH//6)

def draw_nail(x, height):
    pygame.draw.rect(screen, PINK3, (x, 0, NAIL_WIDTH, height))
    pygame.draw.rect(screen, PINK3, (x, height + NAIL_GAP, NAIL_WIDTH, SCREEN_HEIGHT - height - NAIL_GAP))

def is_collision(nail_x, nail_height, girl_x, girl_y):
    # Check if any corner of the girl is inside the pillar area
    return (girl_x < nail_x + NAIL_WIDTH and girl_x + BIRD_WIDTH > nail_x and
            (girl_y < nail_height or girl_y + BIRD_HEIGHT > nail_height + NAIL_GAP))

def read_highscore():
    if not os.path.exists(HIGHSCORE_FILE):
        return 0
    with open(HIGHSCORE_FILE, "r") as file:
        try:
            highscore = int(file.read())
        except ValueError:
            highscore = 0
    return highscore

def write_highscore(score):
    with open(HIGHSCORE_FILE, "w") as file:
        file.write(str(score))

def show_game_over(score):
    font_game_over = pygame.font.Font(None, 50)
    game_over_text = font_game_over.render("Game Over", True, BLACK)
    screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, SCREEN_HEIGHT // 3))

    font_score = pygame.font.Font(None, 36)
    score_text = font_score.render(f"Your Score: {score}", True, BLACK)
    screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2))

    pygame.display.update()

    pygame.time.delay(2000)  # Pause for 2 seconds before restarting

def draw_play_button():
    font_play_button = pygame.font.Font(None, 36)
    play_button_text = font_play_button.render("Click to Play", True, BLACK)
    screen.blit(play_button_text, (SCREEN_WIDTH // 2 - play_button_text.get_width() // 2, SCREEN_HEIGHT // 2))

def draw_restart_button():
    font_restart_button = pygame.font.Font(None, 36)
    restart_button_text = font_restart_button.render("Click to Restart", True, BLACK)
    screen.blit(restart_button_text, (SCREEN_WIDTH // 2 - restart_button_text.get_width() // 2, SCREEN_HEIGHT // 2 + 50))

def main():
    def reset_game():
        nonlocal girl_y, girl_velocity, last_jump_time, nails, score, checkpoint_passed, game_over, game_started

        girl_y = SCREEN_HEIGHT // 2
        girl_velocity = 0
        last_jump_time = 0

        nails = [{"x": SCREEN_WIDTH, "height": random.randint(100, SCREEN_HEIGHT - NAIL_GAP - 100)}]

        score = 0
        checkpoint_passed = False

        game_over = False
        game_started = False

    girl_x = 100
    girl_y = SCREEN_HEIGHT // 2
    girl_velocity = 0
    last_jump_time = 0

    nails = [{"x": SCREEN_WIDTH, "height": random.randint(100, SCREEN_HEIGHT - NAIL_GAP - 100)}]

    score = 0
    highscore = read_highscore()

    checkpoint_passed = False

    game_over = False
    game_started = False

    while not game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = True

            if not game_started and event.type == pygame.MOUSEBUTTONDOWN:
                game_started = True

            if game_started and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    # Girl jump with delay
                    if pygame.time.get_ticks() - last_jump_time > JUMP_DELAY:
                        girl_velocity = JUMP_HEIGHT
                        last_jump_time = pygame.time.get_ticks()

        if not game_started:
            # Display the play button
            screen.fill(PINK1)
            draw_play_button()
            pygame.display.update()
            continue

        # Move the girl
        girl_velocity += GRAVITY
        girl_y += girl_velocity

        # Generate new nails
        if nails[-1]["x"] < SCREEN_WIDTH - SCREEN_WIDTH // 2:
            nails.append({"x": SCREEN_WIDTH, "height": random.randint(100, SCREEN_HEIGHT - NAIL_GAP - 100)})

        # Move nails to the left
        for nail in nails:
            nail["x"] -= 3

        # Remove off-screen nails
        nails = [nail for nail in nails if nail["x"] > -NAIL_WIDTH]

        # Check for collisions
        for nail in nails:
            if is_collision(nail["x"], nail["height"], girl_x, girl_y) or girl_y > SCREEN_HEIGHT - BIRD_HEIGHT:
                game_over = True

            # Check if girl passed the checkpoint
            if not checkpoint_passed and nail["x"] + NAIL_WIDTH < girl_x:
                score += 1
                checkpoint_passed = True

        # Reset the checkpoint_passed flag
        if nails[0]["x"] + NAIL_WIDTH < girl_x:
            checkpoint_passed = False

        # Clear the screen
        screen.fill(PINK1)

        # Draw nails
        for nail in nails:
            draw_nail(nail["x"], nail["height"])

        # Draw the girl
        draw_girl(girl_x, girl_y)

        # Display score
        font = pygame.font.Font(None, 36)
        score_text = font.render(f"Score: {score}", True, BLACK)
        screen.blit(score_text, (10, 10))

        # Display highscore
        highscore_text = font.render(f"Highscore: {highscore}", True, BLACK)
        screen.blit(highscore_text, (10, 50))

        if game_over:
            # Draw restart button
            draw_restart_button()

        # Update the display
        pygame.display.update()
        clock.tick(60)

    # Save the highscore
    if score > highscore:
        highscore = score
        write_highscore(highscore)

    while game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                reset_game()
                game_over = False

    pygame.quit()

if __name__ == "__main__":
    main()
 

