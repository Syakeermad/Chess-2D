import random
import time

import constants
import rules
import state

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

            piece = state.board[row][col]

            if piece == prefix + "B":

                count += 1

    return count


def evaluate_board():

    score = 0

    for row in range(8):

        for col in range(8):

            piece = state.board[row][col]

            if piece is None:
                continue

            piece_type = piece[1]

            color = piece[0]

            value = (
                constants.piece_values[piece_type]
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

    if state.castling_rights.get("BK"):

        score += 12

    if (
        state.castling_rights.get("BKR")
        or
        state.castling_rights.get("BQR")
    ):

        score += 8

    if state.castling_rights.get("WK"):

        score -= 12

    if (
        state.castling_rights.get("WKR")
        or
        state.castling_rights.get("WQR")
    ):

        score -= 8

    if rules.is_in_check("W"):

        score += 45

    if rules.is_in_check("B"):

        score -= 45

    return score


def evaluate_for_bot():

    score = evaluate_board()

    if state.bot_color == "B":

        return score

    return -score


def enemy_color():

    if state.bot_color == "B":

        return "W"

    return "B"

# ============================================================
# MOVE ORDER
# ============================================================

def is_capture_move(start, end):

    end_row, end_col = end

    if state.board[end_row][end_col] is not None:

        return True

    start_row, start_col = start

    piece = state.board[start_row][start_col]

    if piece is None:
        return False

    if (
        piece[1] == "P"
        and
        state.en_passant_target == end
        and
        end_col != start_col
    ):

        return True

    return False


def move_order_score(move):

    start, end = move

    start_row, start_col = start

    end_row, end_col = end

    piece = state.board[start_row][start_col]

    captured = state.board[end_row][end_col]

    score = 0

    if captured is not None:

        score += (
            constants.piece_values[captured[1]]
            * 100
        )

        score -= (
            constants.piece_values[piece[1]]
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

    for move in rules.get_all_legal_moves(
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

    stand_pat = evaluate_for_bot()

    if q_depth <= 0:

        return stand_pat

    if maximizing_player:

        if stand_pat >= beta:

            return beta

        if stand_pat > alpha:

            alpha = stand_pat

        moves = get_capture_moves(
            state.bot_color
        )

        moves.sort(
            key=move_order_score,
            reverse=True
        )

        for start, end in moves:

            saved = rules.save_game_state()

            rules.move_piece(
                start,
                end
            )

            if state.promotion_pending:

                rules.complete_promotion("Q")

            score = quiescence(
                alpha,
                beta,
                False,
                q_depth - 1
            )

            rules.restore_game_state(
                saved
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

    moves = get_capture_moves(
        enemy_color()
    )

    moves.sort(
        key=move_order_score,
        reverse=True
    )

    for start, end in moves:

        saved = rules.save_game_state()

        rules.move_piece(
            start,
            end
        )

        if state.promotion_pending:

            rules.complete_promotion("Q")

        score = quiescence(
            alpha,
            beta,
            True,
            q_depth - 1
        )

        rules.restore_game_state(
            saved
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
            if state.difficulty != "EASY"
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

        return evaluate_for_bot()

    if maximizing_player:

        moves = rules.get_all_legal_moves(
            state.bot_color
        )

        if not moves:

            if rules.is_in_check(
                state.bot_color
            ):

                return -100000 + (
                    state.AI_DEPTH - depth
                )

            return 0

        moves.sort(
            key=move_order_score,
            reverse=True
        )

        best_score = -999999

        for start, end in moves:

            saved = rules.save_game_state()

            rules.move_piece(
                start,
                end
            )

            if state.promotion_pending:

                rules.complete_promotion("Q")

            score = minimax(
                depth - 1,
                alpha,
                beta,
                False
            )

            rules.restore_game_state(
                saved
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

    moves = rules.get_all_legal_moves(
        enemy_color()
    )

    if not moves:

        if rules.is_in_check(
            enemy_color()
        ):

            return 100000 - (
                state.AI_DEPTH - depth
            )

        return 0

    moves.sort(
        key=move_order_score,
        reverse=True
    )

    best_score = 999999

    for start, end in moves:

        saved = rules.save_game_state()

        rules.move_piece(
            start,
            end
        )

        if state.promotion_pending:

            rules.complete_promotion("Q")

        score = minimax(
            depth - 1,
            alpha,
            beta,
            True
        )

        rules.restore_game_state(
            saved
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

opening_book_white = {

    (): [
        ((6, 4), (4, 4)),
        ((6, 3), (4, 3)),
        ((7, 6), (5, 5))
    ]
}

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

    if state.difficulty == "EASY":
        return None

    if len(state.move_history) > 6:
        return None

    key = tuple(state.move_history)

    if state.bot_color == "W":

        options = opening_book_white.get(
            key
        )

    else:

        options = opening_book.get(
            key
        )

    if not options:
        return None

    legal = rules.get_all_legal_moves(
        state.bot_color
    )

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

    moves = rules.get_all_legal_moves(
        state.bot_color
    )

    if not moves:
        return None

    book_move = get_opening_book_move()

    if book_move is not None:

        return book_move

    if state.difficulty == "EASY":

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

        saved = rules.save_game_state()

        rules.move_piece(
            start,
            end
        )

        if state.promotion_pending:

            rules.complete_promotion("Q")

        score = minimax(
            state.AI_DEPTH - 1,
            -999999,
            999999,
            False
        )

        rules.restore_game_state(
            saved
        )

        if state.difficulty == "EASY":

            score += random.uniform(
                -30,
                30
            )

        elif state.difficulty == "MEDIUM":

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

