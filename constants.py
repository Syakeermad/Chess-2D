import os
import sys

# ============================================================
# WINDOW
# ============================================================

BOARD_SIZE = 800
SIDE_PANEL_WIDTH = 280

WIDTH = BOARD_SIZE + SIDE_PANEL_WIDTH
HEIGHT = BOARD_SIZE

SQUARE_SIZE = BOARD_SIZE // 8

# ============================================================
# COLORS
# ============================================================

LIGHT_SQUARE = (240, 217, 181)
DARK_SQUARE = (181, 136, 99)

board_themes = {

    "WOOD": (
        (240, 217, 181),
        (181, 136, 99)
    ),

    "BLUE": (
        (222, 227, 230),
        (100, 140, 170)
    ),

    "GREEN": (
        (235, 236, 208),
        (119, 149, 86)
    )
}

theme_order = [
    "WOOD",
    "BLUE",
    "GREEN"
]

PANEL_COLOR = (30, 30, 30)
MENU_COLOR = (25, 25, 30)

BUTTON_COLOR = (65, 65, 70)
BUTTON_HOVER = (90, 90, 95)
BUTTON_ACTIVE = (110, 110, 115)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

GREEN = (80, 180, 100)
RED = (210, 80, 80)
YELLOW = (240, 210, 80)
GRAY = (170, 170, 170)

SELECTED_COLOR = (246, 246, 105)
LAST_MOVE_COLOR = (210, 190, 70)
MOVE_COLOR = (80, 170, 90)
CAPTURE_COLOR = (210, 80, 80)

INPUT_COLOR = (45, 45, 50)
INPUT_ACTIVE = (65, 65, 75)

# ============================================================
# PIECES
# ============================================================

piece_symbols = {

    "WP": "♙",
    "WR": "♖",
    "WN": "♘",
    "WB": "♗",
    "WQ": "♕",
    "WK": "♔",

    "BP": "♟",
    "BR": "♜",
    "BN": "♞",
    "BB": "♝",
    "BQ": "♛",
    "BK": "♚"
}

piece_values = {

    "P": 1,
    "N": 3,
    "B": 3,
    "R": 5,
    "Q": 9,
    "K": 100
}

# ============================================================
# GAME SCREENS
# ============================================================

MENU = "menu"
GAME_MODE_MENU = "game_mode"
PLAYER_NAMES = "player_names"
DIFFICULTY_MENU = "difficulty"
COLOR_MENU = "color"
SETTINGS = "settings"
HOW_TO_PLAY = "how_to_play"
CHESS = "chess"

# ============================================================
# DIFFICULTY
# ============================================================

difficulty_levels = {

    "EASY": 2,
    "MEDIUM": 3,
    "HARD": 4
}

# ============================================================
# CHESS CLOCK
# ============================================================

time_controls = {

    "OFF": 0,
    "5 MIN": 5 * 60,
    "10 MIN": 10 * 60,
    "15 MIN": 15 * 60
}

time_control_order = [
    "OFF",
    "5 MIN",
    "10 MIN",
    "15 MIN"
]

MOVE_ANIM_DURATION = 0.2


def app_dir():

    if getattr(sys, "frozen", False):

        return os.path.dirname(
            sys.executable
        )

    return os.path.dirname(
        os.path.abspath(__file__)
    )


def resource_dir():

    if getattr(sys, "frozen", False):

        return sys._MEIPASS

    return os.path.dirname(
        os.path.abspath(__file__)
    )


def pieces_dir():

    return os.path.join(
        resource_dir(),
        "assets",
        "pieces"
    )


SAVE_FILE = os.path.join(
    app_dir(),
    "saved_game.json"
)

PGN_FILE = os.path.join(
    app_dir(),
    "game.pgn"
)

# Board piece code ("WP") -> image filename stem ("wP")

piece_image_names = {

    "WP": "wP",
    "WN": "wN",
    "WB": "wB",
    "WR": "wR",
    "WQ": "wQ",
    "WK": "wK",

    "BP": "bP",
    "BN": "bN",
    "BB": "bB",
    "BR": "bR",
    "BQ": "bQ",
    "BK": "bK"
}
