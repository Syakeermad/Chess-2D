import copy

import state

def is_inside_board(row, col):

    return (
        0 <= row < 8
        and
        0 <= col < 8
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

    piece = state.board[start_row][start_col]

    color = piece[0]

    if color == "W":

        if (
            end_col == start_col
            and
            end_row == start_row - 1
            and
            state.board[end_row][end_col] is None
        ):

            return True

        if (
            start_row == 6
            and
            end_col == start_col
            and
            end_row == start_row - 2
            and
            state.board[start_row - 1][start_col] is None
            and
            state.board[end_row][end_col] is None
        ):

            return True

        if (
            abs(end_col - start_col) == 1
            and
            end_row == start_row - 1
            and
            state.board[end_row][end_col] is not None
            and
            state.board[end_row][end_col][0] == "B"
        ):

            return True

    else:

        if (
            end_col == start_col
            and
            end_row == start_row + 1
            and
            state.board[end_row][end_col] is None
        ):

            return True

        if (
            start_row == 1
            and
            end_col == start_col
            and
            end_row == start_row + 2
            and
            state.board[start_row + 1][start_col] is None
            and
            state.board[end_row][end_col] is None
        ):

            return True

        if (
            abs(end_col - start_col) == 1
            and
            end_row == start_row + 1
            and
            state.board[end_row][end_col] is not None
            and
            state.board[end_row][end_col][0] == "W"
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

    if state.en_passant_target is None:
        return False

    if (
        end_row,
        end_col
    ) != state.en_passant_target:

        return False

    piece = state.board[start_row][start_col]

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
            state.board[start_row][end_col] == "BP"
        )

    return (
        end_row == start_row + 1
        and
        abs(end_col - start_col) == 1
        and
        state.board[start_row][end_col] == "WP"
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

            if state.board[start_row][col] is not None:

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

            if state.board[row][start_col] is not None:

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

        if state.board[row][col] is not None:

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

    piece = state.board[start_row][start_col]

    if piece is None:
        return False

    destination = state.board[end_row][end_col]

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

            if state.board[row][col] == king:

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

            piece = state.board[row][col]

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

    moving_piece = state.board[start_row][start_col]

    captured_piece = state.board[end_row][end_col]

    state.board[end_row][end_col] = moving_piece

    state.board[start_row][start_col] = None

    return captured_piece


def undo_simulated_move(
    start,
    end,
    captured_piece
):

    start_row, start_col = start

    end_row, end_col = end

    moving_piece = state.board[end_row][end_col]

    state.board[start_row][start_col] = moving_piece

    state.board[end_row][end_col] = captured_piece

# ============================================================
# LEGAL MOVE
# ============================================================

def is_legal_move(start, end):

    if not is_valid_move(
        start,
        end
    ):

        return False

    piece = state.board[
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

        captured_pawn = state.board[
            start_row
        ][
            end_col
        ]

        state.board[end_row][end_col] = piece

        state.board[start_row][start_col] = None

        state.board[start_row][end_col] = None

        king_in_check = is_in_check(
            color
        )

        state.board[start_row][start_col] = piece

        state.board[end_row][end_col] = None

        state.board[start_row][end_col] = captured_pawn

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
            state.castling_rights["WK"]
            and
            state.castling_rights["WKR"]
            and
            state.board[7][4] == "WK"
            and
            state.board[7][7] == "WR"
            and
            state.board[7][5] is None
            and
            state.board[7][6] is None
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
            state.castling_rights["WK"]
            and
            state.castling_rights["WQR"]
            and
            state.board[7][4] == "WK"
            and
            state.board[7][0] == "WR"
            and
            state.board[7][1] is None
            and
            state.board[7][2] is None
            and
            state.board[7][3] is None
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
            state.castling_rights["BK"]
            and
            state.castling_rights["BKR"]
            and
            state.board[0][4] == "BK"
            and
            state.board[0][7] == "BR"
            and
            state.board[0][5] is None
            and
            state.board[0][6] is None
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
            state.castling_rights["BK"]
            and
            state.castling_rights["BQR"]
            and
            state.board[0][4] == "BK"
            and
            state.board[0][0] == "BR"
            and
            state.board[0][1] is None
            and
            state.board[0][2] is None
            and
            state.board[0][3] is None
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

    piece = state.board[row][col]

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

            piece = state.board[row][col]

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

        "board": copy.deepcopy(state.board),

        "castling_rights":
            state.castling_rights.copy(),

        "en_passant_target":
            state.en_passant_target
    }

# ============================================================
# RESTORE STATE
# ============================================================

def restore_game_state(saved):


    state.board = copy.deepcopy(
        saved["board"]
    )

    state.castling_rights.clear()

    state.castling_rights.update(
        saved["castling_rights"]
    )

    state.en_passant_target = (
        saved["en_passant_target"]
    )

# ============================================================
# PROMOTION STATE
# ============================================================

def start_promotion(row, col):

    state.promotion_pending = True

    state.promotion_square = (
        row,
        col
    )

    state.promotion_color = state.board[row][col][0]


def complete_promotion(piece_type):

    if state.promotion_square is None:
        return

    row, col = state.promotion_square

    state.board[row][col] = (
        state.promotion_color
        +
        piece_type
    )

    state.promotion_pending = False

    state.promotion_square = None

    state.promotion_color = None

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


def move_piece(start, end):


    start_row, start_col = start

    end_row, end_col = end

    piece = state.board[start_row][start_col]

    captured_piece = state.board[end_row][end_col]

    old_en_passant = state.en_passant_target

    state.en_passant_target = None

    # En passant

    if (
        piece[1] == "P"
        and
        old_en_passant == end
        and
        captured_piece is None
    ):

        captured_piece = state.board[
            start_row
        ][
            end_col
        ]

        state.board[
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

        state.board[7][6] = "WK"
        state.board[7][4] = None

        state.board[7][5] = "WR"
        state.board[7][7] = None

    elif (
        piece == "WK"
        and
        start == (7, 4)
        and
        end == (7, 2)
    ):

        state.board[7][2] = "WK"
        state.board[7][4] = None

        state.board[7][3] = "WR"
        state.board[7][0] = None

    elif (
        piece == "BK"
        and
        start == (0, 4)
        and
        end == (0, 6)
    ):

        state.board[0][6] = "BK"
        state.board[0][4] = None

        state.board[0][5] = "BR"
        state.board[0][7] = None

    elif (
        piece == "BK"
        and
        start == (0, 4)
        and
        end == (0, 2)
    ):

        state.board[0][2] = "BK"
        state.board[0][4] = None

        state.board[0][3] = "BR"
        state.board[0][0] = None

    else:

        state.board[end_row][end_col] = piece

        state.board[start_row][start_col] = None

    # En passant target

    if piece == "WP":

        if (
            start_row == 6
            and
            end_row == 4
        ):

            state.en_passant_target = (
                5,
                start_col
            )

    elif piece == "BP":

        if (
            start_row == 1
            and
            end_row == 3
        ):

            state.en_passant_target = (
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

        state.castling_rights["WK"] = False

    elif piece == "BK":

        state.castling_rights["BK"] = False

    # Rook rights

    elif piece == "WR":

        if start == (7, 7):

            state.castling_rights["WKR"] = False

        elif start == (7, 0):

            state.castling_rights["WQR"] = False

    elif piece == "BR":

        if start == (0, 7):

            state.castling_rights["BKR"] = False

        elif start == (0, 0):

            state.castling_rights["BQR"] = False

    # Captured rook

    if captured_piece == "WR":

        if end == (7, 7):

            state.castling_rights["WKR"] = False

        elif end == (7, 0):

            state.castling_rights["WQR"] = False

    elif captured_piece == "BR":

        if end == (0, 7):

            state.castling_rights["BKR"] = False

        elif end == (0, 0):

            state.castling_rights["BQR"] = False

# ============================================================
