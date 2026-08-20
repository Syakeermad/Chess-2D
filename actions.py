import copy
import json
import os
import time

import pygame

import ai
import audio
import constants
import rules
import state

def board_to_screen(row, col):

    if state.board_flipped:

        return (
            7 - row,
            7 - col
        )

    return (
        row,
        col
    )


def screen_to_board(row, col):

    if state.board_flipped:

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
        screen_col * constants.SQUARE_SIZE + offset_x,
        screen_row * constants.SQUARE_SIZE + offset_y
    )


def snapshot_for_undo():

    return {

        "board": copy.deepcopy(state.board),

        "castling_rights":
            state.castling_rights.copy(),

        "en_passant_target":
            state.en_passant_target,

        "current_turn": state.current_turn,

        "game_over": state.game_over,

        "game_result": state.game_result,

        "last_move": state.last_move,

        "move_history":
            state.move_history.copy(),

        "promotion_pending":
            state.promotion_pending,

        "promotion_square":
            state.promotion_square,

        "promotion_color":
            state.promotion_color,

        "bot_thinking": state.bot_thinking
    }


def push_undo_snapshot():

    state.undo_stack.append(
        snapshot_for_undo()
    )


def restore_undo_snapshot(saved):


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

    state.current_turn = saved["current_turn"]

    state.game_over = saved["game_over"]

    state.game_result = saved["game_result"]

    state.game_over_started_at = None

    state.last_move = saved["last_move"]

    state.move_history = (
        saved["move_history"].copy()
    )

    state.promotion_pending = (
        saved["promotion_pending"]
    )

    state.promotion_square = (
        saved["promotion_square"]
    )

    state.promotion_color = (
        saved["promotion_color"]
    )

    state.bot_thinking = False

    state.selected_square = None

    state.legal_moves = []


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

        rook = state.board[start_row][7]

        if rook is None:
            return None

        return (
            rook,
            (start_row, 7),
            (start_row, 5)
        )

    if end_col == 2:

        rook = state.board[start_row][0]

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


    piece = state.board[start[0]][start[1]]

    if piece is None:
        return

    state.selected_square = None

    state.legal_moves = []

    state.move_animation = {

        "piece": piece,

        "start": start,

        "end": end,

        "start_time": time.time(),

        "duration": constants.MOVE_ANIM_DURATION,

        "auto_promote": auto_promote,

        "source": source,

        "rook": get_castling_rook_path(
            piece,
            start,
            end
        )
    }


def get_animation_progress():

    if state.move_animation is None:
        return 1.0

    elapsed = (
        time.time()
        -
        state.move_animation["start_time"]
    )

    progress = (
        elapsed
        /
        state.move_animation["duration"]
    )

    if progress < 0:
        return 0.0

    if progress > 1:
        return 1.0

    return progress


def finish_bot_after_move():

    state.current_turn = state.player_color

    state.selected_square = None

    state.legal_moves = []

    if rules.is_checkmate(
        state.player_color
    ):

        state.game_over = True

        state.game_result = (
            "COMPUTER WINS - CHECKMATE!"
        )

        audio.play_game_sound(
            "check"
        )

    elif rules.is_stalemate(
        state.player_color
    ):

        state.game_over = True

        state.game_result = (
            "STALEMATE - DRAW!"
        )

    elif rules.is_in_check(
        state.player_color
    ):

        audio.play_game_sound(
            "check"
        )


def complete_move_animation():


    if state.move_animation is None:
        return

    anim = state.move_animation

    state.move_animation = None

    play_move(
        anim["start"],
        anim["end"],
        auto_promote=anim["auto_promote"]
    )

    if anim["source"] == "human":

        if not state.promotion_pending:

            finish_turn_after_move()

    elif anim["source"] == "bot":

        finish_bot_after_move()


def update_move_animation():

    if state.move_animation is None:
        return

    if get_animation_progress() >= 1.0:

        complete_move_animation()


def play_move(
    start,
    end,
    auto_promote=False
):


    start_row, start_col = start

    end_row, end_col = end

    piece = state.board[start_row][start_col]

    captured_piece = state.board[end_row][end_col]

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

    rules.move_piece(
        start,
        end
    )

    promoted_to = None

    if state.promotion_pending:

        if auto_promote:

            rules.complete_promotion("Q")

            promoted_to = "Q"

    state.last_move = (
        start,
        end
    )

    state.move_history.append(
        rules.build_move_notation(
            start,
            end,
            piece,
            promoted_to
        )
    )

    if is_capture:

        audio.play_game_sound(
            "capture"
        )

    else:

        audio.play_game_sound(
            "move"
        )

    if promoted_to is not None:

        audio.play_game_sound(
            "promote"
        )


def finish_turn_after_move():


    state.selected_square = None

    state.legal_moves = []

    if state.current_turn == "W":

        state.current_turn = "B"

    else:

        state.current_turn = "W"

    if rules.is_checkmate(
        state.current_turn
    ):

        state.game_over = True

        audio.play_game_sound(
            "check"
        )

        mated = state.current_turn

        if state.game_mode == "computer":

            if mated == state.player_color:

                state.game_result = (
                    "COMPUTER WINS - "
                    "CHECKMATE!"
                )

            else:

                state.game_result = (
                    f"{state.player1_name} WINS - "
                    "CHECKMATE!"
                )

        elif mated == "W":

            state.game_result = (
                f"{state.player2_name} WINS - "
                "CHECKMATE!"
            )

        else:

            state.game_result = (
                f"{state.player1_name} WINS - "
                "CHECKMATE!"
            )

    elif rules.is_stalemate(
        state.current_turn
    ):

        state.game_over = True

        state.game_result = (
            "STALEMATE - DRAW!"
        )

    else:

        if rules.is_in_check(
            state.current_turn
        ):

            audio.play_game_sound(
                "check"
            )

        if (
            state.game_mode == "computer"
            and
            state.current_turn == state.bot_color
        ):

            start_bot_turn()


def undo_move():


    if not state.undo_stack:
        return

    undos = 1

    if state.game_mode == "computer":

        if state.bot_thinking:

            state.bot_thinking = False

            undos = 1

        elif (
            state.current_turn == state.player_color
            and
            not state.promotion_pending
            and
            len(state.undo_stack) >= 2
        ):

            undos = 2

    for _ in range(undos):

        if not state.undo_stack:
            break

        saved = state.undo_stack.pop()

        restore_undo_snapshot(
            saved
        )

# ============================================================
# PROMOTION
# ============================================================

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
            constants.BOARD_SIZE
            -
            total_width
        )
        //
        2
    )

    y = (
        constants.BOARD_SIZE // 2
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

    if not state.promotion_pending:
        return

    rules.complete_promotion(
        piece_type
    )

    if state.move_history:

        last_notation = state.move_history[-1]

        if "=" not in last_notation:

            state.move_history[-1] = (
                last_notation
                +
                "="
                +
                piece_type
            )

    audio.play_game_sound(
        "promote"
    )

    finish_turn_after_move()


def start_bot_turn():


    if state.game_over:
        return

    if state.promotion_pending:
        return

    if state.current_turn != state.bot_color:
        return

    state.bot_thinking = True

    state.bot_move_time = time.time()


def execute_bot_turn():


    if not state.bot_thinking:
        return

    if state.move_animation is not None:
        return

    if (
        time.time()
        -
        state.bot_move_time
        <
        0.4
    ):

        return

    move = ai.choose_bot_move()

    state.bot_thinking = False

    if move is None:

        if rules.is_checkmate(
            state.bot_color
        ):

            state.game_over = True

            state.game_result = (
                f"{state.player1_name} WINS!"
            )

        else:

            state.game_over = True

            state.game_result = (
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






    state.board = state.create_initial_board()

    state.selected_square = None

    state.legal_moves = []

    state.current_turn = "W"

    state.game_over = False

    state.game_result = ""

    state.game_over_started_at = None

    state.promotion_pending = False

    state.promotion_square = None

    state.promotion_color = None

    state.en_passant_target = None

    state.bot_thinking = False

    state.bot_move_time = 0

    state.last_move = None

    state.move_history = []

    state.undo_stack = []

    state.move_animation = None

    state.castling_rights.clear()

    state.castling_rights.update({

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


    state.save_status_message = message

    state.save_status_time = time.time()


def save_file_exists():

    return os.path.exists(
        constants.SAVE_FILE
    )


def build_save_data():

    return {

        "board": state.board,

        "castling_rights":
            state.castling_rights.copy(),

        "en_passant_target": (
            list(state.en_passant_target)
            if state.en_passant_target is not None
            else None
        ),

        "current_turn": state.current_turn,

        "game_over": state.game_over,

        "game_result": state.game_result,

        "last_move": (
            [
                list(state.last_move[0]),
                list(state.last_move[1])
            ]
            if state.last_move is not None
            else None
        ),

        "move_history":
            state.move_history.copy(),

        "promotion_pending":
            state.promotion_pending,

        "promotion_square": (
            list(state.promotion_square)
            if state.promotion_square is not None
            else None
        ),

        "promotion_color":
            state.promotion_color,

        "game_mode": state.game_mode,

        "player_color": state.player_color,

        "bot_color": state.bot_color,

        "player1_name": state.player1_name,

        "player2_name": state.player2_name,

        "difficulty": state.difficulty,

        "time_control": state.time_control,

        "white_time": state.white_time,

        "black_time": state.black_time,

        "board_flipped": state.board_flipped,

        "board_theme": state.board_theme,

        "sound_enabled": state.sound_enabled
    }


def save_game_to_file():

    if state.move_animation is not None:

        set_save_status(
            "Wait for move..."
        )

        return False

    try:

        with open(
            constants.SAVE_FILE,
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


def move_to_pgn_token(move):

    if move.startswith("O"):

        return move

    return move.replace(
        "-",
        ""
    )


def get_pgn_result():

    if not state.game_over:

        return "*"

    result_text = state.game_result.upper()

    if (
        "STALEMATE" in result_text
        or
        "DRAW" in result_text
    ):

        return "1/2-1/2"

    if "COMPUTER WINS" in result_text:

        if state.bot_color == "W":

            return "1-0"

        return "0-1"

    if (
        state.player1_name.upper()
        +
        " WINS"
    ) in result_text:

        if (
            state.game_mode == "computer"
            and
            state.player_color == "B"
        ):

            return "0-1"

        return "1-0"

    if (
        state.player2_name.upper()
        +
        " WINS"
    ) in result_text:

        return "0-1"

    if "WINS" in result_text:

        return "1-0"

    return "*"


def build_pgn_text():

    result = get_pgn_result()

    if state.game_mode == "computer":

        if state.player_color == "W":

            white_name = state.player1_name

            black_name = "Computer"

        else:

            white_name = "Computer"

            black_name = state.player1_name

    else:

        white_name = state.player1_name

        black_name = state.player2_name

    date_text = time.strftime(
        "%Y.%m.%d"
    )

    headers = [

        '[Event "Python Chess"]',

        '[Site "Local"]',

        f'[Date "{date_text}"]',

        '[Round "1"]',

        f'[White "{white_name}"]',

        f'[Black "{black_name}"]',

        f'[Result "{result}"]',

        f'[GameMode "{state.game_mode}"]',

        f'[Difficulty "{state.difficulty}"]',

        f'[TimeControl "{state.time_control}"]'
    ]

    move_parts = []

    for index, move in enumerate(
        state.move_history
    ):

        if index % 2 == 0:

            move_parts.append(
                f"{(index // 2) + 1}."
            )

        move_parts.append(
            move_to_pgn_token(
                move
            )
        )

    if not move_parts:

        body = result

    else:

        body = (
            " ".join(
                move_parts
            )
            +
            " "
            +
            result
        )

    return (
        "\n".join(
            headers
        )
        +
        "\n\n"
        +
        body
        +
        "\n"
    )


def export_pgn_to_file():

    try:

        with open(
            constants.PGN_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(
                build_pgn_text()
            )

        set_save_status(
            "PGN exported!"
        )

        return True

    except Exception:

        set_save_status(
            "PGN export failed"
        )

        return False


def load_game_from_file():


    if not save_file_exists():

        set_save_status(
            "No save found"
        )

        return False

    try:

        with open(
            constants.SAVE_FILE,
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

    state.board = data["board"]

    state.castling_rights.clear()

    state.castling_rights.update(
        data["castling_rights"]
    )

    en_passant = data.get(
        "en_passant_target"
    )

    state.en_passant_target = (
        tuple(en_passant)
        if en_passant is not None
        else None
    )

    state.current_turn = data[
        "current_turn"
    ]

    state.game_over = data[
        "game_over"
    ]

    state.game_result = data.get(
        "game_result",
        ""
    )

    state.game_over_started_at = None

    saved_last_move = data.get(
        "last_move"
    )

    state.last_move = (
        (
            tuple(saved_last_move[0]),
            tuple(saved_last_move[1])
        )
        if saved_last_move is not None
        else None
    )

    state.move_history = data.get(
        "move_history",
        []
    ).copy()

    state.promotion_pending = data.get(
        "promotion_pending",
        False
    )

    saved_promo_square = data.get(
        "promotion_square"
    )

    state.promotion_square = (
        tuple(saved_promo_square)
        if saved_promo_square is not None
        else None
    )

    state.promotion_color = data.get(
        "promotion_color"
    )

    state.game_mode = data.get(
        "game_mode",
        "computer"
    )

    state.player_color = data.get(
        "player_color",
        "W"
    )

    state.bot_color = data.get(
        "bot_color",
        "B"
    )

    state.player1_name = data.get(
        "player1_name",
        "Player 1"
    )

    state.player2_name = data.get(
        "player2_name",
        "Player 2"
    )

    state.difficulty = data.get(
        "difficulty",
        "MEDIUM"
    )

    if state.difficulty in constants.difficulty_levels:

        state.AI_DEPTH = constants.difficulty_levels[
            state.difficulty
        ]

    state.time_control = data.get(
        "time_control",
        "OFF"
    )

    if state.time_control not in constants.time_controls:

        state.time_control = "OFF"

    state.white_time = float(
        data.get(
            "white_time",
            constants.time_controls[state.time_control]
        )
    )

    state.black_time = float(
        data.get(
            "black_time",
            constants.time_controls[state.time_control]
        )
    )

    state.clock_last_tick = time.time()

    state.board_flipped = data.get(
        "board_flipped",
        False
    )

    saved_theme = data.get(
        "board_theme",
        "WOOD"
    )

    if saved_theme in constants.board_themes:

        state.board_theme = saved_theme

    state.sound_enabled = data.get(
        "sound_enabled",
        True
    )

    state.selected_square = None

    state.legal_moves = []

    state.undo_stack = []

    state.move_animation = None

    state.bot_thinking = False

    state.bot_move_time = 0

    state.game_screen = constants.CHESS

    set_save_status(
        "Game loaded!"
    )

    if (
        not state.game_over
        and
        not state.promotion_pending
        and
        state.game_mode == "computer"
        and
        state.current_turn == state.bot_color
    ):

        start_bot_turn()

    return True

# ============================================================
# DIFFICULTY
# ============================================================

def set_difficulty(level):


    state.difficulty = level

    state.AI_DEPTH = constants.difficulty_levels[level]


def start_computer_game(player_color):

    state.game_mode = "computer"

    state.player_color = player_color

    if player_color == "W":

        state.bot_color = "B"

        state.board_flipped = False

    else:

        state.bot_color = "W"

        state.board_flipped = True

    reset_game()

    state.game_screen = constants.CHESS

    if state.bot_color == "W":

        start_bot_turn()


def cycle_board_theme():


    index = constants.theme_order.index(
        state.board_theme
    )

    state.board_theme = constants.theme_order[
        (index + 1)
        %
        len(constants.theme_order)
    ]


def toggle_board_flip():


    state.board_flipped = not state.board_flipped


def get_board_colors():

    return constants.board_themes[state.board_theme]


def cycle_time_control():


    index = constants.time_control_order.index(
        state.time_control
    )

    state.time_control = constants.time_control_order[
        (index + 1)
        %
        len(constants.time_control_order)
    ]

    reset_clocks()


def reset_clocks():


    seconds = constants.time_controls[
        state.time_control
    ]

    state.white_time = float(seconds)

    state.black_time = float(seconds)

    state.clock_last_tick = time.time()


def format_clock(seconds):

    if seconds < 0:

        seconds = 0

    total = int(seconds)

    minutes = total // 60

    secs = total % 60

    return f"{minutes:02d}:{secs:02d}"


def handle_timeout(color):


    if state.game_over:
        return

    state.game_over = True

    state.bot_thinking = False

    state.selected_square = None

    state.legal_moves = []

    audio.play_game_sound(
        "check"
    )

    if state.game_mode == "computer":

        if color == state.player_color:

            state.game_result = (
                "COMPUTER WINS - TIME!"
            )

        else:

            state.game_result = (
                f"{state.player1_name} WINS - "
                "TIME!"
            )

    elif color == "W":

        state.game_result = (
            f"{state.player2_name} WINS - "
            "TIME!"
        )

    else:

        state.game_result = (
            f"{state.player1_name} WINS - "
            "TIME!"
        )


def update_clocks():


    if state.time_control == "OFF":
        return

    if state.game_screen != constants.CHESS:
        return

    if state.game_over:
        return

    now = time.time()

    if state.clock_last_tick is None:

        state.clock_last_tick = now

        return

    delta = now - state.clock_last_tick

    state.clock_last_tick = now

    if delta > 1.0:

        delta = 1.0

    if state.current_turn == "W":

        state.white_time -= delta

        if state.white_time <= 0:

            state.white_time = 0

            handle_timeout("W")

    else:

        state.black_time -= delta

        if state.black_time <= 0:

            state.black_time = 0

            handle_timeout("B")


def resign_game():


    if state.game_over:
        return

    if state.promotion_pending:
        return

    state.bot_thinking = False

    state.selected_square = None

    state.legal_moves = []

    state.game_over = True

    if state.game_mode == "computer":

        state.game_result = (
            "COMPUTER WINS - RESIGNATION!"
        )

    elif state.current_turn == "W":

        state.game_result = (
            f"{state.player2_name} WINS - "
            "RESIGNATION!"
        )

    else:

        state.game_result = (
            f"{state.player1_name} WINS - "
            "RESIGNATION!"
        )


def rematch_game():

    reset_game()

    if (
        state.game_mode == "computer"
        and
        state.bot_color == "W"
    ):

        start_bot_turn()

# ============================================================
# START PLAYER GAME
# ============================================================

def start_player_game():


    state.player1_name = (
        state.name_input_1.strip()
        if state.name_input_1.strip()
        else
        "Player 1"
    )

    state.player2_name = (
        state.name_input_2.strip()
        if state.name_input_2.strip()
        else
        "Player 2"
    )

    reset_game()

# ============================================================
