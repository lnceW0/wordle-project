import random
import pygame
import sys
from letter_state import LetterState
from wordle import Wordle
from words import word_list
from dictionary import dictionary


dictionary = [word.upper() for word in dictionary]
word_list = [word.upper() for word in word_list]

ICON = pygame.image.load("assets/Icon.png")
BG          = (18,  18,  18)
TILE_EMPTY  = (30,  30,  30)
TILE_BORDER = (58,  58,  60)
TILE_FILLED = (40,  40,  40)
GREEN       = (83,  141, 78)
YELLOW      = (181, 159, 59)
GREY        = (58,  58,  60)
WHITE       = (255, 255, 255)
OFF_WHITE   = (200, 200, 200)
KEY_BG      = (50,  50,  50)
KEY_TEXT    = (255, 255, 255)
MSG_GREEN   = (83,  141, 78)
MSG_RED     = (200, 60,  60)
 
TILE_SIZE   = 62
TILE_GAP    = 6
COLS        = 5
ROWS        = 6
BOARD_W     = COLS * TILE_SIZE + (COLS - 1) * TILE_GAP
BOARD_H     = ROWS * TILE_SIZE + (ROWS - 1) * TILE_GAP
WIN_W       = 520
WIN_H       = 720
BOARD_X     = (WIN_W - BOARD_W) // 2
BOARD_Y     = 80
 
KEY_ROWS    = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
KEY_W, KEY_H, KEY_GAP = 38, 42, 5

def tile_rect(row: int, col: int) -> pygame.Rect:
    x = BOARD_X + col * (TILE_SIZE + TILE_GAP)
    y = BOARD_Y + row * (TILE_SIZE + TILE_GAP)
    return pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
 
 
def draw_rounded_rect(surf, color, rect, radius=6, border=0, border_color=None):
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border:
        pygame.draw.rect(surf, border_color or color, rect, border, border_radius=radius)
 
 
def letter_color(state: LetterState):
    if state.is_in_position:
        return GREEN
    if state.is_in_word:
        return YELLOW
    return GREY
 

def main():
    pygame.init()
    pygame.key.set_repeat(300, 50)
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_icon(ICON)
    pygame.display.set_caption("Wordle")
    clock = pygame.time.Clock()
 
    # Fonts
    try:
        font_title  = pygame.font.SysFont("FreeSans", 32, bold=True)
        font_tile   = pygame.font.SysFont("FreeSans", 30, bold=True)
        font_key    = pygame.font.SysFont("FreeSans", 16, bold=True)
        font_msg    = pygame.font.SysFont("FreeSans", 20, bold=True)
    except Exception:
        font_title = font_tile = font_key = font_msg = pygame.font.Font("FreeSans", 28)
 
    # Game state
    correct_word = random.choice(word_list)
    game         = Wordle(correct_word)
    current_input = ""
    message       = ""
    message_color = WHITE
    message_timer  = 0       # frames remaining to show message
    revealed       = []      # list of guess results (list of LetterState)
    game_over      = False
 
    # Keyboard color tracking
    key_colors: dict[str, tuple] = {}
 
    def show_message(text, color = WHITE, duration=120):
        nonlocal message, message_color, message_timer
        message, message_color, message_timer = text, color, duration
 
    def submit_guess():
        nonlocal current_input, game_over
        word = current_input.upper()
 
        if len(word) != Wordle.WORD_LENGTH:
            show_message(f"Word must be {Wordle.WORD_LENGTH} letters!", MSG_RED)
            return
        if word not in dictionary:
            show_message("Not in word list!", MSG_RED)
            return
 
        result = game.guess(word)
        game.attempt(word)
        revealed.append(result)
 
        # Update keyboard colors
        for ls in result:
            c = ls.character
            new_col = letter_color(ls)
            existing = key_colors.get(c)
            # Priority: green > yellow > grey
            if existing == GREEN:
                pass
            elif new_col == GREEN or existing is None:
                key_colors[c] = new_col
            elif existing == YELLOW and new_col != GREEN:
                pass
            else:
                key_colors[c] = new_col
 
        current_input = ""
 
        if game.is_solved:
            show_message("Brilliant!", MSG_GREEN, 300)
            game_over = True
        elif not game.can_attempt:
            show_message(f"The word was {correct_word}", MSG_RED, 400)
            game_over = True
 
    # Game loop
    while True:
        clock.tick(60)
 
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
 
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_RETURN:
                    submit_guess()
                elif event.key == pygame.K_BACKSPACE:
                    current_input = current_input[:-1]
                elif event.unicode.isalpha() and len(current_input) < Wordle.WORD_LENGTH:
                    current_input += event.unicode.upper()
 
            # Restart on R after game over
            if event.type == pygame.KEYDOWN and game_over:
                if event.key == pygame.K_r:
                    main(); return
 
        # Draw 
        screen.fill(BG)
 
        # Title
        title_surf = font_title.render("WORDLE", True, WHITE)
        screen.blit(title_surf, (WIN_W // 2 - title_surf.get_width() // 2, 24))
 
        # Thin separator line
        pygame.draw.line(screen, TILE_BORDER, (40, 68), (WIN_W - 40, 68), 1)
 
        # Board tiles
        current_row = len(revealed)
        for row in range(ROWS):
            for col in range(COLS):
                rect = tile_rect(row, col)
 
                if row < len(revealed):
                    # Revealed row — colored
                    ls = revealed[row][col]
                    draw_rounded_rect(screen, letter_color(ls), rect, radius=4)
                    ch_surf = font_tile.render(ls.character, True, WHITE)
                    screen.blit(ch_surf, ch_surf.get_rect(center=rect.center))
 
                elif row == current_row and not game_over:
                    # Active row being typed
                    if col < len(current_input):
                        draw_rounded_rect(screen, TILE_FILLED, rect, radius=4)
                        draw_rounded_rect(screen, BG, rect, radius=4, border=2, border_color=OFF_WHITE)
                        ch_surf = font_tile.render(current_input[col], True, WHITE)
                        screen.blit(ch_surf, ch_surf.get_rect(center=rect.center))
                    else:
                        draw_rounded_rect(screen, TILE_EMPTY, rect, radius=4)
                        draw_rounded_rect(screen, BG, rect, radius=4, border=2, border_color=TILE_BORDER)
 
                else:
                    # Future empty row
                    draw_rounded_rect(screen, TILE_EMPTY, rect, radius=4)
                    draw_rounded_rect(screen, BG, rect, radius=4, border=2, border_color=TILE_BORDER)
 
        # Keyboard
        kb_total_y = BOARD_Y + BOARD_H + 28
        for ri, row_keys in enumerate(KEY_ROWS):
            row_w = len(row_keys) * (KEY_W + KEY_GAP) - KEY_GAP
            start_x = (WIN_W - row_w) // 2
            for ci, ch in enumerate(row_keys):
                kx = start_x + ci * (KEY_W + KEY_GAP)
                ky = kb_total_y + ri * (KEY_H + KEY_GAP)
                krect = pygame.Rect(kx, ky, KEY_W, KEY_H)
                kcolor = key_colors.get(ch, KEY_BG)
                draw_rounded_rect(screen, kcolor, krect, radius=4)
                ks = font_key.render(ch, True, KEY_TEXT)
                screen.blit(ks, ks.get_rect(center=krect.center))
 
        # Message
        if message_timer > 0:
            msg_surf = font_msg.render(message, True, message_color)
            mx = WIN_W // 2 - msg_surf.get_width() // 2
            my = BOARD_Y + BOARD_H + 18 + 3 * (KEY_H + KEY_GAP) + 16
            screen.blit(msg_surf, (mx, my))
            message_timer -= 1
 
        # Game over hint
        if game_over and message_timer == 0:
            hint = font_msg.render("Press R to play again!", True, TILE_BORDER)
            screen.blit(hint, (WIN_W // 2 - hint.get_width() // 2,
                                BOARD_Y + BOARD_H + 18 + 3 * (KEY_H + KEY_GAP) + 16))
 
        pygame.display.flip()
 
 
if __name__ == "__main__":
    main()