# Gradient pixel text "VIORA" (like your GEMINI image)
# Works in most modern terminals that support ANSI colors (e.g., macOS, Linux, VSCode terminal)

from colorama import init
import sys

init()

def rgb(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"

def gradient_color(x, width):
    # Gradient from cyan -> purple -> pink
    ratio = x / width
    if ratio < 0.5:
        # cyan (0,255,255) to purple (150,0,255)
        r = int(0 + (150 - 0) * (ratio * 2))
        g = int(255 - (255 * (ratio * 2)))
        b = 255
    else:
        # purple (150,0,255) to pink (255,100,180)
        r = int(150 + (105 * ((ratio - 0.5) * 2)))
        g = int(0 + (100 * ((ratio - 0.5) * 2)))
        b = int(255 - (75 * ((ratio - 0.5) * 2)))
    return rgb(r, g, b)

# Block pixel pattern for "VIORA" (custom styled)
VIORA = [
    "██╗██╗ ██████╗ ██████╗  █████╗ ",
    "██║██║██╔════╝██╔════╝ ██╔══██╗",
    "██║██║██║     ██║  ███╗███████║",
    "██║██║██║     ██║   ██║██╔══██║",
    "██║██║╚██████╗╚██████╔╝██║  ██║",
    "╚═╝╚═╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═╝"
]

width = len(VIORA[0])

for line in VIORA:
    for i, ch in enumerate(line):
        sys.stdout.write(gradient_color(i, width) + ch)
    print("\033[0m")  # reset color
