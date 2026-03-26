import pygame
import sys
import time
import re
import argparse
import tkinter as tk
from tkinter import filedialog, simpledialog

# -----------------------------
# Config
# -----------------------------
WIDTH, HEIGHT = 800, 300
BG_COLOR = (20, 20, 20)
TEXT_COLOR = (230, 230, 230)
ANCHOR_COLOR = (255, 80, 80)
FONT_SIZE = 64
UI_FONT_SIZE = 20
FONT_NAME = None  # default system font

# -----------------------------
# Dialog (NEW)
# -----------------------------
def get_user_config():
    root = tk.Tk()
    root.withdraw()  # Hide main window

    # File picker
    file_path = filedialog.askopenfilename(
        title="Select text file",
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )

    if not file_path:
        print("No file selected. Exiting.")
        sys.exit()

    # WPM input
    wpm = simpledialog.askinteger(
        "Set WPM",
        "Enter starting WPM:",
        initialvalue=300,
        minvalue=50,
        maxvalue=2000
    )

    if wpm is None:
        print("No WPM set. Exiting.")
        sys.exit()

    root.destroy()
    return file_path, wpm


# -----------------------------
# Helpers
# -----------------------------
def load_words(path):
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()

    tokens = re.findall(r"\w+[.,;:!?]?", text)
    return tokens


def get_anchor_index(word):
    l = len(word)
    if l <= 1:
        return 0
    elif l <= 5:
        return 1
    elif l <= 9:
        return 2
    elif l <= 13:
        return 3
    else:
        return 4


def get_delay(word, wpm, prev_word=None):
    base = 60.0 / wpm

    if word[-1] in {'.', '!', '?'}:
        return base * 2.6
    if word[-1] == ',':
        return base * 1.8
    if word[-1] in {';', ':'}:
        return base * 2.0

    if prev_word and prev_word[-1] in {'.', '!', '?'}:
        return base * 1.3

    if len(word) > 8:
        return base * 1.2

    return base


def render_word(surface, font, word):
    anchor_idx = min(get_anchor_index(word), len(word) - 1)

    pre = word[:anchor_idx]
    anchor = word[anchor_idx]
    post = word[anchor_idx + 1:]

    pre_surf = font.render(pre, True, TEXT_COLOR)
    anchor_surf = font.render(anchor, True, ANCHOR_COLOR)
    post_surf = font.render(post, True, TEXT_COLOR)

    anchor_x = WIDTH // 2
    y = (HEIGHT - font.get_height()) // 2

    anchor_w = anchor_surf.get_width()
    pre_w = pre_surf.get_width()

    anchor_pos_x = anchor_x - anchor_w // 2
    pre_pos_x = anchor_pos_x - pre_w
    post_pos_x = anchor_pos_x + anchor_w

    surface.blit(pre_surf, (pre_pos_x, y))
    surface.blit(anchor_surf, (anchor_pos_x, y))
    surface.blit(post_surf, (post_pos_x, y))


def render_ui(surface, ui_font, wpm, index, total, paused):
    status = "PAUSED" if paused else "PLAYING"
    text = f"WPM: {wpm} | {index+1}/{total} | {status}"
    surf = ui_font.render(text, True, (180, 180, 180))
    surface.blit(surf, (10, HEIGHT - 30))


# -----------------------------
# Main loop
# -----------------------------
def main(file_path, start_wpm):
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("PySpeedRead")

    font = pygame.font.Font(FONT_NAME, FONT_SIZE)
    ui_font = pygame.font.Font(FONT_NAME, UI_FONT_SIZE)

    words = load_words(file_path)
    index = 0

    wpm = start_wpm
    paused = False

    last_time = time.time()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_RIGHT:
                    index = min(index + 1, len(words) - 1)
                elif event.key == pygame.K_LEFT:
                    index = max(index - 1, 0)
                elif event.key == pygame.K_UP:
                    wpm += 50
                elif event.key == pygame.K_DOWN:
                    wpm = max(50, wpm - 50)

        now = time.time()

        if not paused and words:
            prev_word = words[index - 1] if index > 0 else None
            delay = get_delay(words[index], wpm, prev_word)
            if now - last_time >= delay:
                index += 1
                last_time = now
                if index >= len(words):
                    index = len(words) - 1
                    paused = True

        screen.fill(BG_COLOR)

        if words:
            render_word(screen, font, words[index])
            render_ui(screen, ui_font, wpm, index, len(words), paused)

        pygame.display.flip()


# -----------------------------
# Entry point
# -----------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PySpeedRead - fast word reader")
    parser.add_argument("--file", help="Path to text file")
    parser.add_argument("--wpm", type=int, help="Starting words per minute")

    args = parser.parse_args()

    if args.file and args.wpm:
        file_path = args.file
        wpm = args.wpm
    else:
        file_path, wpm = get_user_config()

    main(file_path, wpm)
