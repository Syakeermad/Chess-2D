import copy

import constants

# ============================================================
# DISPLAY / AUDIO PLACEHOLDERS
# ============================================================

mixer_ready = False

screen = None

clock = None

# ============================================================
# FONTS (set in main.init_display / main setup)
# ============================================================

title_font = None

subtitle_font = None

menu_font = None

small_font = None

piece_font = None

coordinate_font = None

message_font = None

input_font = None

piece_images = {}

# ============================================================
# THEME
# ============================================================

board_theme = "WOOD"

# ============================================================
# GAME SCREENS
# ============================================================

game_screen = constants.MENU

# ============================================================
# GAME MODE
# ============================================================

game_mode = "computer"

player_color = "W"

bot_color = "B"

# ============================================================
# PLAYER NAMES
# ============================================================

player1_name = "Player 1"
player2_name = "Player 2"

name_input_1 = ""
name_input_2 = ""

active_name_input = 1

# ============================================================
# DIFFICULTY
# ============================================================

difficulty = "MEDIUM"

AI_DEPTH = constants.difficulty_levels[difficulty]

# ============================================================
# CHESS CLOCK
# ============================================================

time_control = "10 MIN"

white_time = float(
    constants.time_controls[time_control]
)

black_time = float(
    constants.time_controls[time_control]
)

clock_last_tick = None

# ============================================================
# BOARD
# ============================================================

def create_initial_board():

    return [

        ["BR", "BN", "BB", "BQ", "BK", "BB", "BN", "BR"],

        ["BP", "BP", "BP", "BP", "BP", "BP", "BP", "BP"],

        [None, None, None, None, None, None, None, None],

        [None, None, None, None, None, None, None, None],

        [None, None, None, None, None, None, None, None],

        [None, None, None, None, None, None, None, None],

        ["WP", "WP", "WP", "WP", "WP", "WP", "WP", "WP"],

        ["WR", "WN", "WB", "WQ", "WK", "WB", "WN", "WR"]
    ]

board = create_initial_board()

# ============================================================
# GAME VARIABLES
# ============================================================

selected_square = None

legal_moves = []

current_turn = "W"

game_over = False

game_result = ""

game_over_started_at = None

promotion_pending = False

promotion_square = None

promotion_color = None

en_passant_target = None

castling_rights = {

    "WK": True,
    "WKR": True,
    "WQR": True,

    "BK": True,
    "BKR": True,
    "BQR": True
}

bot_thinking = False

bot_move_time = 0

last_move = None

move_history = []

undo_stack = []

move_animation = None

board_flipped = False

save_status_message = ""

save_status_time = 0

# ============================================================
# SETTINGS
# ============================================================

sound_enabled = True

# ============================================================
# SOUNDS (created in main after mixer init)
# ============================================================

sound_move = None

sound_capture = None

sound_check = None

sound_promote = None

# ============================================================
# INPUT BOXES (created in main after display size known)
# ============================================================

name_box_1 = None

name_box_2 = None

start_game_rect = None

back_name_rect = None
