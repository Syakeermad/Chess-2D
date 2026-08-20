import pygame
import random
import time

# ============================================================
# INITIALIZE
# ============================================================

pygame.init()

# ============================================================
# WINDOW
# ============================================================

BOARD_SIZE = 800
SIDE_PANEL_WIDTH = 240

WIDTH = BOARD_SIZE + SIDE_PANEL_WIDTH
HEIGHT = 800

SQUARE_SIZE = BOARD_SIZE // 8

screen = pygame.display.set_mode(
    (WIDTH, HEIGHT)
)

pygame.display.set_caption(
    "Python Chess - Player vs Computer"
)

clock = pygame.time.Clock()

# ============================================================
# COLORS
# ============================================================

LIGHT_SQUARE = (240, 217, 181)
DARK_SQUARE = (181, 136, 99)

SELECTED_COLOR = (246, 246, 105)

MOVE_COLOR = (80, 170, 90)
CAPTURE_COLOR = (210, 80, 80)
CHECK_COLOR = (230, 70, 70)

PANEL_COLOR = (35, 35, 35)
PANEL_BUTTON = (75, 75, 75)
PANEL_BUTTON_HOVER = (100, 100, 100)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# ============================================================
# FONTS
# ============================================================

piece_font = pygame.font.SysFont(
    "segoeuisymbol",
    80
)

title_font = pygame.font.SysFont(
    "arial",
    27,
    bold=True
)

turn_font = pygame.font.SysFont(
    "arial",
    21,
    bold=True
)

coordinate_font = pygame.font.SysFont(
    "arial",
    18,
    bold=True
)

button_font = pygame.font.SysFont(
    "arial",
    20,
    bold=True
)

message_font = pygame.font.SysFont(
    "arial",
    36,
    bold=True
)

small_font = pygame.font.SysFont(
    "arial",
    17,
    bold=True
)

promotion_font = pygame.font.SysFont(
    "segoeuisymbol",
    65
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

# ============================================================
# PIECE VALUES
# ============================================================

piece_values = {

    "P": 1,
    "N": 3,
    "B": 3,
    "R": 5,
    "Q": 9,
    "K": 100
}

# ============================================================
# CREATE BOARD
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

# ============================================================
# GAME VARIABLES
# ============================================================

board = create_initial_board()

selected_square = None

legal_moves = []

current_turn = "W"

game_over = False

game_result = ""

# ============================================================
# PROMOTION
# ============================================================

promotion_pending = False

promotion_square = None

promotion_color = None

# ============================================================
# EN PASSANT
# ============================================================

en_passant_target = None

# ============================================================
# CASTLING
# ============================================================

castling_rights = {

    "WK": True,
    "WKR": True,
    "WQR": True,

    "BK": True,
    "BKR": True,
    "BQR": True
}

# ============================================================
# BOT
# ============================================================

BOT_COLOR = "B"

bot_thinking = False

bot_move_time = 0

# ============================================================
# GET PIECE COLOR
# ============================================================

def get_piece_color(piece):

    if piece is None:
        return None

    return piece[0]

# ============================================================
# BOARD CHECK
# ============================================================

def is_inside_board(row, col):

    return (
        0 <= row < 8
        and
        0 <= col < 8
    )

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

    color = get_piece_color(piece)

    # WHITE

    if color == "W":

        # One step

        if (
            end_col == start_col
            and
            end_row == start_row - 1
            and
            board[end_row][end_col] is None
        ):

            return True

        # Two steps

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

        # Capture

        if (
            abs(end_col - start_col) == 1
            and
            end_row == start_row - 1
            and
            board[end_row][end_col] is not None
            and
            get_piece_color(
                board[end_row][end_col]
            ) == "B"
        ):

            return True

    # BLACK

    else:

        # One step

        if (
            end_col == start_col
            and
            end_row == start_row + 1
            and
            board[end_row][end_col] is None
        ):

            return True

        # Two steps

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

        # Capture

        if (
            abs(end_col - start_col) == 1
            and
            end_row == start_row + 1
            and
            board[end_row][end_col] is not None
            and
            get_piece_color(
                board[end_row][end_col]
            ) == "W"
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

    color = piece[0]

    if color == "W":

        if (
            end_row == start_row - 1
            and
            abs(end_col - start_col) == 1
        ):

            if board[start_row][end_col] == "BP":

                return True

    else:

        if (
            end_row == start_row + 1
            and
            abs(end_col - start_col) == 1
        ):

            if board[start_row][end_col] == "WP":

                return True

    return False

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
        (
            row_difference
            +
            col_difference
            > 0
        )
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

    # Same row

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

    # Same column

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

        if (
            get_piece_color(destination)
            ==
            get_piece_color(piece)
        ):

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

    elif piece_type == "N":

        return is_valid_knight_move(
            start_row,
            start_col,
            end_row,
            end_col
        )

    elif piece_type == "B":

        return is_valid_bishop_move(
            start_row,
            start_col,
            end_row,
            end_col
        )

    elif piece_type == "R":

        return is_valid_rook_move(
            start_row,
            start_col,
            end_row,
            end_col
        )

    elif piece_type == "Q":

        return is_valid_queen_move(
            start_row,
            start_col,
            end_row,
            end_col
        )

    elif piece_type == "K":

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

                return (
                    row,
                    col
                )

    return None

# ============================================================
# SQUARE ATTACKED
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

            if (
                piece[0]
                !=
                attacking_color
            ):

                continue

            piece_type = piece[1]

            # Pawn

            if piece_type == "P":

                direction = (
                    -1
                    if attacking_color == "W"
                    else 1
                )

                if (
                    target_row
                    ==
                    row + direction
                    and
                    abs(target_col - col) == 1
                ):

                    return True

            # Knight

            elif piece_type == "N":

                if is_valid_knight_move(
                    row,
                    col,
                    target_row,
                    target_col
                ):

                    return True

            # King

            elif piece_type == "K":

                if is_valid_king_move(
                    row,
                    col,
                    target_row,
                    target_col
                ):

                    return True

            # Rook

            elif piece_type == "R":

                if is_valid_rook_move(
                    row,
                    col,
                    target_row,
                    target_col
                ):

                    return True

            # Bishop

            elif piece_type == "B":

                if is_valid_bishop_move(
                    row,
                    col,
                    target_row,
                    target_col
                ):

                    return True

            # Queen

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
# SIMULATE NORMAL MOVE
# ============================================================

def simulate_move(start, end):

    start_row, start_col = start

    end_row, end_col = end

    moving_piece = board[start_row][start_col]

    captured_piece = board[end_row][end_col]

    board[end_row][end_col] = moving_piece

    board[start_row][start_col] = None

    return captured_piece

# ============================================================
# UNDO NORMAL MOVE
# ============================================================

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

    # --------------------------------------------------------
    # EN PASSANT SIMULATION
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # NORMAL SIMULATION
    # --------------------------------------------------------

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
# CASTLING MOVES
# ============================================================

def get_castling_moves(color):

    moves = []

    # WHITE

    if color == "W":

        # Kingside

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

        # Queenside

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

    # BLACK

    else:

        # Kingside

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

        # Queenside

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
# LEGAL MOVES FOR PIECE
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

    # Castling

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

# ============================================================
# COMPLETE PROMOTION
# ============================================================

def complete_promotion(piece_type):

    global promotion_pending
    global promotion_square
    global promotion_color

    row, col = promotion_square

    board[row][col] = (
        promotion_color
        +
        piece_type
    )

    promotion_pending = False

    promotion_square = None

    promotion_color = None

# ============================================================
# MAKE MOVE
# ============================================================

def move_piece(start, end):

    global en_passant_target

    start_row, start_col = start

    end_row, end_col = end

    piece = board[start_row][start_col]

    captured_piece = board[end_row][end_col]

    old_en_passant = en_passant_target

    en_passant_target = None

    # --------------------------------------------------------
    # EN PASSANT
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # CASTLING
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # EN PASSANT TARGET
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # PROMOTION
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # KING RIGHTS
    # --------------------------------------------------------

    if piece == "WK":

        castling_rights["WK"] = False

    elif piece == "BK":

        castling_rights["BK"] = False

    # --------------------------------------------------------
    # ROOK RIGHTS
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # CAPTURED ROOK
    # --------------------------------------------------------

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
# BOT MOVE SCORING
# ============================================================

def score_bot_move(start, end):

    score = 0

    destination = board[
        end[0]
    ][
        end[1]
    ]

    # --------------------------------------------------------
    # CAPTURE VALUE
    # --------------------------------------------------------

    if destination is not None:

        captured_value = piece_values[
            destination[1]
        ]

        score += captured_value * 100

    # --------------------------------------------------------
    # CENTER CONTROL
    # --------------------------------------------------------

    center_squares = [
        (3, 3),
        (3, 4),
        (4, 3),
        (4, 4)
    ]

    if end in center_squares:

        score += 10

    # --------------------------------------------------------
    # PAWN ADVANCEMENT
    # --------------------------------------------------------

    piece = board[
        start[0]
    ][
        start[1]
    ]

    if piece == "BP":

        score += end[0]

    # --------------------------------------------------------
    # RANDOMNESS
    # --------------------------------------------------------

    score += random.randint(
        0,
        5
    )

    return score

# ============================================================
# BOT CHOOSE MOVE
# ============================================================

def choose_bot_move():

    moves = get_all_legal_moves(
        BOT_COLOR
    )

    if not moves:
        return None

    best_score = -999999

    best_moves = []

    for start, end in moves:

        score = score_bot_move(
            start,
            end
        )

        if score > best_score:

            best_score = score

            best_moves = [
                (
                    start,
                    end
                )
            ]

        elif score == best_score:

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
# START BOT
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

    if not bot_thinking:

        bot_thinking = True

        bot_move_time = time.time()

# ============================================================
# EXECUTE BOT
# ============================================================

def execute_bot_turn():

    global bot_thinking
    global current_turn
    global selected_square
    global legal_moves
    global game_over
    global game_result

    if not bot_thinking:
        return

    # Small thinking delay

    if (
        time.time()
        -
        bot_move_time
        <
        0.7
    ):

        return

    move = choose_bot_move()

    bot_thinking = False

    if move is None:

        if is_in_check(
            BOT_COLOR
        ):

            game_over = True

            game_result = (
                "YOU WIN - CHECKMATE!"
            )

        else:

            game_over = True

            game_result = (
                "STALEMATE - DRAW!"
            )

        return

    start, end = move

    move_piece(
        start,
        end
    )

    # Promotion

    if promotion_pending:

        # Bot automatically promotes to queen

        complete_promotion("Q")

    current_turn = "W"

    selected_square = None

    legal_moves = []

    # Check game state

    if is_checkmate(
        current_turn
    ):

        game_over = True

        game_result = (
            "COMPUTER WINS - CHECKMATE!"
        )

    elif is_stalemate(
        current_turn
    ):

        game_over = True

        game_result = (
            "STALEMATE - DRAW!"
        )

# ============================================================
# RESET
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

    castling_rights.update({

        "WK": True,
        "WKR": True,
        "WQR": True,

        "BK": True,
        "BKR": True,
        "BQR": True
    })

# ============================================================
# DRAW BOARD
# ============================================================

def draw_board():

    for row in range(8):

        for col in range(8):

            if (
                row + col
            ) % 2 == 0:

                color = LIGHT_SQUARE

            else:

                color = DARK_SQUARE

            pygame.draw.rect(
                screen,
                color,
                (
                    col * SQUARE_SIZE,
                    row * SQUARE_SIZE,
                    SQUARE_SIZE,
                    SQUARE_SIZE
                )
            )

# ============================================================
# DRAW CHECK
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

    screen.blit(
        surface,
        (
            col * SQUARE_SIZE,
            row * SQUARE_SIZE
        )
    )

# ============================================================
# SELECTED
# ============================================================

def draw_selected_square():

    if selected_square is None:
        return

    row, col = selected_square

    pygame.draw.rect(
        screen,
        SELECTED_COLOR,
        (
            col * SQUARE_SIZE,
            row * SQUARE_SIZE,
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

        center = (
            col * SQUARE_SIZE
            +
            SQUARE_SIZE // 2,

            row * SQUARE_SIZE
            +
            SQUARE_SIZE // 2
        )

        if board[row][col] is not None:

            pygame.draw.rect(
                screen,
                CAPTURE_COLOR,
                (
                    col * SQUARE_SIZE + 7,
                    row * SQUARE_SIZE + 7,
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

def draw_pieces():

    for row in range(8):

        for col in range(8):

            piece = board[row][col]

            if piece is None:
                continue

            symbol = piece_symbols[
                piece
            ]

            # Shadow

            shadow = piece_font.render(
                symbol,
                True,
                (80, 80, 80)
            )

            screen.blit(
                shadow,
                (
                    col * SQUARE_SIZE + 12,
                    row * SQUARE_SIZE + 9
                )
            )

            # Piece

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
                    col * SQUARE_SIZE + 8,
                    row * SQUARE_SIZE + 5
                )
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

    for col in range(8):

        text = coordinate_font.render(
            files[col],
            True,
            BLACK
        )

        screen.blit(
            text,
            (
                col * SQUARE_SIZE + 6,
                BOARD_SIZE - 24
            )
        )

    for row in range(8):

        text = coordinate_font.render(
            str(8 - row),
            True,
            BLACK
        )

        screen.blit(
            text,
            (
                5,
                row * SQUARE_SIZE + 3
            )
        )

# ============================================================
# SIDE PANEL
# ============================================================

def draw_side_panel():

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

    # Title

    title = title_font.render(
        "PYTHON CHESS",
        True,
        WHITE
    )

    title_rect = title.get_rect(
        center=(
            panel_x + SIDE_PANEL_WIDTH // 2,
            45
        )
    )

    screen.blit(
        title,
        title_rect
    )

    # Separator

    pygame.draw.line(
        screen,
        (100, 100, 100),
        (
            panel_x + 20,
            75
        ),
        (
            panel_x + SIDE_PANEL_WIDTH - 20,
            75
        ),
        2
    )

    # Mode

    mode_text = small_font.render(
        "PLAYER vs COMPUTER",
        True,
        (180, 180, 180)
    )

    mode_rect = mode_text.get_rect(
        center=(
            panel_x + SIDE_PANEL_WIDTH // 2,
            100
        )
    )

    screen.blit(
        mode_text,
        mode_rect
    )

    # Turn

    if game_over:

        turn_text = "GAME OVER"

    elif bot_thinking:

        turn_text = "COMPUTER THINKING..."

    elif current_turn == "W":

        turn_text = "YOUR TURN"

    else:

        turn_text = "COMPUTER'S TURN"

    turn_image = turn_font.render(
        turn_text,
        True,
        WHITE
    )

    turn_rect = turn_image.get_rect(
        center=(
            panel_x + SIDE_PANEL_WIDTH // 2,
            145
        )
    )

    screen.blit(
        turn_image,
        turn_rect
    )

    # Check

    if (
        not game_over
        and
        is_in_check(current_turn)
    ):

        check_text = small_font.render(
            "CHECK!",
            True,
            (255, 90, 90)
        )

        check_rect = check_text.get_rect(
            center=(
                panel_x + SIDE_PANEL_WIDTH // 2,
                185
            )
        )

        screen.blit(
            check_text,
            check_rect
        )

# ============================================================
# RESTART BUTTON
# ============================================================

def draw_restart_button():

    button_rect = pygame.Rect(
        BOARD_SIZE + 35,
        650,
        SIDE_PANEL_WIDTH - 70,
        55
    )

    mouse_position = pygame.mouse.get_pos()

    if button_rect.collidepoint(
        mouse_position
    ):

        color = PANEL_BUTTON_HOVER

    else:

        color = PANEL_BUTTON

    pygame.draw.rect(
        screen,
        color,
        button_rect,
        border_radius=10
    )

    text = button_font.render(
        "RESTART",
        True,
        WHITE
    )

    text_rect = text.get_rect(
        center=button_rect.center
    )

    screen.blit(
        text,
        text_rect
    )

    return button_rect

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
        (0, 0, 0, 150)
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

        # ----------------------------------------------------
        # MOUSE
        # ----------------------------------------------------

        if event.type == pygame.MOUSEBUTTONDOWN:

            mouse_x, mouse_y = event.pos

            # Restart

            restart_rect = pygame.Rect(
                BOARD_SIZE + 35,
                650,
                SIDE_PANEL_WIDTH - 70,
                55
            )

            if restart_rect.collidepoint(
                mouse_x,
                mouse_y
            ):

                reset_game()

                continue

            # Don't allow input while bot thinks

            if bot_thinking:
                continue

            # Don't allow input after game

            if game_over:
                continue

            # Don't allow input during promotion

            if promotion_pending:
                continue

            # Only board

            if (
                mouse_x >= BOARD_SIZE
                or
                mouse_y >= BOARD_SIZE
            ):

                continue

            # Only player's turn

            if current_turn != "W":

                continue

            # Convert mouse to board

            col = mouse_x // SQUARE_SIZE

            row = mouse_y // SQUARE_SIZE

            clicked_square = (
                row,
                col
            )

            piece = board[row][col]

            # ------------------------------------------------
            # SELECT PIECE
            # ------------------------------------------------

            if selected_square is None:

                if piece is not None:

                    if piece[0] == "W":

                        selected_square = (
                            row,
                            col
                        )

                        legal_moves = get_legal_moves(
                            selected_square
                        )

            # ------------------------------------------------
            # MOVE
            # ------------------------------------------------

            else:

                # Select another piece

                if (
                    piece is not None
                    and
                    piece[0] == "W"
                ):

                    selected_square = (
                        row,
                        col
                    )

                    legal_moves = get_legal_moves(
                        selected_square
                    )

                # Legal move

                elif (
                    clicked_square
                    in
                    legal_moves
                ):

                    move_piece(
                        selected_square,
                        clicked_square
                    )

                    selected_square = None

                    legal_moves = []

                    # Promotion

                    if promotion_pending:

                        # For now player automatically gets queen

                        complete_promotion("Q")

                    # Change turn

                    current_turn = "B"

                    # Check game

                    if is_checkmate("B"):

                        game_over = True

                        game_result = (
                            "YOU WIN - CHECKMATE!"
                        )

                    elif is_stalemate("B"):

                        game_over = True

                        game_result = (
                            "STALEMATE - DRAW!"
                        )

                    else:

                        start_bot_turn()

                # Invalid

                else:

                    selected_square = None

                    legal_moves = []

    # ========================================================
    # BOT
    # ========================================================

    execute_bot_turn()

    # ========================================================
    # DRAW
    # ========================================================

    screen.fill(
        PANEL_COLOR
    )

    draw_board()

    draw_check()

    draw_selected_square()

    draw_legal_moves()

    draw_pieces()

    draw_coordinates()

    draw_side_panel()

    draw_restart_button()

    if game_over:

        draw_game_over()

    pygame.display.flip()

    clock.tick(60)

# ============================================================
# EXIT
# ============================================================

pygame.quit()