import pygame
import random
import time
import copy
import math
import array
import json
import os

pygame.init()

try:

    pygame.mixer.init(
        frequency=22050,
        size=-16,
        channels=1,
        buffer=512
    )

    mixer_ready = True

except Exception:

    mixer_ready = False

# ============================================================
# WINDOW
# ============================================================

BOARD_SIZE = 800
SIDE_PANEL_WIDTH = 280

WIDTH = BOARD_SIZE + SIDE_PANEL_WIDTH
HEIGHT = BOARD_SIZE

SQUARE_SIZE = BOARD_SIZE // 8

screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption("Python Chess")

clock = pygame.time.Clock()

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

board_theme = "WOOD"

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
# FONTS
# ============================================================

title_font = pygame.font.SysFont(
    "arial",
    70,
    bold=True
)

subtitle_font = pygame.font.SysFont(
    "arial",
    28,
    bold=True
)

menu_font = pygame.font.SysFont(
    "arial",
    22,
    bold=True
)

small_font = pygame.font.SysFont(
    "arial",
    17,
    bold=True
)

piece_font = pygame.font.SysFont(
    "segoeuisymbol",
    80
)

coordinate_font = pygame.font.SysFont(
    "arial",
    18,
    bold=True
)

message_font = pygame.font.SysFont(
    "arial",
    30,
    bold=True
)

input_font = pygame.font.SysFont(
    "arial",
    24
)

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
SETTINGS = "settings"
HOW_TO_PLAY = "how_to_play"
CHESS = "chess"

game_screen = MENU

# ============================================================
# GAME MODE
# ============================================================

game_mode = "computer"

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

difficulty_levels = {

    "EASY": 2,
    "MEDIUM": 3,
    "HARD": 4
}

difficulty = "MEDIUM"

AI_DEPTH = difficulty_levels[difficulty]

BOT_COLOR = "B"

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

time_control = "10 MIN"

white_time = float(
    time_controls[time_control]
)

black_time = float(
    time_controls[time_control]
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

MOVE_ANIM_DURATION = 0.2

board_flipped = False

SAVE_FILE = os.path.join(
    os.path.dirname(
        os.path.abspath(__file__)
    ),
    "saved_game.json"
)

save_status_message = ""

save_status_time = 0

# ============================================================
# SETTINGS
# ============================================================

sound_enabled = True

# ============================================================
# SOUNDS
# ============================================================

def make_tone(
    frequency,
    duration_ms,
    volume=0.35
):

    if not mixer_ready:
        return None

    sample_rate = 22050

    sample_count = int(
        sample_rate
        *
        duration_ms
        /
        1000
    )

    samples = array.array("h")

    for index in range(sample_count):

        fade = 1.0 - (
            index
            /
            sample_count
        )

        value = int(
            volume
            *
            fade
            *
            32767
            *
            math.sin(
                2
                *
                math.pi
                *
                frequency
                *
                (
                    index
                    /
                    sample_rate
                )
            )
        )

        samples.append(
            value
        )

    return pygame.mixer.Sound(
        buffer=samples.tobytes()
    )


def make_chord(
    frequencies,
    duration_ms,
    volume=0.28
):

    if not mixer_ready:
        return None

    sample_rate = 22050

    sample_count = int(
        sample_rate
        *
        duration_ms
        /
        1000
    )

    samples = array.array("h")

    for index in range(sample_count):

        fade = 1.0 - (
            index
            /
            sample_count
        )

        wave = 0.0

        for frequency in frequencies:

            wave += math.sin(
                2
                *
                math.pi
                *
                frequency
                *
                (
                    index
                    /
                    sample_rate
                )
            )

        wave /= len(frequencies)

        value = int(
            volume
            *
            fade
            *
            32767
            *
            wave
        )

        samples.append(
            value
        )

    return pygame.mixer.Sound(
        buffer=samples.tobytes()
    )


sound_move = make_tone(
    520,
    70,
    0.28
)

sound_capture = make_chord(
    [240, 360],
    110,
    0.32
)

sound_check = make_chord(
    [660, 880],
    160,
    0.34
)

sound_promote = make_chord(
    [523, 659, 784],
    180,
    0.30
)


def play_game_sound(kind):

    if not sound_enabled:
        return

    if not mixer_ready:
        return

    sound = None

    if kind == "move":

        sound = sound_move

    elif kind == "capture":

        sound = sound_capture

    elif kind == "check":

        sound = sound_check

    elif kind == "promote":

        sound = sound_promote

    if sound is not None:

        sound.play()

# ============================================================
# INPUT BOXES
# ============================================================

name_box_1 = pygame.Rect(
    WIDTH // 2 - 180,
    300,
    360,
    55
)

name_box_2 = pygame.Rect(
    WIDTH // 2 - 180,
    410,
    360,
    55
)

start_game_rect = pygame.Rect(
    WIDTH // 2 - 140,
    530,
    280,
    60
)

back_name_rect = pygame.Rect(
    WIDTH // 2 - 140,
    610,
    280,
    55
)

# ============================================================
# HELPER
# ============================================================

def is_inside_board(row, col):

    return (
        0 <= row < 8
        and
        0 <= col < 8
    )


def board_to_screen(row, col):

    if board_flipped:

        return (
            7 - row,
            7 - col
        )

    return (
        row,
        col
    )


def screen_to_board(row, col):

    if board_flipped:

        return (
            7 - row,
            7 - col
        )

    return (
        row,
        col
    )


def square_top_left(
    row,
    col,
    offset_x=0,
    offset_y=0
):

    screen_row, screen_col = board_to_screen(
        row,
        col
    )

    return (
        screen_col * SQUARE_SIZE + offset_x,
        screen_row * SQUARE_SIZE + offset_y
    )


def get_piece_color(piece):

    if piece is None:
        return None

    return piece[0]

# ============================================================
# PAWN
# ============================================================

def is_valid_pawn_move(
    start_row,
    start_col,
    end_row,
    end_col
):

    piece = board[start_row][start_col]

    color = piece[0]

    if color == "W":

        if (
            end_col == start_col
            and
            end_row == start_row - 1
            and
            board[end_row][end_col] is None
        ):

            return True

        if (
            start_row == 6
            and
            end_col == start_col
            and
            end_row == start_row - 2
            and
            board[start_row - 1][start_col] is None
            and
            board[end_row][end_col] is None
        ):

            return True

        if (
            abs(end_col - start_col) == 1
            and
            end_row == start_row - 1
            and
            board[end_row][end_col] is not None
            and
            board[end_row][end_col][0] == "B"
        ):

            return True

    else:

        if (
            end_col == start_col
            and
            end_row == start_row + 1
            and
            board[end_row][end_col] is None
        ):

            return True

        if (
            start_row == 1
            and
            end_col == start_col
            and
            end_row == start_row + 2
            and
            board[start_row + 1][start_col] is None
            and
            board[end_row][end_col] is None
        ):

            return True

        if (
            abs(end_col - start_col) == 1
            and
            end_row == start_row + 1
            and
            board[end_row][end_col] is not None
            and
            board[end_row][end_col][0] == "W"
        ):

            return True

    return False

# ============================================================
# EN PASSANT
# ============================================================

def is_valid_en_passant(
    start_row,
    start_col,
    end_row,
    end_col
):

    if en_passant_target is None:
        return False

    if (
        end_row,
        end_col
    ) != en_passant_target:

        return False

    piece = board[start_row][start_col]

    if piece is None:
        return False

    if piece[1] != "P":
        return False

    if piece[0] == "W":

        return (
            end_row == start_row - 1
            and
            abs(end_col - start_col) == 1
            and
            board[start_row][end_col] == "BP"
        )

    return (
        end_row == start_row + 1
        and
        abs(end_col - start_col) == 1
        and
        board[start_row][end_col] == "WP"
    )

# ============================================================
# KNIGHT
# ============================================================

def is_valid_knight_move(
    start_row,
    start_col,
    end_row,
    end_col
):

    row_difference = abs(
        end_row - start_row
    )

    col_difference = abs(
        end_col - start_col
    )

    return (
        (
            row_difference == 2
            and
            col_difference == 1
        )
        or
        (
            row_difference == 1
            and
            col_difference == 2
        )
    )

# ============================================================
# KING
# ============================================================

def is_valid_king_move(
    start_row,
    start_col,
    end_row,
    end_col
):

    row_difference = abs(
        end_row - start_row
    )

    col_difference = abs(
        end_col - start_col
    )

    return (
        row_difference <= 1
        and
        col_difference <= 1
        and
        row_difference + col_difference > 0
    )

# ============================================================
# ROOK
# ============================================================

def is_valid_rook_move(
    start_row,
    start_col,
    end_row,
    end_col
):

    if (
        start_row != end_row
        and
        start_col != end_col
    ):

        return False

    if start_row == end_row:

        step = (
            1
            if end_col > start_col
            else -1
        )

        for col in range(
            start_col + step,
            end_col,
            step
        ):

            if board[start_row][col] is not None:

                return False

    else:

        step = (
            1
            if end_row > start_row
            else -1
        )

        for row in range(
            start_row + step,
            end_row,
            step
        ):

            if board[row][start_col] is not None:

                return False

    return True

# ============================================================
# BISHOP
# ============================================================

def is_valid_bishop_move(
    start_row,
    start_col,
    end_row,
    end_col
):

    row_difference = abs(
        end_row - start_row
    )

    col_difference = abs(
        end_col - start_col
    )

    if row_difference != col_difference:

        return False

    row_step = (
        1
        if end_row > start_row
        else -1
    )

    col_step = (
        1
        if end_col > start_col
        else -1
    )

    row = start_row + row_step

    col = start_col + col_step

    while row != end_row:

        if board[row][col] is not None:

            return False

        row += row_step

        col += col_step

    return True

# ============================================================
# QUEEN
# ============================================================

def is_valid_queen_move(
    start_row,
    start_col,
    end_row,
    end_col
):

    return (
        is_valid_rook_move(
            start_row,
            start_col,
            end_row,
            end_col
        )
        or
        is_valid_bishop_move(
            start_row,
            start_col,
            end_row,
            end_col
        )
    )

# ============================================================
# BASIC MOVE
# ============================================================

def is_valid_move(start, end):

    start_row, start_col = start

    end_row, end_col = end

    if start == end:
        return False

    piece = board[start_row][start_col]

    if piece is None:
        return False

    destination = board[end_row][end_col]

    if destination is not None:

        if destination[0] == piece[0]:

            return False

    piece_type = piece[1]

    if piece_type == "P":

        return (
            is_valid_pawn_move(
                start_row,
                start_col,
                end_row,
                end_col
            )
            or
            is_valid_en_passant(
                start_row,
                start_col,
                end_row,
                end_col
            )
        )

    if piece_type == "N":

        return is_valid_knight_move(
            start_row,
            start_col,
            end_row,
            end_col
        )

    if piece_type == "B":

        return is_valid_bishop_move(
            start_row,
            start_col,
            end_row,
            end_col
        )

    if piece_type == "R":

        return is_valid_rook_move(
            start_row,
            start_col,
            end_row,
            end_col
        )

    if piece_type == "Q":

        return is_valid_queen_move(
            start_row,
            start_col,
            end_row,
            end_col
        )

    if piece_type == "K":

        return is_valid_king_move(
            start_row,
            start_col,
            end_row,
            end_col
        )

    return False

# ============================================================
# FIND KING
# ============================================================

def find_king(color):

    king = color + "K"

    for row in range(8):

        for col in range(8):

            if board[row][col] == king:

                return row, col

    return None

# ============================================================
# ATTACK DETECTION
# ============================================================

def is_square_attacked(
    target_row,
    target_col,
    attacking_color
):

    for row in range(8):

        for col in range(8):

            piece = board[row][col]

            if piece is None:
                continue

            if piece[0] != attacking_color:
                continue

            piece_type = piece[1]

            if piece_type == "P":

                direction = (
                    -1
                    if attacking_color == "W"
                    else 1
                )

                if (
                    target_row == row + direction
                    and
                    abs(target_col - col) == 1
                ):

                    return True

            elif piece_type == "N":

                if is_valid_knight_move(
                    row,
                    col,
                    target_row,
                    target_col
                ):

                    return True

            elif piece_type == "K":

                if is_valid_king_move(
                    row,
                    col,
                    target_row,
                    target_col
                ):

                    return True

            elif piece_type == "R":

                if is_valid_rook_move(
                    row,
                    col,
                    target_row,
                    target_col
                ):

                    return True

            elif piece_type == "B":

                if is_valid_bishop_move(
                    row,
                    col,
                    target_row,
                    target_col
                ):

                    return True

            elif piece_type == "Q":

                if (
                    is_valid_rook_move(
                        row,
                        col,
                        target_row,
                        target_col
                    )
                    or
                    is_valid_bishop_move(
                        row,
                        col,
                        target_row,
                        target_col
                    )
                ):

                    return True

    return False

# ============================================================
# CHECK
# ============================================================

def is_in_check(color):

    king_position = find_king(color)

    if king_position is None:
        return False

    row, col = king_position

    enemy_color = (
        "B"
        if color == "W"
        else "W"
    )

    return is_square_attacked(
        row,
        col,
        enemy_color
    )

# ============================================================
# SIMULATION
# ============================================================

def simulate_move(start, end):

    start_row, start_col = start

    end_row, end_col = end

    moving_piece = board[start_row][start_col]

    captured_piece = board[end_row][end_col]

    board[end_row][end_col] = moving_piece

    board[start_row][start_col] = None

    return captured_piece


def undo_simulated_move(
    start,
    end,
    captured_piece
):

    start_row, start_col = start

    end_row, end_col = end

    moving_piece = board[end_row][end_col]

    board[start_row][start_col] = moving_piece

    board[end_row][end_col] = captured_piece

# ============================================================
# LEGAL MOVE
# ============================================================

def is_legal_move(start, end):

    if not is_valid_move(
        start,
        end
    ):

        return False

    piece = board[
        start[0]
    ][
        start[1]
    ]

    color = piece[0]

    if (
        piece[1] == "P"
        and
        is_valid_en_passant(
            start[0],
            start[1],
            end[0],
            end[1]
        )
    ):

        start_row, start_col = start

        end_row, end_col = end

        captured_pawn = board[
            start_row
        ][
            end_col
        ]

        board[end_row][end_col] = piece

        board[start_row][start_col] = None

        board[start_row][end_col] = None

        king_in_check = is_in_check(
            color
        )

        board[start_row][start_col] = piece

        board[end_row][end_col] = None

        board[start_row][end_col] = captured_pawn

        return not king_in_check

    captured_piece = simulate_move(
        start,
        end
    )

    king_in_check = is_in_check(
        color
    )

    undo_simulated_move(
        start,
        end,
        captured_piece
    )

    return not king_in_check

# ============================================================
# CASTLING
# ============================================================

def get_castling_moves(color):

    moves = []

    if color == "W":

        if (
            castling_rights["WK"]
            and
            castling_rights["WKR"]
            and
            board[7][4] == "WK"
            and
            board[7][7] == "WR"
            and
            board[7][5] is None
            and
            board[7][6] is None
        ):

            if not is_in_check("W"):

                if not is_square_attacked(
                    7,
                    5,
                    "B"
                ):

                    if not is_square_attacked(
                        7,
                        6,
                        "B"
                    ):

                        moves.append(
                            (7, 6)
                        )

        if (
            castling_rights["WK"]
            and
            castling_rights["WQR"]
            and
            board[7][4] == "WK"
            and
            board[7][0] == "WR"
            and
            board[7][1] is None
            and
            board[7][2] is None
            and
            board[7][3] is None
        ):

            if not is_in_check("W"):

                if not is_square_attacked(
                    7,
                    3,
                    "B"
                ):

                    if not is_square_attacked(
                        7,
                        2,
                        "B"
                    ):

                        moves.append(
                            (7, 2)
                        )

    else:

        if (
            castling_rights["BK"]
            and
            castling_rights["BKR"]
            and
            board[0][4] == "BK"
            and
            board[0][7] == "BR"
            and
            board[0][5] is None
            and
            board[0][6] is None
        ):

            if not is_in_check("B"):

                if not is_square_attacked(
                    0,
                    5,
                    "W"
                ):

                    if not is_square_attacked(
                        0,
                        6,
                        "W"
                    ):

                        moves.append(
                            (0, 6)
                        )

        if (
            castling_rights["BK"]
            and
            castling_rights["BQR"]
            and
            board[0][4] == "BK"
            and
            board[0][0] == "BR"
            and
            board[0][1] is None
            and
            board[0][2] is None
            and
            board[0][3] is None
        ):

            if not is_in_check("B"):

                if not is_square_attacked(
                    0,
                    3,
                    "W"
                ):

                    if not is_square_attacked(
                        0,
                        2,
                        "W"
                    ):

                        moves.append(
                            (0, 2)
                        )

    return moves

# ============================================================
# LEGAL MOVES
# ============================================================

def get_legal_moves(start):

    moves = []

    row, col = start

    piece = board[row][col]

    if piece is None:
        return moves

    for end_row in range(8):

        for end_col in range(8):

            if is_legal_move(
                start,
                (
                    end_row,
                    end_col
                )
            ):

                moves.append(
                    (
                        end_row,
                        end_col
                    )
                )

    if piece[1] == "K":

        for move in get_castling_moves(
            piece[0]
        ):

            if move not in moves:

                moves.append(move)

    return moves

# ============================================================
# ALL LEGAL MOVES
# ============================================================

def get_all_legal_moves(color):

    moves = []

    for row in range(8):

        for col in range(8):

            piece = board[row][col]

            if piece is None:
                continue

            if piece[0] != color:
                continue

            start = (
                row,
                col
            )

            for end in get_legal_moves(
                start
            ):

                moves.append(
                    (
                        start,
                        end
                    )
                )

    return moves

# ============================================================
# CHECKMATE
# ============================================================

def is_checkmate(color):

    return (
        is_in_check(color)
        and
        len(
            get_all_legal_moves(color)
        ) == 0
    )

# ============================================================
# STALEMATE
# ============================================================

def is_stalemate(color):

    return (
        not is_in_check(color)
        and
        len(
            get_all_legal_moves(color)
        ) == 0
    )

# ============================================================
# SAVE STATE
# ============================================================

def save_game_state():

    return {

        "board": copy.deepcopy(board),

        "castling_rights":
            castling_rights.copy(),

        "en_passant_target":
            en_passant_target
    }

# ============================================================
# RESTORE STATE
# ============================================================

def restore_game_state(state):

    global board
    global en_passant_target

    board = copy.deepcopy(
        state["board"]
    )

    castling_rights.clear()

    castling_rights.update(
        state["castling_rights"]
    )

    en_passant_target = (
        state["en_passant_target"]
    )

# ============================================================
# MOVE HISTORY / UNDO
# ============================================================

def square_name(row, col):

    files = "abcdefgh"

    return files[col] + str(8 - row)


def build_move_notation(
    start,
    end,
    piece,
    promoted_to=None
):

    start_row, start_col = start

    end_row, end_col = end

    if (
        piece[1] == "K"
        and
        abs(end_col - start_col) == 2
    ):

        if end_col > start_col:

            return "O-O"

        return "O-O-O"

    text = (
        square_name(
            start_row,
            start_col
        )
        +
        "-"
        +
        square_name(
            end_row,
            end_col
        )
    )

    if promoted_to is not None:

        text += "=" + promoted_to

    return text


def snapshot_for_undo():

    return {

        "board": copy.deepcopy(board),

        "castling_rights":
            castling_rights.copy(),

        "en_passant_target":
            en_passant_target,

        "current_turn": current_turn,

        "game_over": game_over,

        "game_result": game_result,

        "last_move": last_move,

        "move_history":
            move_history.copy(),

        "promotion_pending":
            promotion_pending,

        "promotion_square":
            promotion_square,

        "promotion_color":
            promotion_color,

        "bot_thinking": bot_thinking
    }


def push_undo_snapshot():

    undo_stack.append(
        snapshot_for_undo()
    )


def restore_undo_snapshot(state):

    global board
    global en_passant_target
    global current_turn
    global game_over
    global game_result
    global last_move
    global move_history
    global promotion_pending
    global promotion_square
    global promotion_color
    global bot_thinking
    global selected_square
    global legal_moves

    board = copy.deepcopy(
        state["board"]
    )

    castling_rights.clear()

    castling_rights.update(
        state["castling_rights"]
    )

    en_passant_target = (
        state["en_passant_target"]
    )

    current_turn = state["current_turn"]

    game_over = state["game_over"]

    game_result = state["game_result"]

    last_move = state["last_move"]

    move_history = (
        state["move_history"].copy()
    )

    promotion_pending = (
        state["promotion_pending"]
    )

    promotion_square = (
        state["promotion_square"]
    )

    promotion_color = (
        state["promotion_color"]
    )

    bot_thinking = False

    selected_square = None

    legal_moves = []


def ease_out_cubic(value):

    return 1 - (1 - value) ** 3


def get_castling_rook_path(
    piece,
    start,
    end
):

    if piece[1] != "K":
        return None

    start_row, start_col = start

    end_row, end_col = end

    if start_row != end_row:
        return None

    if abs(end_col - start_col) != 2:
        return None

    if end_col == 6:

        rook = board[start_row][7]

        if rook is None:
            return None

        return (
            rook,
            (start_row, 7),
            (start_row, 5)
        )

    if end_col == 2:

        rook = board[start_row][0]

        if rook is None:
            return None

        return (
            rook,
            (start_row, 0),
            (start_row, 3)
        )

    return None


def start_move_animation(
    start,
    end,
    auto_promote=False,
    source="human"
):

    global move_animation
    global selected_square
    global legal_moves

    piece = board[start[0]][start[1]]

    if piece is None:
        return

    selected_square = None

    legal_moves = []

    move_animation = {

        "piece": piece,

        "start": start,

        "end": end,

        "start_time": time.time(),

        "duration": MOVE_ANIM_DURATION,

        "auto_promote": auto_promote,

        "source": source,

        "rook": get_castling_rook_path(
            piece,
            start,
            end
        )
    }


def get_animation_progress():

    if move_animation is None:
        return 1.0

    elapsed = (
        time.time()
        -
        move_animation["start_time"]
    )

    progress = (
        elapsed
        /
        move_animation["duration"]
    )

    if progress < 0:
        return 0.0

    if progress > 1:
        return 1.0

    return progress


def finish_bot_after_move():

    global current_turn
    global selected_square
    global legal_moves
    global game_over
    global game_result

    current_turn = "W"

    selected_square = None

    legal_moves = []

    if is_checkmate("W"):

        game_over = True

        game_result = (
            "COMPUTER WINS - CHECKMATE!"
        )

        play_game_sound(
            "check"
        )

    elif is_stalemate("W"):

        game_over = True

        game_result = (
            "STALEMATE - DRAW!"
        )

    elif is_in_check("W"):

        play_game_sound(
            "check"
        )


def complete_move_animation():

    global move_animation

    if move_animation is None:
        return

    anim = move_animation

    move_animation = None

    play_move(
        anim["start"],
        anim["end"],
        auto_promote=anim["auto_promote"]
    )

    if anim["source"] == "human":

        if not promotion_pending:

            finish_turn_after_move()

    elif anim["source"] == "bot":

        finish_bot_after_move()


def update_move_animation():

    if move_animation is None:
        return

    if get_animation_progress() >= 1.0:

        complete_move_animation()


def play_move(
    start,
    end,
    auto_promote=False
):

    global last_move

    start_row, start_col = start

    end_row, end_col = end

    piece = board[start_row][start_col]

    captured_piece = board[end_row][end_col]

    is_capture = captured_piece is not None

    if (
        piece[1] == "P"
        and
        captured_piece is None
        and
        end_col != start_col
    ):

        is_capture = True

    push_undo_snapshot()

    move_piece(
        start,
        end
    )

    promoted_to = None

    if promotion_pending:

        if auto_promote:

            complete_promotion("Q")

            promoted_to = "Q"

    last_move = (
        start,
        end
    )

    move_history.append(
        build_move_notation(
            start,
            end,
            piece,
            promoted_to
        )
    )

    if is_capture:

        play_game_sound(
            "capture"
        )

    else:

        play_game_sound(
            "move"
        )

    if promoted_to is not None:

        play_game_sound(
            "promote"
        )


def finish_turn_after_move():

    global current_turn
    global selected_square
    global legal_moves
    global game_over
    global game_result

    selected_square = None

    legal_moves = []

    if current_turn == "W":

        current_turn = "B"

    else:

        current_turn = "W"

    if is_checkmate(
        current_turn
    ):

        game_over = True

        play_game_sound(
            "check"
        )

        if current_turn == "W":

            game_result = (
                f"{player2_name} WINS - "
                "CHECKMATE!"
                if game_mode == "player"
                else
                "COMPUTER WINS - "
                "CHECKMATE!"
            )

        else:

            game_result = (
                f"{player1_name} WINS - "
                "CHECKMATE!"
            )

    elif is_stalemate(
        current_turn
    ):

        game_over = True

        game_result = (
            "STALEMATE - DRAW!"
        )

    else:

        if is_in_check(
            current_turn
        ):

            play_game_sound(
                "check"
            )

        if (
            game_mode == "computer"
            and
            current_turn == "B"
        ):

            start_bot_turn()


def undo_move():

    global bot_thinking

    if not undo_stack:
        return

    undos = 1

    if game_mode == "computer":

        if bot_thinking:

            bot_thinking = False

            undos = 1

        elif (
            current_turn == "W"
            and
            not promotion_pending
            and
            len(undo_stack) >= 2
        ):

            undos = 2

    for _ in range(undos):

        if not undo_stack:
            break

        state = undo_stack.pop()

        restore_undo_snapshot(
            state
        )

# ============================================================
# PROMOTION
# ============================================================

def start_promotion(row, col):

    global promotion_pending
    global promotion_square
    global promotion_color

    promotion_pending = True

    promotion_square = (
        row,
        col
    )

    promotion_color = board[row][col][0]


def complete_promotion(piece_type):

    global promotion_pending
    global promotion_square
    global promotion_color

    if promotion_square is None:
        return

    row, col = promotion_square

    board[row][col] = (
        promotion_color
        +
        piece_type
    )

    promotion_pending = False

    promotion_square = None

    promotion_color = None


def get_promotion_option_rects():

    options = [
        "Q",
        "R",
        "B",
        "N"
    ]

    button_size = 90

    gap = 16

    total_width = (
        4 * button_size
        +
        3 * gap
    )

    start_x = (
        (
            BOARD_SIZE
            -
            total_width
        )
        //
        2
    )

    y = (
        BOARD_SIZE // 2
        -
        button_size // 2
    )

    rects = []

    for index, option in enumerate(
        options
    ):

        rect = pygame.Rect(
            start_x
            +
            index * (
                button_size
                +
                gap
            ),
            y,
            button_size,
            button_size
        )

        rects.append(
            (
                option,
                rect
            )
        )

    return rects


def choose_promotion(piece_type):

    if not promotion_pending:
        return

    complete_promotion(
        piece_type
    )

    if move_history:

        last_notation = move_history[-1]

        if "=" not in last_notation:

            move_history[-1] = (
                last_notation
                +
                "="
                +
                piece_type
            )

    play_game_sound(
        "promote"
    )

    finish_turn_after_move()


def draw_promotion_menu():

    if not promotion_pending:
        return

    overlay = pygame.Surface(
        (
            BOARD_SIZE,
            BOARD_SIZE
        ),
        pygame.SRCALPHA
    )

    overlay.fill(
        (
            0,
            0,
            0,
            170
        )
    )

    screen.blit(
        overlay,
        (0, 0)
    )

    title = subtitle_font.render(
        "CHOOSE PROMOTION",
        True,
        WHITE
    )

    title_rect = title.get_rect(
        center=(
            BOARD_SIZE // 2,
            BOARD_SIZE // 2 - 90
        )
    )

    screen.blit(
        title,
        title_rect
    )

    color_prefix = (
        promotion_color
        if promotion_color is not None
        else
        "W"
    )

    for option, rect in get_promotion_option_rects():

        mouse = pygame.mouse.get_pos()

        color = (
            BUTTON_HOVER
            if rect.collidepoint(mouse)
            else
            BUTTON_COLOR
        )

        pygame.draw.rect(
            screen,
            color,
            rect,
            border_radius=12
        )

        piece_key = color_prefix + option

        symbol = piece_symbols[
            piece_key
        ]

        piece_image = piece_font.render(
            symbol,
            True,
            WHITE
            if color_prefix == "W"
            else BLACK
        )

        piece_rect = piece_image.get_rect(
            center=rect.center
        )

        screen.blit(
            piece_image,
            piece_rect
        )

# ============================================================
# MOVE PIECE
# ============================================================

def move_piece(start, end):

    global en_passant_target

    start_row, start_col = start

    end_row, end_col = end

    piece = board[start_row][start_col]

    captured_piece = board[end_row][end_col]

    old_en_passant = en_passant_target

    en_passant_target = None

    # En passant

    if (
        piece[1] == "P"
        and
        old_en_passant == end
        and
        captured_piece is None
    ):

        captured_piece = board[
            start_row
        ][
            end_col
        ]

        board[
            start_row
        ][
            end_col
        ] = None

    # Castling

    if (
        piece == "WK"
        and
        start == (7, 4)
        and
        end == (7, 6)
    ):

        board[7][6] = "WK"
        board[7][4] = None

        board[7][5] = "WR"
        board[7][7] = None

    elif (
        piece == "WK"
        and
        start == (7, 4)
        and
        end == (7, 2)
    ):

        board[7][2] = "WK"
        board[7][4] = None

        board[7][3] = "WR"
        board[7][0] = None

    elif (
        piece == "BK"
        and
        start == (0, 4)
        and
        end == (0, 6)
    ):

        board[0][6] = "BK"
        board[0][4] = None

        board[0][5] = "BR"
        board[0][7] = None

    elif (
        piece == "BK"
        and
        start == (0, 4)
        and
        end == (0, 2)
    ):

        board[0][2] = "BK"
        board[0][4] = None

        board[0][3] = "BR"
        board[0][0] = None

    else:

        board[end_row][end_col] = piece

        board[start_row][start_col] = None

    # En passant target

    if piece == "WP":

        if (
            start_row == 6
            and
            end_row == 4
        ):

            en_passant_target = (
                5,
                start_col
            )

    elif piece == "BP":

        if (
            start_row == 1
            and
            end_row == 3
        ):

            en_passant_target = (
                2,
                start_col
            )

    # Promotion

    if (
        piece == "WP"
        and
        end_row == 0
    ):

        start_promotion(
            end_row,
            end_col
        )

    elif (
        piece == "BP"
        and
        end_row == 7
    ):

        start_promotion(
            end_row,
            end_col
        )

    # King rights

    if piece == "WK":

        castling_rights["WK"] = False

    elif piece == "BK":

        castling_rights["BK"] = False

    # Rook rights

    elif piece == "WR":

        if start == (7, 7):

            castling_rights["WKR"] = False

        elif start == (7, 0):

            castling_rights["WQR"] = False

    elif piece == "BR":

        if start == (0, 7):

            castling_rights["BKR"] = False

        elif start == (0, 0):

            castling_rights["BQR"] = False

    # Captured rook

    if captured_piece == "WR":

        if end == (7, 7):

            castling_rights["WKR"] = False

        elif end == (7, 0):

            castling_rights["WQR"] = False

    elif captured_piece == "BR":

        if end == (0, 7):

            castling_rights["BKR"] = False

        elif end == (0, 0):

            castling_rights["BQR"] = False

# ============================================================
# AI POSITION TABLES
# ============================================================

piece_square_tables = {

    "P": [

        [0, 0, 0, 0, 0, 0, 0, 0],
        [5, 5, 5, 5, 5, 5, 5, 5],
        [1, 1, 2, 3, 3, 2, 1, 1],
        [0, 0, 1, 2, 2, 1, 0, 0],
        [0, 0, 0, 2, 2, 0, 0, 0],
        [1, -1, -2, 0, 0, -2, -1, 1],
        [1, 2, 2, -2, -2, 2, 2, 1],
        [0, 0, 0, 0, 0, 0, 0, 0]
    ],

    "N": [

        [-5, -4, -3, -3, -3, -3, -4, -5],
        [-4, -2, 0, 0, 0, 0, -2, -4],
        [-3, 0, 1, 2, 2, 1, 0, -3],
        [-3, 1, 2, 3, 3, 2, 1, -3],
        [-3, 0, 2, 3, 3, 2, 0, -3],
        [-3, 1, 1, 2, 2, 1, 1, -3],
        [-4, -2, 0, 1, 1, 0, -2, -4],
        [-5, -4, -3, -3, -3, -3, -4, -5]
    ],

    "B": [

        [-2, -1, -1, -1, -1, -1, -1, -2],
        [-1, 0, 0, 0, 0, 0, 0, -1],
        [-1, 0, 1, 1, 1, 1, 0, -1],
        [-1, 1, 1, 2, 2, 1, 1, -1],
        [-1, 0, 1, 2, 2, 1, 0, -1],
        [-1, 1, 1, 1, 1, 1, 1, -1],
        [-1, 0, 0, 0, 0, 0, 0, -1],
        [-2, -1, -1, -1, -1, -1, -1, -2]
    ],

    "R": [

        [0, 0, 0, 1, 1, 0, 0, 0],
        [-1, 0, 0, 0, 0, 0, 0, -1],
        [-1, 0, 0, 0, 0, 0, 0, -1],
        [-1, 0, 0, 0, 0, 0, 0, -1],
        [-1, 0, 0, 0, 0, 0, 0, -1],
        [-1, 0, 0, 0, 0, 0, 0, -1],
        [1, 2, 2, 2, 2, 2, 2, 1],
        [0, 0, 0, 1, 1, 0, 0, 0]
    ],

    "Q": [

        [-2, -1, -1, 0, 0, -1, -1, -2],
        [-1, 0, 0, 0, 0, 0, 0, -1],
        [-1, 0, 1, 1, 1, 1, 0, -1],
        [0, 0, 1, 1, 1, 1, 0, 0],
        [0, 0, 1, 1, 1, 1, 0, 0],
        [-1, 1, 1, 1, 1, 1, 0, -1],
        [-1, 0, 1, 0, 0, 0, 0, -1],
        [-2, -1, -1, 0, 0, -1, -1, -2]
    ],

    "K": [

        [-3, -4, -4, -5, -5, -4, -4, -3],
        [-3, -4, -4, -5, -5, -4, -4, -3],
        [-3, -4, -4, -5, -5, -4, -4, -3],
        [-3, -4, -4, -5, -5, -4, -4, -3],
        [-2, -3, -3, -4, -4, -3, -3, -2],
        [-1, -2, -2, -2, -2, -2, -2, -1],
        [2, 2, 0, 0, 0, 0, 2, 2],
        [2, 3, 1, 0, 0, 1, 3, 2]
    ]
}

# ============================================================
# EVALUATION
# ============================================================

def count_bishops(color):

    count = 0

    prefix = color

    for row in range(8):

        for col in range(8):

            piece = board[row][col]

            if piece == prefix + "B":

                count += 1

    return count


def evaluate_board():

    score = 0

    for row in range(8):

        for col in range(8):

            piece = board[row][col]

            if piece is None:
                continue

            piece_type = piece[1]

            color = piece[0]

            value = (
                piece_values[piece_type]
                * 100
            )

            if piece_type in piece_square_tables:

                table = piece_square_tables[
                    piece_type
                ]

                if color == "B":

                    positional_value = (
                        table[row][col]
                        * 10
                    )

                else:

                    positional_value = (
                        table[7 - row][col]
                        * 10
                    )

                value += positional_value

            # Advanced / passed-looking pawns

            if piece_type == "P":

                if color == "B":

                    value += row * 4

                else:

                    value += (7 - row) * 4

            if color == "B":

                score += value

            else:

                score -= value

    if count_bishops("B") >= 2:

        score += 35

    if count_bishops("W") >= 2:

        score -= 35

    if castling_rights.get("BK"):

        score += 12

    if (
        castling_rights.get("BKR")
        or
        castling_rights.get("BQR")
    ):

        score += 8

    if castling_rights.get("WK"):

        score -= 12

    if (
        castling_rights.get("WKR")
        or
        castling_rights.get("WQR")
    ):

        score -= 8

    if is_in_check("W"):

        score += 45

    if is_in_check("B"):

        score -= 45

    return score

# ============================================================
# MOVE ORDER
# ============================================================

def is_capture_move(start, end):

    end_row, end_col = end

    if board[end_row][end_col] is not None:

        return True

    start_row, start_col = start

    piece = board[start_row][start_col]

    if piece is None:
        return False

    if (
        piece[1] == "P"
        and
        en_passant_target == end
        and
        end_col != start_col
    ):

        return True

    return False


def move_order_score(move):

    start, end = move

    start_row, start_col = start

    end_row, end_col = end

    piece = board[start_row][start_col]

    captured = board[end_row][end_col]

    score = 0

    if captured is not None:

        score += (
            piece_values[captured[1]]
            * 100
        )

        score -= (
            piece_values[piece[1]]
            * 10
        )

    elif is_capture_move(start, end):

        score += 90

    if (
        piece[1] == "P"
        and
        (
            end_row == 0
            or
            end_row == 7
        )
    ):

        score += 800

    if (
        end_row in (3, 4)
        and
        end_col in (3, 4)
    ):

        score += 15

    return score


def get_capture_moves(color):

    captures = []

    for move in get_all_legal_moves(
        color
    ):

        if is_capture_move(
            move[0],
            move[1]
        ):

            captures.append(
                move
            )

    return captures

# ============================================================
# QUIESCENCE
# ============================================================

def quiescence(
    alpha,
    beta,
    maximizing_player,
    q_depth
):

    stand_pat = evaluate_board()

    if q_depth <= 0:

        return stand_pat

    if maximizing_player:

        if stand_pat >= beta:

            return beta

        if stand_pat > alpha:

            alpha = stand_pat

        moves = get_capture_moves("B")

        moves.sort(
            key=move_order_score,
            reverse=True
        )

        for start, end in moves:

            state = save_game_state()

            move_piece(
                start,
                end
            )

            if promotion_pending:

                complete_promotion("Q")

            score = quiescence(
                alpha,
                beta,
                False,
                q_depth - 1
            )

            restore_game_state(
                state
            )

            if score >= beta:

                return beta

            if score > alpha:

                alpha = score

        return alpha

    if stand_pat <= alpha:

        return alpha

    if stand_pat < beta:

        beta = stand_pat

    moves = get_capture_moves("W")

    moves.sort(
        key=move_order_score,
        reverse=True
    )

    for start, end in moves:

        state = save_game_state()

        move_piece(
            start,
            end
        )

        if promotion_pending:

            complete_promotion("Q")

        score = quiescence(
            alpha,
            beta,
            True,
            q_depth - 1
        )

        restore_game_state(
            state
        )

        if score <= alpha:

            return alpha

        if score < beta:

            beta = score

    return beta

# ============================================================
# MINIMAX
# ============================================================

def minimax(
    depth,
    alpha,
    beta,
    maximizing_player
):

    if depth == 0:

        q_depth = (
            2
            if difficulty != "EASY"
            else
            0
        )

        if q_depth > 0:

            return quiescence(
                alpha,
                beta,
                maximizing_player,
                q_depth
            )

        return evaluate_board()

    if maximizing_player:

        moves = get_all_legal_moves("B")

        if not moves:

            if is_in_check("B"):

                return -100000 + (
                    AI_DEPTH - depth
                )

            return 0

        moves.sort(
            key=move_order_score,
            reverse=True
        )

        best_score = -999999

        for start, end in moves:

            state = save_game_state()

            move_piece(
                start,
                end
            )

            if promotion_pending:

                complete_promotion("Q")

            score = minimax(
                depth - 1,
                alpha,
                beta,
                False
            )

            restore_game_state(
                state
            )

            best_score = max(
                best_score,
                score
            )

            alpha = max(
                alpha,
                best_score
            )

            if beta <= alpha:

                break

        return best_score

    moves = get_all_legal_moves("W")

    if not moves:

        if is_in_check("W"):

            return 100000 - (
                AI_DEPTH - depth
            )

        return 0

    moves.sort(
        key=move_order_score,
        reverse=True
    )

    best_score = 999999

    for start, end in moves:

        state = save_game_state()

        move_piece(
            start,
            end
        )

        if promotion_pending:

            complete_promotion("Q")

        score = minimax(
            depth - 1,
            alpha,
            beta,
            True
        )

        restore_game_state(
            state
        )

        best_score = min(
            best_score,
            score
        )

        beta = min(
            beta,
            best_score
        )

        if beta <= alpha:

            break

    return best_score

# ============================================================
# OPENING BOOK
# ============================================================

opening_book = {

    ("e2-e4",): [
        ((1, 4), (3, 4)),
        ((1, 2), (3, 2))
    ],

    ("d2-d4",): [
        ((1, 3), (3, 3)),
        ((0, 6), (2, 5))
    ],

    ("g1-f3",): [
        ((1, 6), (2, 5)),
        ((1, 3), (3, 3))
    ],

    ("c2-c4",): [
        ((1, 4), (3, 4)),
        ((0, 6), (2, 5))
    ],

    ("e2-e4", "e7-e5", "g1-f3"): [
        ((0, 1), (2, 2)),
        ((1, 3), (2, 3))
    ],

    ("e2-e4", "c7-c5", "g1-f3"): [
        ((1, 3), (2, 3)),
        ((0, 1), (2, 2))
    ],

    ("d2-d4", "d7-d5", "c2-c4"): [
        ((1, 4), (2, 4)),
        ((0, 2), (2, 4))
    ],

    ("d2-d4", "g8-f6", "c2-c4"): [
        ((1, 4), (2, 4)),
        ((1, 6), (2, 6))
    ]
}


def get_opening_book_move():

    if difficulty == "EASY":
        return None

    if len(move_history) > 6:
        return None

    key = tuple(move_history)

    options = opening_book.get(
        key
    )

    if not options:
        return None

    legal = get_all_legal_moves("B")

    legal_set = set(
        legal
    )

    valid = [
        move
        for move in options
        if move in legal_set
    ]

    if not valid:
        return None

    return random.choice(
        valid
    )

# ============================================================
# BOT MOVE
# ============================================================

def choose_bot_move():

    moves = get_all_legal_moves("B")

    if not moves:
        return None

    book_move = get_opening_book_move()

    if book_move is not None:

        return book_move

    if difficulty == "EASY":

        if random.random() < 0.35:

            return random.choice(
                moves
            )

    best_score = -999999

    best_moves = []

    moves.sort(
        key=move_order_score,
        reverse=True
    )

    for start, end in moves:

        state = save_game_state()

        move_piece(
            start,
            end
        )

        if promotion_pending:

            complete_promotion("Q")

        score = minimax(
            AI_DEPTH - 1,
            -999999,
            999999,
            False
        )

        restore_game_state(
            state
        )

        if difficulty == "EASY":

            score += random.uniform(
                -30,
                30
            )

        elif difficulty == "MEDIUM":

            score += random.uniform(
                -1,
                1
            )

        if score > best_score:

            best_score = score

            best_moves = [
                (
                    start,
                    end
                )
            ]

        elif abs(
            score - best_score
        ) < 0.01:

            best_moves.append(
                (
                    start,
                    end
                )
            )

    return random.choice(
        best_moves
    )

# ============================================================
# BOT TURN
# ============================================================

def start_bot_turn():

    global bot_thinking
    global bot_move_time

    if game_over:
        return

    if promotion_pending:
        return

    if current_turn != BOT_COLOR:
        return

    bot_thinking = True

    bot_move_time = time.time()


def execute_bot_turn():

    global bot_thinking
    global current_turn
    global selected_square
    global legal_moves
    global game_over
    global game_result

    if not bot_thinking:
        return

    if move_animation is not None:
        return

    if (
        time.time()
        -
        bot_move_time
        <
        0.4
    ):

        return

    move = choose_bot_move()

    bot_thinking = False

    if move is None:

        if is_checkmate("B"):

            game_over = True

            game_result = (
                f"{player1_name} WINS!"
            )

        else:

            game_over = True

            game_result = (
                "STALEMATE - DRAW!"
            )

        return

    start, end = move

    start_move_animation(
        start,
        end,
        auto_promote=True,
        source="bot"
    )

# ============================================================
# RESET GAME
# ============================================================

def reset_game():

    global board
    global selected_square
    global legal_moves
    global current_turn
    global game_over
    global game_result

    global promotion_pending
    global promotion_square
    global promotion_color

    global en_passant_target

    global bot_thinking
    global bot_move_time

    global last_move
    global move_history
    global undo_stack
    global move_animation

    board = create_initial_board()

    selected_square = None

    legal_moves = []

    current_turn = "W"

    game_over = False

    game_result = ""

    promotion_pending = False

    promotion_square = None

    promotion_color = None

    en_passant_target = None

    bot_thinking = False

    bot_move_time = 0

    last_move = None

    move_history = []

    undo_stack = []

    move_animation = None

    castling_rights.clear()

    castling_rights.update({

        "WK": True,
        "WKR": True,
        "WQR": True,

        "BK": True,
        "BKR": True,
        "BQR": True
    })

    reset_clocks()

# ============================================================
# SAVE / LOAD
# ============================================================

def set_save_status(message):

    global save_status_message
    global save_status_time

    save_status_message = message

    save_status_time = time.time()


def save_file_exists():

    return os.path.exists(
        SAVE_FILE
    )


def build_save_data():

    return {

        "board": board,

        "castling_rights":
            castling_rights.copy(),

        "en_passant_target": (
            list(en_passant_target)
            if en_passant_target is not None
            else None
        ),

        "current_turn": current_turn,

        "game_over": game_over,

        "game_result": game_result,

        "last_move": (
            [
                list(last_move[0]),
                list(last_move[1])
            ]
            if last_move is not None
            else None
        ),

        "move_history":
            move_history.copy(),

        "promotion_pending":
            promotion_pending,

        "promotion_square": (
            list(promotion_square)
            if promotion_square is not None
            else None
        ),

        "promotion_color":
            promotion_color,

        "game_mode": game_mode,

        "player1_name": player1_name,

        "player2_name": player2_name,

        "difficulty": difficulty,

        "time_control": time_control,

        "white_time": white_time,

        "black_time": black_time,

        "board_flipped": board_flipped,

        "board_theme": board_theme,

        "sound_enabled": sound_enabled
    }


def save_game_to_file():

    if move_animation is not None:

        set_save_status(
            "Wait for move..."
        )

        return False

    try:

        with open(
            SAVE_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                build_save_data(),
                file,
                indent=2
            )

        set_save_status(
            "Game saved!"
        )

        return True

    except Exception:

        set_save_status(
            "Save failed"
        )

        return False


def load_game_from_file():

    global board
    global selected_square
    global legal_moves
    global current_turn
    global game_over
    global game_result
    global promotion_pending
    global promotion_square
    global promotion_color
    global en_passant_target
    global bot_thinking
    global bot_move_time
    global last_move
    global move_history
    global undo_stack
    global move_animation
    global game_mode
    global player1_name
    global player2_name
    global difficulty
    global AI_DEPTH
    global time_control
    global white_time
    global black_time
    global clock_last_tick
    global board_flipped
    global board_theme
    global sound_enabled
    global game_screen

    if not save_file_exists():

        set_save_status(
            "No save found"
        )

        return False

    try:

        with open(
            SAVE_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(
                file
            )

    except Exception:

        set_save_status(
            "Load failed"
        )

        return False

    board = data["board"]

    castling_rights.clear()

    castling_rights.update(
        data["castling_rights"]
    )

    en_passant = data.get(
        "en_passant_target"
    )

    en_passant_target = (
        tuple(en_passant)
        if en_passant is not None
        else None
    )

    current_turn = data[
        "current_turn"
    ]

    game_over = data[
        "game_over"
    ]

    game_result = data.get(
        "game_result",
        ""
    )

    saved_last_move = data.get(
        "last_move"
    )

    last_move = (
        (
            tuple(saved_last_move[0]),
            tuple(saved_last_move[1])
        )
        if saved_last_move is not None
        else None
    )

    move_history = data.get(
        "move_history",
        []
    ).copy()

    promotion_pending = data.get(
        "promotion_pending",
        False
    )

    saved_promo_square = data.get(
        "promotion_square"
    )

    promotion_square = (
        tuple(saved_promo_square)
        if saved_promo_square is not None
        else None
    )

    promotion_color = data.get(
        "promotion_color"
    )

    game_mode = data.get(
        "game_mode",
        "computer"
    )

    player1_name = data.get(
        "player1_name",
        "Player 1"
    )

    player2_name = data.get(
        "player2_name",
        "Player 2"
    )

    difficulty = data.get(
        "difficulty",
        "MEDIUM"
    )

    if difficulty in difficulty_levels:

        AI_DEPTH = difficulty_levels[
            difficulty
        ]

    time_control = data.get(
        "time_control",
        "OFF"
    )

    if time_control not in time_controls:

        time_control = "OFF"

    white_time = float(
        data.get(
            "white_time",
            time_controls[time_control]
        )
    )

    black_time = float(
        data.get(
            "black_time",
            time_controls[time_control]
        )
    )

    clock_last_tick = time.time()

    board_flipped = data.get(
        "board_flipped",
        False
    )

    saved_theme = data.get(
        "board_theme",
        "WOOD"
    )

    if saved_theme in board_themes:

        board_theme = saved_theme

    sound_enabled = data.get(
        "sound_enabled",
        True
    )

    selected_square = None

    legal_moves = []

    undo_stack = []

    move_animation = None

    bot_thinking = False

    bot_move_time = 0

    game_screen = CHESS

    set_save_status(
        "Game loaded!"
    )

    if (
        not game_over
        and
        not promotion_pending
        and
        game_mode == "computer"
        and
        current_turn == "B"
    ):

        start_bot_turn()

    return True

# ============================================================
# DIFFICULTY
# ============================================================

def set_difficulty(level):

    global difficulty
    global AI_DEPTH

    difficulty = level

    AI_DEPTH = difficulty_levels[level]


def cycle_board_theme():

    global board_theme

    index = theme_order.index(
        board_theme
    )

    board_theme = theme_order[
        (index + 1)
        %
        len(theme_order)
    ]


def toggle_board_flip():

    global board_flipped

    board_flipped = not board_flipped


def get_board_colors():

    return board_themes[board_theme]


def cycle_time_control():

    global time_control

    index = time_control_order.index(
        time_control
    )

    time_control = time_control_order[
        (index + 1)
        %
        len(time_control_order)
    ]

    reset_clocks()


def reset_clocks():

    global white_time
    global black_time
    global clock_last_tick

    seconds = time_controls[
        time_control
    ]

    white_time = float(seconds)

    black_time = float(seconds)

    clock_last_tick = time.time()


def format_clock(seconds):

    if seconds < 0:

        seconds = 0

    total = int(seconds)

    minutes = total // 60

    secs = total % 60

    return f"{minutes:02d}:{secs:02d}"


def handle_timeout(color):

    global game_over
    global game_result
    global bot_thinking
    global selected_square
    global legal_moves

    if game_over:
        return

    game_over = True

    bot_thinking = False

    selected_square = None

    legal_moves = []

    play_game_sound(
        "check"
    )

    if color == "W":

        if game_mode == "computer":

            game_result = (
                "COMPUTER WINS - TIME!"
            )

        else:

            game_result = (
                f"{player2_name} WINS - "
                "TIME!"
            )

    else:

        game_result = (
            f"{player1_name} WINS - "
            "TIME!"
        )


def update_clocks():

    global white_time
    global black_time
    global clock_last_tick

    if time_control == "OFF":
        return

    if game_screen != CHESS:
        return

    if game_over:
        return

    now = time.time()

    if clock_last_tick is None:

        clock_last_tick = now

        return

    delta = now - clock_last_tick

    clock_last_tick = now

    if delta > 1.0:

        delta = 1.0

    if current_turn == "W":

        white_time -= delta

        if white_time <= 0:

            white_time = 0

            handle_timeout("W")

    else:

        black_time -= delta

        if black_time <= 0:

            black_time = 0

            handle_timeout("B")


def resign_game():

    global game_over
    global game_result
    global bot_thinking
    global selected_square
    global legal_moves

    if game_over:
        return

    if promotion_pending:
        return

    bot_thinking = False

    selected_square = None

    legal_moves = []

    game_over = True

    if game_mode == "computer":

        game_result = (
            "COMPUTER WINS - RESIGNATION!"
        )

    elif current_turn == "W":

        game_result = (
            f"{player2_name} WINS - "
            "RESIGNATION!"
        )

    else:

        game_result = (
            f"{player1_name} WINS - "
            "RESIGNATION!"
        )


def rematch_game():

    reset_game()

# ============================================================
# BUTTON
# ============================================================

def draw_button(
    rect,
    text,
    active=False,
    disabled=False
):

    mouse = pygame.mouse.get_pos()

    if disabled:

        color = (45, 45, 48)

        text_color = GRAY

    elif active:

        color = BUTTON_ACTIVE

        text_color = WHITE

    elif rect.collidepoint(mouse):

        color = BUTTON_HOVER

        text_color = WHITE

    else:

        color = BUTTON_COLOR

        text_color = WHITE

    pygame.draw.rect(
        screen,
        color,
        rect,
        border_radius=10
    )

    text_image = menu_font.render(
        text,
        True,
        text_color
    )

    text_rect = text_image.get_rect(
        center=rect.center
    )

    screen.blit(
        text_image,
        text_rect
    )

# ============================================================
# MENU TITLE
# ============================================================

def draw_menu_title():

    title = title_font.render(
        "♟ CHESS ♟",
        True,
        WHITE
    )

    title_rect = title.get_rect(
        center=(
            WIDTH // 2,
            150
        )
    )

    screen.blit(
        title,
        title_rect
    )

    subtitle = subtitle_font.render(
        "PYTHON EDITION",
        True,
        GRAY
    )

    subtitle_rect = subtitle.get_rect(
        center=(
            WIDTH // 2,
            215
        )
    )

    screen.blit(
        subtitle,
        subtitle_rect
    )

# ============================================================
# MAIN MENU
# ============================================================

def draw_main_menu():

    screen.fill(
        MENU_COLOR
    )

    draw_menu_title()

    center_x = WIDTH // 2

    button_width = 320

    button_height = 55

    x = center_x - button_width // 2

    play_rect = pygame.Rect(
        x,
        280,
        button_width,
        button_height
    )

    load_rect = pygame.Rect(
        x,
        350,
        button_width,
        button_height
    )

    settings_rect = pygame.Rect(
        x,
        420,
        button_width,
        button_height
    )

    how_rect = pygame.Rect(
        x,
        490,
        button_width,
        button_height
    )

    exit_rect = pygame.Rect(
        x,
        560,
        button_width,
        button_height
    )

    draw_button(
        play_rect,
        "PLAY GAME"
    )

    draw_button(
        load_rect,
        "LOAD GAME",
        disabled=not save_file_exists()
    )

    draw_button(
        settings_rect,
        "SETTINGS"
    )

    draw_button(
        how_rect,
        "HOW TO PLAY"
    )

    draw_button(
        exit_rect,
        "EXIT"
    )

# ============================================================
# GAME MODE MENU
# ============================================================

def draw_game_mode_menu():

    screen.fill(
        MENU_COLOR
    )

    title = title_font.render(
        "GAME MODE",
        True,
        WHITE
    )

    title_rect = title.get_rect(
        center=(
            WIDTH // 2,
            150
        )
    )

    screen.blit(
        title,
        title_rect
    )

    subtitle = subtitle_font.render(
        "Choose how you want to play",
        True,
        GRAY
    )

    subtitle_rect = subtitle.get_rect(
        center=(
            WIDTH // 2,
            215
        )
    )

    screen.blit(
        subtitle,
        subtitle_rect
    )

    button_width = 320

    button_height = 60

    x = WIDTH // 2 - button_width // 2

    computer_rect = pygame.Rect(
        x,
        300,
        button_width,
        button_height
    )

    player_rect = pygame.Rect(
        x,
        380,
        button_width,
        button_height
    )

    back_rect = pygame.Rect(
        x,
        500,
        button_width,
        button_height
    )

    draw_button(
        computer_rect,
        "VS COMPUTER"
    )

    draw_button(
        player_rect,
        "VS PLAYER"
    )

    draw_button(
        back_rect,
        "BACK"
    )

# ============================================================
# PLAYER NAME SCREEN
# ============================================================

def draw_player_names():

    screen.fill(
        MENU_COLOR
    )

    title = title_font.render(
        "PLAYER NAMES",
        True,
        WHITE
    )

    title_rect = title.get_rect(
        center=(
            WIDTH // 2,
            120
        )
    )

    screen.blit(
        title,
        title_rect
    )

    # Player 1

    label_1 = subtitle_font.render(
        "PLAYER 1 - WHITE",
        True,
        WHITE
    )

    label_1_rect = label_1.get_rect(
        center=(
            WIDTH // 2,
            270
        )
    )

    screen.blit(
        label_1,
        label_1_rect
    )

    pygame.draw.rect(
        screen,
        INPUT_ACTIVE
        if active_name_input == 1
        else INPUT_COLOR,
        name_box_1,
        border_radius=8
    )

    text_1 = (
        name_input_1
        if name_input_1
        else "Enter player 1 name"
    )

    color_1 = (
        WHITE
        if name_input_1
        else GRAY
    )

    image_1 = input_font.render(
        text_1,
        True,
        color_1
    )

    screen.blit(
        image_1,
        (
            name_box_1.x + 15,
            name_box_1.y + 13
        )
    )

    # Player 2

    label_2 = subtitle_font.render(
        "PLAYER 2 - BLACK",
        True,
        WHITE
    )

    label_2_rect = label_2.get_rect(
        center=(
            WIDTH // 2,
            380
        )
    )

    screen.blit(
        label_2,
        label_2_rect
    )

    pygame.draw.rect(
        screen,
        INPUT_ACTIVE
        if active_name_input == 2
        else INPUT_COLOR,
        name_box_2,
        border_radius=8
    )

    text_2 = (
        name_input_2
        if name_input_2
        else "Enter player 2 name"
    )

    color_2 = (
        WHITE
        if name_input_2
        else GRAY
    )

    image_2 = input_font.render(
        text_2,
        True,
        color_2
    )

    screen.blit(
        image_2,
        (
            name_box_2.x + 15,
            name_box_2.y + 13
        )
    )

    draw_button(
        start_game_rect,
        "START GAME"
    )

    draw_button(
        back_name_rect,
        "BACK"
    )

# ============================================================
# DIFFICULTY MENU
# ============================================================

def draw_difficulty_menu():

    screen.fill(
        MENU_COLOR
    )

    title = title_font.render(
        "SELECT DIFFICULTY",
        True,
        WHITE
    )

    title_rect = title.get_rect(
        center=(
            WIDTH // 2,
            150
        )
    )

    screen.blit(
        title,
        title_rect
    )

    subtitle = subtitle_font.render(
        "Choose your opponent",
        True,
        GRAY
    )

    subtitle_rect = subtitle.get_rect(
        center=(
            WIDTH // 2,
            215
        )
    )

    screen.blit(
        subtitle,
        subtitle_rect
    )

    button_width = 280

    button_height = 60

    x = WIDTH // 2 - button_width // 2

    easy_rect = pygame.Rect(
        x,
        300,
        button_width,
        button_height
    )

    medium_rect = pygame.Rect(
        x,
        380,
        button_width,
        button_height
    )

    hard_rect = pygame.Rect(
        x,
        460,
        button_width,
        button_height
    )

    back_rect = pygame.Rect(
        x,
        560,
        button_width,
        button_height
    )

    draw_button(
        easy_rect,
        "EASY",
        difficulty == "EASY"
    )

    draw_button(
        medium_rect,
        "MEDIUM",
        difficulty == "MEDIUM"
    )

    draw_button(
        hard_rect,
        "HARD",
        difficulty == "HARD"
    )

    draw_button(
        back_rect,
        "BACK"
    )

# ============================================================
# SETTINGS
# ============================================================

def draw_settings():

    screen.fill(
        MENU_COLOR
    )

    title = title_font.render(
        "SETTINGS",
        True,
        WHITE
    )

    title_rect = title.get_rect(
        center=(
            WIDTH // 2,
            70
        )
    )

    screen.blit(
        title,
        title_rect
    )

    info_lines = [

        f"Difficulty: {difficulty}",

        "Sound: "
        +
        (
            "ON"
            if sound_enabled
            else
            "OFF"
        ),

        f"Board: {board_theme}",

        f"Clock: {time_control}"
    ]

    info_y = 140

    for line in info_lines:

        text = small_font.render(
            line,
            True,
            WHITE
        )

        text_rect = text.get_rect(
            center=(
                WIDTH // 2,
                info_y
            )
        )

        screen.blit(
            text,
            text_rect
        )

        info_y += 28

    preview_size = 24

    preview_x = WIDTH // 2 - preview_size * 2

    preview_y = 260

    light_square, dark_square = get_board_colors()

    for row in range(2):

        for col in range(4):

            color = (
                light_square
                if (row + col) % 2 == 0
                else
                dark_square
            )

            pygame.draw.rect(
                screen,
                color,
                (
                    preview_x
                    +
                    col * preview_size,
                    preview_y
                    +
                    row * preview_size,
                    preview_size,
                    preview_size
                )
            )

    button_width = 300

    button_height = 46

    x = WIDTH // 2 - button_width // 2

    difficulty_rect = pygame.Rect(
        x,
        340,
        button_width,
        button_height
    )

    sound_rect = pygame.Rect(
        x,
        400,
        button_width,
        button_height
    )

    theme_button_rect = pygame.Rect(
        x,
        460,
        button_width,
        button_height
    )

    time_button_rect = pygame.Rect(
        x,
        520,
        button_width,
        button_height
    )

    back_rect = pygame.Rect(
        x,
        600,
        button_width,
        button_height
    )

    draw_button(
        difficulty_rect,
        "CHANGE DIFFICULTY"
    )

    draw_button(
        sound_rect,
        "TOGGLE SOUND"
    )

    draw_button(
        theme_button_rect,
        "CHANGE BOARD THEME"
    )

    draw_button(
        time_button_rect,
        "CHANGE TIME CONTROL"
    )

    draw_button(
        back_rect,
        "BACK"
    )

# ============================================================
# HOW TO PLAY
# ============================================================

def draw_how_to_play():

    screen.fill(
        MENU_COLOR
    )

    title = title_font.render(
        "HOW TO PLAY",
        True,
        WHITE
    )

    title_rect = title.get_rect(
        center=(
            WIDTH // 2,
            100
        )
    )

    screen.blit(
        title,
        title_rect
    )

    instructions = [

        "VS COMPUTER: Play against the AI.",

        "VS PLAYER: Two people play on one PC.",

        "White always moves first.",

        "Click a piece to select it.",

        "Green circles show legal moves.",

        "Red squares show capture moves.",

        "Checkmate wins the game.",

        "Castling and en passant are supported.",

        "Pawns can promote to Queen, Rook, Bishop, or Knight.",

        "Set a chess clock in Settings (5 / 10 / 15 min)."

    ]

    y = 190

    for instruction in instructions:

        text = menu_font.render(
            "• " + instruction,
            True,
            WHITE
        )

        text_rect = text.get_rect(
            center=(
                WIDTH // 2,
                y
            )
        )

        screen.blit(
            text,
            text_rect
        )

        y += 42

    back_rect = pygame.Rect(
        WIDTH // 2 - 140,
        650,
        280,
        55
    )

    draw_button(
        back_rect,
        "BACK"
    )

# ============================================================
# DRAW BOARD
# ============================================================

def draw_board():

    light_square, dark_square = get_board_colors()

    for row in range(8):

        for col in range(8):

            screen_row, screen_col = board_to_screen(
                row,
                col
            )

            if (
                row + col
            ) % 2 == 0:

                color = light_square

            else:

                color = dark_square

            pygame.draw.rect(
                screen,
                color,
                (
                    screen_col * SQUARE_SIZE,
                    screen_row * SQUARE_SIZE,
                    SQUARE_SIZE,
                    SQUARE_SIZE
                )
            )

# ============================================================
# LAST MOVE
# ============================================================

def draw_last_move():

    if last_move is None:
        return

    start, end = last_move

    for row, col in (
        start,
        end
    ):

        surface = pygame.Surface(
            (
                SQUARE_SIZE,
                SQUARE_SIZE
            ),
            pygame.SRCALPHA
        )

        surface.fill(
            (
                LAST_MOVE_COLOR[0],
                LAST_MOVE_COLOR[1],
                LAST_MOVE_COLOR[2],
                110
            )
        )

        pixel_x, pixel_y = square_top_left(
            row,
            col
        )

        screen.blit(
            surface,
            (
                pixel_x,
                pixel_y
            )
        )

# ============================================================
# CHECK
# ============================================================

def draw_check():

    if not is_in_check(
        current_turn
    ):

        return

    king_position = find_king(
        current_turn
    )

    if king_position is None:
        return

    row, col = king_position

    surface = pygame.Surface(
        (
            SQUARE_SIZE,
            SQUARE_SIZE
        ),
        pygame.SRCALPHA
    )

    surface.fill(
        (
            255,
            50,
            50,
            130
        )
    )

    pixel_x, pixel_y = square_top_left(
        row,
        col
    )

    screen.blit(
        surface,
        (
            pixel_x,
            pixel_y
        )
    )

# ============================================================
# SELECTED
# ============================================================

def draw_selected_square():

    if selected_square is None:
        return

    row, col = selected_square

    pixel_x, pixel_y = square_top_left(
        row,
        col
    )

    pygame.draw.rect(
        screen,
        SELECTED_COLOR,
        (
            pixel_x,
            pixel_y,
            SQUARE_SIZE,
            SQUARE_SIZE
        ),
        6
    )

# ============================================================
# LEGAL MOVES
# ============================================================

def draw_legal_moves():

    for row, col in legal_moves:

        pixel_x, pixel_y = square_top_left(
            row,
            col
        )

        center = (

            pixel_x
            +
            SQUARE_SIZE // 2,

            pixel_y
            +
            SQUARE_SIZE // 2
        )

        if board[row][col] is not None:

            pygame.draw.rect(
                screen,
                CAPTURE_COLOR,
                (
                    pixel_x + 7,
                    pixel_y + 7,
                    SQUARE_SIZE - 14,
                    SQUARE_SIZE - 14
                ),
                7
            )

        else:

            pygame.draw.circle(
                screen,
                MOVE_COLOR,
                center,
                13
            )

# ============================================================
# PIECES
# ============================================================

def draw_piece_at(
    piece,
    pixel_x,
    pixel_y
):

    symbol = piece_symbols[piece]

    shadow = piece_font.render(
        symbol,
        True,
        (80, 80, 80)
    )

    screen.blit(
        shadow,
        (
            pixel_x + 4,
            pixel_y + 4
        )
    )

    piece_image = piece_font.render(
        symbol,
        True,
        WHITE
        if piece[0] == "W"
        else BLACK
    )

    screen.blit(
        piece_image,
        (
            pixel_x,
            pixel_y
        )
    )


def draw_pieces():

    skip_squares = set()

    if move_animation is not None:

        skip_squares.add(
            move_animation["start"]
        )

        rook_path = move_animation[
            "rook"
        ]

        if rook_path is not None:

            skip_squares.add(
                rook_path[1]
            )

    for row in range(8):

        for col in range(8):

            if (
                row,
                col
            ) in skip_squares:

                continue

            piece = board[row][col]

            if piece is None:
                continue

            draw_piece_at(
                piece,
                *square_top_left(
                    row,
                    col,
                    8,
                    5
                )
            )

    if move_animation is None:
        return

    progress = ease_out_cubic(
        get_animation_progress()
    )

    start_row, start_col = move_animation[
        "start"
    ]

    end_row, end_col = move_animation[
        "end"
    ]

    start_x, start_y = square_top_left(
        start_row,
        start_col,
        8,
        5
    )

    end_x, end_y = square_top_left(
        end_row,
        end_col,
        8,
        5
    )

    piece_x = (
        start_x
        +
        (end_x - start_x) * progress
    )

    piece_y = (
        start_y
        +
        (end_y - start_y) * progress
    )

    draw_piece_at(
        move_animation["piece"],
        piece_x,
        piece_y
    )

    rook_path = move_animation["rook"]

    if rook_path is None:
        return

    rook_piece, rook_start, rook_end = (
        rook_path
    )

    rook_start_row, rook_start_col = (
        rook_start
    )

    rook_end_row, rook_end_col = (
        rook_end
    )

    rook_start_x, rook_start_y = square_top_left(
        rook_start_row,
        rook_start_col,
        8,
        5
    )

    rook_end_x, rook_end_y = square_top_left(
        rook_end_row,
        rook_end_col,
        8,
        5
    )

    rook_x = (
        rook_start_x
        +
        (rook_end_x - rook_start_x)
        *
        progress
    )

    rook_y = (
        rook_start_y
        +
        (rook_end_y - rook_start_y)
        *
        progress
    )

    draw_piece_at(
        rook_piece,
        rook_x,
        rook_y
    )

# ============================================================
# COORDINATES
# ============================================================

def draw_coordinates():

    files = [
        "a",
        "b",
        "c",
        "d",
        "e",
        "f",
        "g",
        "h"
    ]

    for screen_col in range(8):

        board_col = (
            7 - screen_col
            if board_flipped
            else
            screen_col
        )

        text = coordinate_font.render(
            files[board_col],
            True,
            BLACK
        )

        screen.blit(
            text,
            (
                screen_col * SQUARE_SIZE + 6,
                BOARD_SIZE - 24
            )
        )

    for screen_row in range(8):

        board_row = (
            7 - screen_row
            if board_flipped
            else
            screen_row
        )

        text = coordinate_font.render(
            str(8 - board_row),
            True,
            BLACK
        )

        screen.blit(
            text,
            (
                5,
                screen_row * SQUARE_SIZE + 3
            )
        )

# ============================================================
# PLAYER TURN NAME
# ============================================================

def get_current_player_name():

    if current_turn == "W":

        return player1_name

    if game_mode == "computer":

        return "Computer"

    return player2_name

# ============================================================
# CHESS PANEL
# ============================================================

def draw_chess_panel():

    panel_x = BOARD_SIZE

    pygame.draw.rect(
        screen,
        PANEL_COLOR,
        (
            panel_x,
            0,
            SIDE_PANEL_WIDTH,
            HEIGHT
        )
    )

    title = subtitle_font.render(
        "PYTHON CHESS",
        True,
        WHITE
    )

    title_rect = title.get_rect(
        center=(
            panel_x
            +
            SIDE_PANEL_WIDTH // 2,
            40
        )
    )

    screen.blit(
        title,
        title_rect
    )

    mode_text = (
        "VS COMPUTER"
        if game_mode == "computer"
        else
        "VS PLAYER"
    )

    mode_image = small_font.render(
        mode_text,
        True,
        GRAY
    )

    mode_rect = mode_image.get_rect(
        center=(
            panel_x
            +
            SIDE_PANEL_WIDTH // 2,
            78
        )
    )

    screen.blit(
        mode_image,
        mode_rect
    )

    if game_mode == "computer":

        difficulty_text = small_font.render(
            f"Difficulty: {difficulty}",
            True,
            GRAY
        )

        difficulty_rect = difficulty_text.get_rect(
            center=(
                panel_x
                +
                SIDE_PANEL_WIDTH // 2,
                105
            )
        )

        screen.blit(
            difficulty_text,
            difficulty_rect
        )

        if time_control != "OFF":

            clock_info = small_font.render(
                f"Clock: {time_control}",
                True,
                GRAY
            )

            clock_info_rect = clock_info.get_rect(
                center=(
                    panel_x
                    +
                    SIDE_PANEL_WIDTH // 2,
                    125
                )
            )

            screen.blit(
                clock_info,
                clock_info_rect
            )

    else:

        player_text = small_font.render(
            f"{player1_name} vs {player2_name}",
            True,
            GRAY
        )

        player_rect = player_text.get_rect(
            center=(
                panel_x
                +
                SIDE_PANEL_WIDTH // 2,
                105
            )
        )

        screen.blit(
            player_text,
            player_rect
        )

        if time_control != "OFF":

            clock_info = small_font.render(
                f"Clock: {time_control}",
                True,
                GRAY
            )

            clock_info_rect = clock_info.get_rect(
                center=(
                    panel_x
                    +
                    SIDE_PANEL_WIDTH // 2,
                    125
                )
            )

            screen.blit(
                clock_info,
                clock_info_rect
            )

    if game_over:

        turn_text = "GAME OVER"

    elif bot_thinking:

        turn_text = "COMPUTER THINKING..."

    else:

        turn_text = (
            get_current_player_name()
            +
            "'S TURN"
        )

    turn_image = menu_font.render(
        turn_text,
        True,
        WHITE
    )

    turn_rect = turn_image.get_rect(
        center=(
            panel_x
            +
            SIDE_PANEL_WIDTH // 2,
            155
        )
    )

    screen.blit(
        turn_image,
        turn_rect
    )

    # Color

    if not game_over:

        color_text = small_font.render(
            (
                "WHITE"
                if current_turn == "W"
                else
                "BLACK"
            ),
            True,
            GRAY
        )

        color_rect = color_text.get_rect(
            center=(
                panel_x
                +
                SIDE_PANEL_WIDTH // 2,
                185
            )
        )

        screen.blit(
            color_text,
            color_rect
        )

    clock_offset = 0

    if time_control != "OFF":

        clock_offset = 70

        box_width = 95

        box_height = 42

        gap = 12

        total_width = box_width * 2 + gap

        start_x = (
            panel_x
            +
            (
                SIDE_PANEL_WIDTH
                -
                total_width
            )
            //
            2
        )

        clock_y = 205

        clocks = [

            (
                "W",
                white_time,
                start_x
            ),

            (
                "B",
                black_time,
                start_x + box_width + gap
            )
        ]

        for (
            color_key,
            seconds_left,
            box_x
        ) in clocks:

            active = (
                current_turn == color_key
                and
                not game_over
            )

            low_time = (
                seconds_left <= 30
            )

            box_rect = pygame.Rect(
                box_x,
                clock_y,
                box_width,
                box_height
            )

            pygame.draw.rect(
                screen,
                BUTTON_HOVER
                if active
                else BUTTON_COLOR,
                box_rect,
                border_radius=8
            )

            if active:

                pygame.draw.rect(
                    screen,
                    YELLOW,
                    box_rect,
                    2,
                    border_radius=8
                )

            time_color = (
                RED
                if low_time
                else WHITE
            )

            time_image = menu_font.render(
                format_clock(
                    seconds_left
                ),
                True,
                time_color
            )

            time_rect = time_image.get_rect(
                center=box_rect.center
            )

            screen.blit(
                time_image,
                time_rect
            )

    if (
        not game_over
        and
        is_in_check(current_turn)
    ):

        check_text = small_font.render(
            "CHECK!",
            True,
            RED
        )

        check_rect = check_text.get_rect(
            center=(
                panel_x
                +
                SIDE_PANEL_WIDTH // 2,
                215 + clock_offset
            )
        )

        screen.blit(
            check_text,
            check_rect
        )

    moves_title = small_font.render(
        "MOVES",
        True,
        WHITE
    )

    moves_title_rect = moves_title.get_rect(
        center=(
            panel_x
            +
            SIDE_PANEL_WIDTH // 2,
            250 + clock_offset
        )
    )

    screen.blit(
        moves_title,
        moves_title_rect
    )

    move_lines = []

    for i in range(
        0,
        len(move_history),
        2
    ):

        number = (i // 2) + 1

        white_move = move_history[i]

        black_move = ""

        if i + 1 < len(move_history):

            black_move = move_history[
                i + 1
            ]

        move_lines.append(
            f"{number}. {white_move}"
            +
            (
                f"  {black_move}"
                if black_move
                else
                ""
            )
        )

    max_lines = 4

    visible_lines = move_lines[
        -max_lines:
    ]

    list_y = 275 + clock_offset

    if not visible_lines:

        empty_text = small_font.render(
            "No moves yet",
            True,
            GRAY
        )

        empty_rect = empty_text.get_rect(
            center=(
                panel_x
                +
                SIDE_PANEL_WIDTH // 2,
                list_y + 20
            )
        )

        screen.blit(
            empty_text,
            empty_rect
        )

    else:

        for index, line in enumerate(
            visible_lines
        ):

            line_image = small_font.render(
                line,
                True,
                GRAY
            )

            screen.blit(
                line_image,
                (
                    panel_x + 28,
                    list_y
                    +
                    index * 22
                )
            )

    button_width = SIDE_PANEL_WIDTH - 80

    half_width = (
        button_width - 10
    ) // 2

    undo_rect = pygame.Rect(
        panel_x + 40,
        450,
        half_width,
        40
    )

    flip_rect = pygame.Rect(
        panel_x + 40 + half_width + 10,
        450,
        half_width,
        40
    )

    resign_rect = pygame.Rect(
        panel_x + 40,
        500,
        half_width,
        40
    )

    rematch_rect = pygame.Rect(
        panel_x + 40 + half_width + 10,
        500,
        half_width,
        40
    )

    save_rect = pygame.Rect(
        panel_x + 40,
        550,
        half_width,
        40
    )

    load_rect = pygame.Rect(
        panel_x + 40 + half_width + 10,
        550,
        half_width,
        40
    )

    menu_rect = pygame.Rect(
        panel_x + 40,
        600,
        button_width,
        40
    )

    draw_button(
        undo_rect,
        "UNDO",
        disabled=len(undo_stack) == 0
    )

    draw_button(
        flip_rect,
        "FLIP",
        active=board_flipped
    )

    draw_button(
        resign_rect,
        "RESIGN",
        disabled=game_over
    )

    draw_button(
        rematch_rect,
        "REMATCH"
    )

    draw_button(
        save_rect,
        "SAVE"
    )

    draw_button(
        load_rect,
        "LOAD",
        disabled=not save_file_exists()
    )

    draw_button(
        menu_rect,
        "MAIN MENU"
    )

    if (
        save_status_message
        and
        time.time() - save_status_time < 2.0
    ):

        status_image = small_font.render(
            save_status_message,
            True,
            GREEN
        )

        status_rect = status_image.get_rect(
            center=(
                panel_x
                +
                SIDE_PANEL_WIDTH // 2,
                655
            )
        )

        screen.blit(
            status_image,
            status_rect
        )

# ============================================================
# GAME OVER
# ============================================================

def draw_game_over():

    overlay = pygame.Surface(
        (
            BOARD_SIZE,
            BOARD_SIZE
        ),
        pygame.SRCALPHA
    )

    overlay.fill(
        (
            0,
            0,
            0,
            160
        )
    )

    screen.blit(
        overlay,
        (0, 0)
    )

    result_image = message_font.render(
        game_result,
        True,
        WHITE
    )

    result_rect = result_image.get_rect(
        center=(
            BOARD_SIZE // 2,
            BOARD_SIZE // 2
        )
    )

    screen.blit(
        result_image,
        result_rect
    )

# ============================================================
# CHESS SCREEN
# ============================================================

def draw_chess():

    screen.fill(
        PANEL_COLOR
    )

    draw_board()

    draw_last_move()

    draw_check()

    draw_selected_square()

    draw_legal_moves()

    draw_pieces()

    draw_coordinates()

    draw_chess_panel()

    if promotion_pending:

        draw_promotion_menu()

    if game_over:

        draw_game_over()

# ============================================================
# START PLAYER GAME
# ============================================================

def start_player_game():

    global player1_name
    global player2_name

    player1_name = (
        name_input_1.strip()
        if name_input_1.strip()
        else
        "Player 1"
    )

    player2_name = (
        name_input_2.strip()
        if name_input_2.strip()
        else
        "Player 2"
    )

    reset_game()

# ============================================================
# MAIN LOOP
# ============================================================

running = True

while running:

    # ========================================================
    # EVENTS
    # ========================================================

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        # ====================================================
        # KEYBOARD INPUT
        # ====================================================

        if event.type == pygame.KEYDOWN:

            if game_screen == PLAYER_NAMES:

                if event.key == pygame.K_TAB:

                    if active_name_input == 1:

                        active_name_input = 2

                    else:

                        active_name_input = 1

                elif event.key == pygame.K_BACKSPACE:

                    if active_name_input == 1:

                        name_input_1 = (
                            name_input_1[:-1]
                        )

                    else:

                        name_input_2 = (
                            name_input_2[:-1]
                        )

                elif event.key == pygame.K_RETURN:

                    if active_name_input == 1:

                        active_name_input = 2

                    else:

                        start_player_game()

                        game_screen = CHESS

                else:

                    if len(event.unicode) > 0:

                        if (
                            event.unicode.isprintable()
                            and
                            len(
                                name_input_1
                                if active_name_input == 1
                                else
                                name_input_2
                            ) < 18
                        ):

                            if active_name_input == 1:

                                name_input_1 += (
                                    event.unicode
                                )

                            else:

                                name_input_2 += (
                                    event.unicode
                                )

        # ====================================================
        # MAIN MENU
        # ====================================================

        if (
            event.type
            ==
            pygame.MOUSEBUTTONDOWN
            and
            game_screen == MENU
        ):

            mouse_x, mouse_y = event.pos

            center_x = WIDTH // 2

            button_width = 320

            button_height = 55

            x = center_x - button_width // 2

            play_rect = pygame.Rect(
                x,
                280,
                button_width,
                button_height
            )

            load_rect = pygame.Rect(
                x,
                350,
                button_width,
                button_height
            )

            settings_rect = pygame.Rect(
                x,
                420,
                button_width,
                button_height
            )

            how_rect = pygame.Rect(
                x,
                490,
                button_width,
                button_height
            )

            exit_rect = pygame.Rect(
                x,
                560,
                button_width,
                button_height
            )

            if play_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                game_screen = GAME_MODE_MENU

            elif load_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                if save_file_exists():

                    load_game_from_file()

            elif settings_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                game_screen = SETTINGS

            elif how_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                game_screen = HOW_TO_PLAY

            elif exit_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                running = False

        # ====================================================
        # GAME MODE MENU
        # ====================================================

        elif (
            event.type
            ==
            pygame.MOUSEBUTTONDOWN
            and
            game_screen == GAME_MODE_MENU
        ):

            mouse_x, mouse_y = event.pos

            button_width = 320

            button_height = 60

            x = WIDTH // 2 - button_width // 2

            computer_rect = pygame.Rect(
                x,
                300,
                button_width,
                button_height
            )

            player_rect = pygame.Rect(
                x,
                380,
                button_width,
                button_height
            )

            back_rect = pygame.Rect(
                x,
                500,
                button_width,
                button_height
            )

            if computer_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                game_mode = "computer"

                game_screen = DIFFICULTY_MENU

            elif player_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                game_mode = "player"

                name_input_1 = ""

                name_input_2 = ""

                active_name_input = 1

                game_screen = PLAYER_NAMES

            elif back_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                game_screen = MENU

        # ====================================================
        # PLAYER NAMES
        # ====================================================

        elif (
            event.type
            ==
            pygame.MOUSEBUTTONDOWN
            and
            game_screen == PLAYER_NAMES
        ):

            mouse_x, mouse_y = event.pos

            if name_box_1.collidepoint(
                mouse_x,
                mouse_y
            ):

                active_name_input = 1

            elif name_box_2.collidepoint(
                mouse_x,
                mouse_y
            ):

                active_name_input = 2

            elif start_game_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                start_player_game()

                game_screen = CHESS

            elif back_name_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                game_screen = GAME_MODE_MENU

        # ====================================================
        # DIFFICULTY
        # ====================================================

        elif (
            event.type
            ==
            pygame.MOUSEBUTTONDOWN
            and
            game_screen == DIFFICULTY_MENU
        ):

            mouse_x, mouse_y = event.pos

            button_width = 280

            button_height = 60

            x = WIDTH // 2 - button_width // 2

            easy_rect = pygame.Rect(
                x,
                300,
                button_width,
                button_height
            )

            medium_rect = pygame.Rect(
                x,
                380,
                button_width,
                button_height
            )

            hard_rect = pygame.Rect(
                x,
                460,
                button_width,
                button_height
            )

            back_rect = pygame.Rect(
                x,
                560,
                button_width,
                button_height
            )

            if easy_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                set_difficulty(
                    "EASY"
                )

                reset_game()

                game_screen = CHESS

            elif medium_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                set_difficulty(
                    "MEDIUM"
                )

                reset_game()

                game_screen = CHESS

            elif hard_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                set_difficulty(
                    "HARD"
                )

                reset_game()

                game_screen = CHESS

            elif back_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                game_screen = GAME_MODE_MENU

        # ====================================================
        # SETTINGS
        # ====================================================

        elif (
            event.type
            ==
            pygame.MOUSEBUTTONDOWN
            and
            game_screen == SETTINGS
        ):

            mouse_x, mouse_y = event.pos

            button_width = 300

            button_height = 46

            x = WIDTH // 2 - button_width // 2

            difficulty_rect = pygame.Rect(
                x,
                340,
                button_width,
                button_height
            )

            sound_rect = pygame.Rect(
                x,
                400,
                button_width,
                button_height
            )

            theme_button_rect = pygame.Rect(
                x,
                460,
                button_width,
                button_height
            )

            time_button_rect = pygame.Rect(
                x,
                520,
                button_width,
                button_height
            )

            back_rect = pygame.Rect(
                x,
                600,
                button_width,
                button_height
            )

            if difficulty_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                game_screen = DIFFICULTY_MENU

            elif sound_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                sound_enabled = not sound_enabled

            elif theme_button_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                cycle_board_theme()

            elif time_button_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                cycle_time_control()

            elif back_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                game_screen = MENU

        # ====================================================
        # HOW TO PLAY
        # ====================================================

        elif (
            event.type
            ==
            pygame.MOUSEBUTTONDOWN
            and
            game_screen == HOW_TO_PLAY
        ):

            mouse_x, mouse_y = event.pos

            back_rect = pygame.Rect(
                WIDTH // 2 - 140,
                650,
                280,
                55
            )

            if back_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                game_screen = MENU

        # ====================================================
        # CHESS GAME
        # ====================================================

        elif (
            event.type
            ==
            pygame.MOUSEBUTTONDOWN
            and
            game_screen == CHESS
        ):

            mouse_x, mouse_y = event.pos

            # -----------------------------------------------
            # PANEL BUTTONS
            # -----------------------------------------------

            button_width = SIDE_PANEL_WIDTH - 80

            half_width = (
                button_width - 10
            ) // 2

            undo_rect = pygame.Rect(
                BOARD_SIZE + 40,
                450,
                half_width,
                40
            )

            flip_rect = pygame.Rect(
                BOARD_SIZE + 40 + half_width + 10,
                450,
                half_width,
                40
            )

            resign_rect = pygame.Rect(
                BOARD_SIZE + 40,
                500,
                half_width,
                40
            )

            rematch_rect = pygame.Rect(
                BOARD_SIZE + 40 + half_width + 10,
                500,
                half_width,
                40
            )

            save_rect = pygame.Rect(
                BOARD_SIZE + 40,
                550,
                half_width,
                40
            )

            load_rect = pygame.Rect(
                BOARD_SIZE + 40 + half_width + 10,
                550,
                half_width,
                40
            )

            menu_rect = pygame.Rect(
                BOARD_SIZE + 40,
                600,
                button_width,
                40
            )

            if rematch_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                rematch_game()

                continue

            if menu_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                reset_game()

                game_screen = MENU

                continue

            if save_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                save_game_to_file()

                continue

            if load_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                if save_file_exists():

                    load_game_from_file()

                continue

            if flip_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                toggle_board_flip()

                continue

            if undo_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                if move_animation is None:

                    undo_move()

                continue

            if resign_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                if move_animation is None:

                    resign_game()

                continue

            # -----------------------------------------------
            # BOT TURN
            # -----------------------------------------------

            if (
                game_mode == "computer"
                and
                bot_thinking
            ):

                continue

            if move_animation is not None:
                continue

            if game_over:
                continue

            if promotion_pending:

                for (
                    option,
                    rect
                ) in get_promotion_option_rects():

                    if rect.collidepoint(
                        mouse_x,
                        mouse_y
                    ):

                        choose_promotion(
                            option
                        )

                        break

                continue

            # -----------------------------------------------
            # BOARD
            # -----------------------------------------------

            if (
                mouse_x >= BOARD_SIZE
                or
                mouse_y >= BOARD_SIZE
            ):

                continue

            col = (
                mouse_x
                //
                SQUARE_SIZE
            )

            row = (
                mouse_y
                //
                SQUARE_SIZE
            )

            row, col = screen_to_board(
                row,
                col
            )

            clicked_square = (
                row,
                col
            )

            piece = board[row][col]

            # -----------------------------------------------
            # COMPUTER MODE
            # -----------------------------------------------

            if (
                game_mode == "computer"
                and
                current_turn != "W"
            ):

                continue

            # -----------------------------------------------
            # SELECT
            # -----------------------------------------------

            if selected_square is None:

                if piece is not None:

                    if piece[0] == current_turn:

                        selected_square = (
                            row,
                            col
                        )

                        legal_moves = get_legal_moves(
                            selected_square
                        )

            # -----------------------------------------------
            # SECOND CLICK
            # -----------------------------------------------

            else:

                if (
                    piece is not None
                    and
                    piece[0] == current_turn
                ):

                    selected_square = (
                        row,
                        col
                    )

                    legal_moves = get_legal_moves(
                        selected_square
                    )

                elif (
                    clicked_square
                    in
                    legal_moves
                ):

                    start_move_animation(
                        selected_square,
                        clicked_square,
                        auto_promote=False,
                        source="human"
                    )

                else:

                    selected_square = None

                    legal_moves = []

    # ========================================================
    # ANIMATION
    # ========================================================

    if game_screen == CHESS:

        update_move_animation()

    # ========================================================
    # CLOCK
    # ========================================================

    if game_screen == CHESS:

        update_clocks()

    # ========================================================
    # BOT
    # ========================================================

    if (
        game_screen == CHESS
        and
        game_mode == "computer"
    ):

        execute_bot_turn()

    # ========================================================
    # DRAW
    # ========================================================

    if game_screen == MENU:

        draw_main_menu()

    elif game_screen == GAME_MODE_MENU:

        draw_game_mode_menu()

    elif game_screen == PLAYER_NAMES:

        draw_player_names()

    elif game_screen == DIFFICULTY_MENU:

        draw_difficulty_menu()

    elif game_screen == SETTINGS:

        draw_settings()

    elif game_screen == HOW_TO_PLAY:

        draw_how_to_play()

    elif game_screen == CHESS:

        draw_chess()

    pygame.display.flip()

    clock.tick(60)

pygame.quit()