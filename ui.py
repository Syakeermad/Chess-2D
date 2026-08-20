import math
import time

import pygame

import actions
import constants
import rules
import state

def draw_promotion_menu():

    if not state.promotion_pending:
        return

    overlay = pygame.Surface(
        (
            constants.BOARD_SIZE,
            constants.BOARD_SIZE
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

    state.screen.blit(
        overlay,
        (0, 0)
    )

    title = state.subtitle_font.render(
        "CHOOSE PROMOTION",
        True,
        constants.WHITE
    )

    title_rect = title.get_rect(
        center=(
            constants.BOARD_SIZE // 2,
            constants.BOARD_SIZE // 2 - 90
        )
    )

    state.screen.blit(
        title,
        title_rect
    )

    color_prefix = (
        state.promotion_color
        if state.promotion_color is not None
        else
        "W"
    )

    for option, rect in actions.get_promotion_option_rects():

        mouse = pygame.mouse.get_pos()

        color = (
            constants.BUTTON_HOVER
            if rect.collidepoint(mouse)
            else
            constants.BUTTON_COLOR
        )

        pygame.draw.rect(
            state.screen,
            color,
            rect,
            border_radius=12
        )

        piece_key = color_prefix + option

        piece_image = state.piece_images.get(
            piece_key
        )

        if piece_image is not None:

            scaled = pygame.transform.smoothscale(
                piece_image,
                (
                    70,
                    70
                )
            )

            piece_rect = scaled.get_rect(
                center=rect.center
            )

            state.screen.blit(
                scaled,
                piece_rect
            )

        else:

            symbol = constants.piece_symbols[
                piece_key
            ]

            font_image = state.piece_font.render(
                symbol,
                True,
                constants.WHITE
                if color_prefix == "W"
                else constants.BLACK
            )

            piece_rect = font_image.get_rect(
                center=rect.center
            )

            state.screen.blit(
                font_image,
                piece_rect
            )

# ============================================================
# MOVE PIECE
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

        text_color = constants.GRAY

    elif active:

        color = constants.BUTTON_ACTIVE

        text_color = constants.WHITE

    elif rect.collidepoint(mouse):

        color = constants.BUTTON_HOVER

        text_color = constants.WHITE

    else:

        color = constants.BUTTON_COLOR

        text_color = constants.WHITE

    pygame.draw.rect(
        state.screen,
        color,
        rect,
        border_radius=10
    )

    text_image = state.menu_font.render(
        text,
        True,
        text_color
    )

    text_rect = text_image.get_rect(
        center=rect.center
    )

    state.screen.blit(
        text_image,
        text_rect
    )

# ============================================================
# MENU TITLE
# ============================================================

def draw_menu_title():

    title = state.title_font.render(
        "♟ CHESS ♟",
        True,
        constants.WHITE
    )

    title_rect = title.get_rect(
        center=(
            constants.WIDTH // 2,
            150
        )
    )

    state.screen.blit(
        title,
        title_rect
    )

    subtitle = state.subtitle_font.render(
        "PYTHON EDITION",
        True,
        constants.GRAY
    )

    subtitle_rect = subtitle.get_rect(
        center=(
            constants.WIDTH // 2,
            215
        )
    )

    state.screen.blit(
        subtitle,
        subtitle_rect
    )

# ============================================================
# MAIN MENU
# ============================================================

def draw_main_menu():

    state.screen.fill(
        constants.MENU_COLOR
    )

    draw_menu_title()

    center_x = constants.WIDTH // 2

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
        disabled=not actions.save_file_exists()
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

    state.screen.fill(
        constants.MENU_COLOR
    )

    title = state.title_font.render(
        "GAME MODE",
        True,
        constants.WHITE
    )

    title_rect = title.get_rect(
        center=(
            constants.WIDTH // 2,
            150
        )
    )

    state.screen.blit(
        title,
        title_rect
    )

    subtitle = state.subtitle_font.render(
        "Choose how you want to play",
        True,
        constants.GRAY
    )

    subtitle_rect = subtitle.get_rect(
        center=(
            constants.WIDTH // 2,
            215
        )
    )

    state.screen.blit(
        subtitle,
        subtitle_rect
    )

    button_width = 320

    button_height = 60

    x = constants.WIDTH // 2 - button_width // 2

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

    state.screen.fill(
        constants.MENU_COLOR
    )

    title = state.title_font.render(
        "PLAYER NAMES",
        True,
        constants.WHITE
    )

    title_rect = title.get_rect(
        center=(
            constants.WIDTH // 2,
            120
        )
    )

    state.screen.blit(
        title,
        title_rect
    )

    # Player 1

    label_1 = state.subtitle_font.render(
        "PLAYER 1 - WHITE",
        True,
        constants.WHITE
    )

    label_1_rect = label_1.get_rect(
        center=(
            constants.WIDTH // 2,
            270
        )
    )

    state.screen.blit(
        label_1,
        label_1_rect
    )

    pygame.draw.rect(
        state.screen,
        constants.INPUT_ACTIVE
        if state.active_name_input == 1
        else constants.INPUT_COLOR,
        state.name_box_1,
        border_radius=8
    )

    text_1 = (
        state.name_input_1
        if state.name_input_1
        else "Enter player 1 name"
    )

    color_1 = (
        constants.WHITE
        if state.name_input_1
        else constants.GRAY
    )

    image_1 = state.input_font.render(
        text_1,
        True,
        color_1
    )

    state.screen.blit(
        image_1,
        (
            state.name_box_1.x + 15,
            state.name_box_1.y + 13
        )
    )

    # Player 2

    label_2 = state.subtitle_font.render(
        "PLAYER 2 - BLACK",
        True,
        constants.WHITE
    )

    label_2_rect = label_2.get_rect(
        center=(
            constants.WIDTH // 2,
            380
        )
    )

    state.screen.blit(
        label_2,
        label_2_rect
    )

    pygame.draw.rect(
        state.screen,
        constants.INPUT_ACTIVE
        if state.active_name_input == 2
        else constants.INPUT_COLOR,
        state.name_box_2,
        border_radius=8
    )

    text_2 = (
        state.name_input_2
        if state.name_input_2
        else "Enter player 2 name"
    )

    color_2 = (
        constants.WHITE
        if state.name_input_2
        else constants.GRAY
    )

    image_2 = state.input_font.render(
        text_2,
        True,
        color_2
    )

    state.screen.blit(
        image_2,
        (
            state.name_box_2.x + 15,
            state.name_box_2.y + 13
        )
    )

    draw_button(
        state.start_game_rect,
        "START GAME"
    )

    draw_button(
        state.back_name_rect,
        "BACK"
    )

# ============================================================
# DIFFICULTY MENU
# ============================================================

def draw_difficulty_menu():

    state.screen.fill(
        constants.MENU_COLOR
    )

    title = state.title_font.render(
        "SELECT DIFFICULTY",
        True,
        constants.WHITE
    )

    title_rect = title.get_rect(
        center=(
            constants.WIDTH // 2,
            150
        )
    )

    state.screen.blit(
        title,
        title_rect
    )

    subtitle = state.subtitle_font.render(
        "Choose your opponent",
        True,
        constants.GRAY
    )

    subtitle_rect = subtitle.get_rect(
        center=(
            constants.WIDTH // 2,
            215
        )
    )

    state.screen.blit(
        subtitle,
        subtitle_rect
    )

    button_width = 280

    button_height = 60

    x = constants.WIDTH // 2 - button_width // 2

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
        state.difficulty == "EASY"
    )

    draw_button(
        medium_rect,
        "MEDIUM",
        state.difficulty == "MEDIUM"
    )

    draw_button(
        hard_rect,
        "HARD",
        state.difficulty == "HARD"
    )

    draw_button(
        back_rect,
        "BACK"
    )

# ============================================================
# COLOR MENU
# ============================================================

def draw_color_menu():

    state.screen.fill(
        constants.MENU_COLOR
    )

    title = state.title_font.render(
        "PLAY AS",
        True,
        constants.WHITE
    )

    title_rect = title.get_rect(
        center=(
            constants.WIDTH // 2,
            150
        )
    )

    state.screen.blit(
        title,
        title_rect
    )

    subtitle = state.subtitle_font.render(
        "Choose your color vs the computer",
        True,
        constants.GRAY
    )

    subtitle_rect = subtitle.get_rect(
        center=(
            constants.WIDTH // 2,
            215
        )
    )

    state.screen.blit(
        subtitle,
        subtitle_rect
    )

    button_width = 280

    button_height = 60

    x = constants.WIDTH // 2 - button_width // 2

    white_rect = pygame.Rect(
        x,
        320,
        button_width,
        button_height
    )

    black_rect = pygame.Rect(
        x,
        400,
        button_width,
        button_height
    )

    back_rect = pygame.Rect(
        x,
        520,
        button_width,
        button_height
    )

    draw_button(
        white_rect,
        "WHITE"
    )

    draw_button(
        black_rect,
        "BLACK"
    )

    draw_button(
        back_rect,
        "BACK"
    )

# ============================================================
# SETTINGS
# ============================================================

def draw_settings():

    state.screen.fill(
        constants.MENU_COLOR
    )

    title = state.title_font.render(
        "SETTINGS",
        True,
        constants.WHITE
    )

    title_rect = title.get_rect(
        center=(
            constants.WIDTH // 2,
            70
        )
    )

    state.screen.blit(
        title,
        title_rect
    )

    info_lines = [

        f"Difficulty: {state.difficulty}",

        "Sound: "
        +
        (
            "ON"
            if state.sound_enabled
            else
            "OFF"
        ),

        f"Board: {state.board_theme}",

        f"Clock: {state.time_control}"
    ]

    info_y = 140

    for line in info_lines:

        text = state.small_font.render(
            line,
            True,
            constants.WHITE
        )

        text_rect = text.get_rect(
            center=(
                constants.WIDTH // 2,
                info_y
            )
        )

        state.screen.blit(
            text,
            text_rect
        )

        info_y += 28

    preview_size = 24

    preview_x = constants.WIDTH // 2 - preview_size * 2

    preview_y = 260

    light_square, dark_square = actions.get_board_colors()

    for row in range(2):

        for col in range(4):

            color = (
                light_square
                if (row + col) % 2 == 0
                else
                dark_square
            )

            pygame.draw.rect(
                state.screen,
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

    x = constants.WIDTH // 2 - button_width // 2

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

    state.screen.fill(
        constants.MENU_COLOR
    )

    title = state.title_font.render(
        "HOW TO PLAY",
        True,
        constants.WHITE
    )

    title_rect = title.get_rect(
        center=(
            constants.WIDTH // 2,
            100
        )
    )

    state.screen.blit(
        title,
        title_rect
    )

    instructions = [

        "VS COMPUTER: Play against the AI as White or Black.",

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

        text = state.menu_font.render(
            "• " + instruction,
            True,
            constants.WHITE
        )

        text_rect = text.get_rect(
            center=(
                constants.WIDTH // 2,
                y
            )
        )

        state.screen.blit(
            text,
            text_rect
        )

        y += 42

    back_rect = pygame.Rect(
        constants.WIDTH // 2 - 140,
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

    light_square, dark_square = actions.get_board_colors()

    for row in range(8):

        for col in range(8):

            screen_row, screen_col = actions.board_to_screen(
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
                state.screen,
                color,
                (
                    screen_col * constants.SQUARE_SIZE,
                    screen_row * constants.SQUARE_SIZE,
                    constants.SQUARE_SIZE,
                    constants.SQUARE_SIZE
                )
            )

# ============================================================
# LAST MOVE
# ============================================================

def draw_last_move():

    if state.last_move is None:
        return

    start, end = state.last_move

    for row, col in (
        start,
        end
    ):

        surface = pygame.Surface(
            (
                constants.SQUARE_SIZE,
                constants.SQUARE_SIZE
            ),
            pygame.SRCALPHA
        )

        surface.fill(
            (
                constants.LAST_MOVE_COLOR[0],
                constants.LAST_MOVE_COLOR[1],
                constants.LAST_MOVE_COLOR[2],
                110
            )
        )

        pixel_x, pixel_y = actions.square_top_left(
            row,
            col
        )

        state.screen.blit(
            surface,
            (
                pixel_x,
                pixel_y
            )
        )

# ============================================================
# CHECK
# ============================================================

def get_checked_king_square():

    if state.game_over:

        if "CHECKMATE" in state.game_result.upper():

            return rules.find_king(
                state.current_turn
            )

        return None

    if rules.is_in_check(
        state.current_turn
    ):

        return rules.find_king(
            state.current_turn
        )

    return None


def draw_check():

    king_position = get_checked_king_square()

    if king_position is None:
        return

    row, col = king_position

    pulse = 0.5 + 0.5 * math.sin(
        time.time() * 7
    )

    alpha = int(
        90 + 110 * pulse
    )

    surface = pygame.Surface(
        (
            constants.SQUARE_SIZE,
            constants.SQUARE_SIZE
        ),
        pygame.SRCALPHA
    )

    surface.fill(
        (
            220,
            40,
            40,
            alpha
        )
    )

    pixel_x, pixel_y = actions.square_top_left(
        row,
        col
    )

    state.screen.blit(
        surface,
        (
            pixel_x,
            pixel_y
        )
    )

    # Inner glow ring

    inset = int(
        4 + 4 * pulse
    )

    pygame.draw.rect(
        state.screen,
        (
            255,
            int(80 + 100 * pulse),
            int(80 + 40 * pulse)
        ),
        (
            pixel_x + inset,
            pixel_y + inset,
            constants.SQUARE_SIZE - inset * 2,
            constants.SQUARE_SIZE - inset * 2
        ),
        max(
            3,
            int(3 + 3 * pulse)
        )
    )


def draw_check_overlay():

    king_position = get_checked_king_square()

    if king_position is None:
        return

    row, col = king_position

    pulse = 0.5 + 0.5 * math.sin(
        time.time() * 7
    )

    pixel_x, pixel_y = actions.square_top_left(
        row,
        col
    )

    border = max(
        4,
        int(4 + 4 * pulse)
    )

    pygame.draw.rect(
        state.screen,
        (
            255,
            60,
            60
        ),
        (
            pixel_x,
            pixel_y,
            constants.SQUARE_SIZE,
            constants.SQUARE_SIZE
        ),
        border
    )

# ============================================================
# SELECTED
# ============================================================

def draw_selected_square():

    if state.selected_square is None:
        return

    row, col = state.selected_square

    pixel_x, pixel_y = actions.square_top_left(
        row,
        col
    )

    pygame.draw.rect(
        state.screen,
        constants.SELECTED_COLOR,
        (
            pixel_x,
            pixel_y,
            constants.SQUARE_SIZE,
            constants.SQUARE_SIZE
        ),
        6
    )

# ============================================================
# LEGAL MOVES
# ============================================================

def draw_legal_moves():

    for row, col in state.legal_moves:

        pixel_x, pixel_y = actions.square_top_left(
            row,
            col
        )

        center = (

            pixel_x
            +
            constants.SQUARE_SIZE // 2,

            pixel_y
            +
            constants.SQUARE_SIZE // 2
        )

        if state.board[row][col] is not None:

            pygame.draw.rect(
                state.screen,
                constants.CAPTURE_COLOR,
                (
                    pixel_x + 7,
                    pixel_y + 7,
                    constants.SQUARE_SIZE - 14,
                    constants.SQUARE_SIZE - 14
                ),
                7
            )

        else:

            pygame.draw.circle(
                state.screen,
                constants.MOVE_COLOR,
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

    piece_image = state.piece_images.get(
        piece
    )

    if piece_image is not None:

        offset_x = (
            (
                constants.SQUARE_SIZE
                -
                piece_image.get_width()
            )
            //
            2
        )

        offset_y = (
            (
                constants.SQUARE_SIZE
                -
                piece_image.get_height()
            )
            //
            2
        )

        state.screen.blit(
            piece_image,
            (
                pixel_x + offset_x,
                pixel_y + offset_y
            )
        )

        return

    symbol = constants.piece_symbols[piece]

    shadow = state.piece_font.render(
        symbol,
        True,
        (80, 80, 80)
    )

    state.screen.blit(
        shadow,
        (
            pixel_x + 12,
            pixel_y + 9
        )
    )

    font_image = state.piece_font.render(
        symbol,
        True,
        constants.WHITE
        if piece[0] == "W"
        else constants.BLACK
    )

    state.screen.blit(
        font_image,
        (
            pixel_x + 8,
            pixel_y + 5
        )
    )


def draw_pieces():

    skip_squares = set()

    if state.move_animation is not None:

        skip_squares.add(
            state.move_animation["start"]
        )

        rook_path = state.move_animation[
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

            piece = state.board[row][col]

            if piece is None:
                continue

            draw_piece_at(
                piece,
                *actions.square_top_left(
                    row,
                    col
                )
            )

    if state.move_animation is None:
        return

    progress = actions.ease_out_cubic(
        actions.get_animation_progress()
    )

    start_row, start_col = state.move_animation[
        "start"
    ]

    end_row, end_col = state.move_animation[
        "end"
    ]

    start_x, start_y = actions.square_top_left(
        start_row,
        start_col
    )

    end_x, end_y = actions.square_top_left(
        end_row,
        end_col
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
        state.move_animation["piece"],
        piece_x,
        piece_y
    )

    rook_path = state.move_animation["rook"]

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

    rook_start_x, rook_start_y = actions.square_top_left(
        rook_start_row,
        rook_start_col
    )

    rook_end_x, rook_end_y = actions.square_top_left(
        rook_end_row,
        rook_end_col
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
            if state.board_flipped
            else
            screen_col
        )

        text = state.coordinate_font.render(
            files[board_col],
            True,
            constants.BLACK
        )

        state.screen.blit(
            text,
            (
                screen_col * constants.SQUARE_SIZE + 6,
                constants.BOARD_SIZE - 24
            )
        )

    for screen_row in range(8):

        board_row = (
            7 - screen_row
            if state.board_flipped
            else
            screen_row
        )

        text = state.coordinate_font.render(
            str(8 - board_row),
            True,
            constants.BLACK
        )

        state.screen.blit(
            text,
            (
                5,
                screen_row * constants.SQUARE_SIZE + 3
            )
        )

# ============================================================
# PLAYER TURN NAME
# ============================================================

def get_current_player_name():

    if state.game_mode == "computer":

        if state.current_turn == state.player_color:

            return state.player1_name

        return "Computer"

    if state.current_turn == "W":

        return state.player1_name

    return state.player2_name

# ============================================================
# CHESS PANEL
# ============================================================

def draw_chess_panel():

    panel_x = constants.BOARD_SIZE

    pygame.draw.rect(
        state.screen,
        constants.PANEL_COLOR,
        (
            panel_x,
            0,
            constants.SIDE_PANEL_WIDTH,
            constants.HEIGHT
        )
    )

    title = state.subtitle_font.render(
        "PYTHON CHESS",
        True,
        constants.WHITE
    )

    title_rect = title.get_rect(
        center=(
            panel_x
            +
            constants.SIDE_PANEL_WIDTH // 2,
            40
        )
    )

    state.screen.blit(
        title,
        title_rect
    )

    mode_text = (
        "VS COMPUTER"
        if state.game_mode == "computer"
        else
        "VS PLAYER"
    )

    mode_image = state.small_font.render(
        mode_text,
        True,
        constants.GRAY
    )

    mode_rect = mode_image.get_rect(
        center=(
            panel_x
            +
            constants.SIDE_PANEL_WIDTH // 2,
            78
        )
    )

    state.screen.blit(
        mode_image,
        mode_rect
    )

    if state.game_mode == "computer":

        difficulty_text = state.small_font.render(
            f"Difficulty: {state.difficulty}",
            True,
            constants.GRAY
        )

        difficulty_rect = difficulty_text.get_rect(
            center=(
                panel_x
                +
                constants.SIDE_PANEL_WIDTH // 2,
                105
            )
        )

        state.screen.blit(
            difficulty_text,
            difficulty_rect
        )

        color_label = (
            "You: White"
            if state.player_color == "W"
            else
            "You: Black"
        )

        color_info = state.small_font.render(
            color_label,
            True,
            constants.GRAY
        )

        color_info_rect = color_info.get_rect(
            center=(
                panel_x
                +
                constants.SIDE_PANEL_WIDTH // 2,
                128
            )
        )

        state.screen.blit(
            color_info,
            color_info_rect
        )

        if state.time_control != "OFF":

            clock_info = state.small_font.render(
                f"Clock: {state.time_control}",
                True,
                constants.GRAY
            )

            clock_info_rect = clock_info.get_rect(
                center=(
                    panel_x
                    +
                    constants.SIDE_PANEL_WIDTH // 2,
                    151
                )
            )

            state.screen.blit(
                clock_info,
                clock_info_rect
            )

    else:

        player_text = state.small_font.render(
            f"{state.player1_name} vs {state.player2_name}",
            True,
            constants.GRAY
        )

        player_rect = player_text.get_rect(
            center=(
                panel_x
                +
                constants.SIDE_PANEL_WIDTH // 2,
                105
            )
        )

        state.screen.blit(
            player_text,
            player_rect
        )

        if state.time_control != "OFF":

            clock_info = state.small_font.render(
                f"Clock: {state.time_control}",
                True,
                constants.GRAY
            )

            clock_info_rect = clock_info.get_rect(
                center=(
                    panel_x
                    +
                    constants.SIDE_PANEL_WIDTH // 2,
                    125
                )
            )

            state.screen.blit(
                clock_info,
                clock_info_rect
            )

    if state.game_over:

        turn_text = "GAME OVER"

    elif state.bot_thinking:

        turn_text = "COMPUTER THINKING..."

    else:

        turn_text = (
            get_current_player_name()
            +
            "'S TURN"
        )

    turn_image = state.menu_font.render(
        turn_text,
        True,
        constants.WHITE
    )

    turn_rect = turn_image.get_rect(
        center=(
            panel_x
            +
            constants.SIDE_PANEL_WIDTH // 2,
            185
        )
    )

    state.screen.blit(
        turn_image,
        turn_rect
    )

    # Color

    if not state.game_over:

        color_text = state.small_font.render(
            (
                "WHITE"
                if state.current_turn == "W"
                else
                "BLACK"
            ),
            True,
            constants.GRAY
        )

        color_rect = color_text.get_rect(
            center=(
                panel_x
                +
                constants.SIDE_PANEL_WIDTH // 2,
                215
            )
        )

        state.screen.blit(
            color_text,
            color_rect
        )

    clock_offset = 0

    if state.time_control != "OFF":

        clock_offset = 70

        box_width = 95

        box_height = 42

        gap = 12

        total_width = box_width * 2 + gap

        start_x = (
            panel_x
            +
            (
                constants.SIDE_PANEL_WIDTH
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
                state.white_time,
                start_x
            ),

            (
                "B",
                state.black_time,
                start_x + box_width + gap
            )
        ]

        for (
            color_key,
            seconds_left,
            box_x
        ) in clocks:

            active = (
                state.current_turn == color_key
                and
                not state.game_over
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
                state.screen,
                constants.BUTTON_HOVER
                if active
                else constants.BUTTON_COLOR,
                box_rect,
                border_radius=8
            )

            if active:

                pygame.draw.rect(
                    state.screen,
                    constants.YELLOW,
                    box_rect,
                    2,
                    border_radius=8
                )

            time_color = (
                constants.RED
                if low_time
                else constants.WHITE
            )

            time_image = state.menu_font.render(
                actions.format_clock(
                    seconds_left
                ),
                True,
                time_color
            )

            time_rect = time_image.get_rect(
                center=box_rect.center
            )

            state.screen.blit(
                time_image,
                time_rect
            )

    if (
        not state.game_over
        and
        rules.is_in_check(state.current_turn)
    ):

        pulse = 0.5 + 0.5 * math.sin(
            time.time() * 7
        )

        check_color = (
            255,
            int(70 + 100 * pulse),
            int(70 + 60 * pulse)
        )

        check_text = state.menu_font.render(
            "CHECK!",
            True,
            check_color
        )

        check_rect = check_text.get_rect(
            center=(
                panel_x
                +
                constants.SIDE_PANEL_WIDTH // 2,
                245 + clock_offset
            )
        )

        state.screen.blit(
            check_text,
            check_rect
        )

    moves_title = state.small_font.render(
        "MOVES",
        True,
        constants.WHITE
    )

    moves_title_rect = moves_title.get_rect(
        center=(
            panel_x
            +
            constants.SIDE_PANEL_WIDTH // 2,
            280 + clock_offset
        )
    )

    state.screen.blit(
        moves_title,
        moves_title_rect
    )

    move_lines = []

    for i in range(
        0,
        len(state.move_history),
        2
    ):

        number = (i // 2) + 1

        white_move = state.move_history[i]

        black_move = ""

        if i + 1 < len(state.move_history):

            black_move = state.move_history[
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

    list_y = 305 + clock_offset

    if not visible_lines:

        empty_text = state.small_font.render(
            "No moves yet",
            True,
            constants.GRAY
        )

        empty_rect = empty_text.get_rect(
            center=(
                panel_x
                +
                constants.SIDE_PANEL_WIDTH // 2,
                list_y + 20
            )
        )

        state.screen.blit(
            empty_text,
            empty_rect
        )

    else:

        for index, line in enumerate(
            visible_lines
        ):

            line_image = state.small_font.render(
                line,
                True,
                constants.GRAY
            )

            state.screen.blit(
                line_image,
                (
                    panel_x + 28,
                    list_y
                    +
                    index * 22
                )
            )

    button_width = constants.SIDE_PANEL_WIDTH - 80

    half_width = (
        button_width - 10
    ) // 2

    undo_rect = pygame.Rect(
        panel_x + 40,
        435,
        half_width,
        36
    )

    flip_rect = pygame.Rect(
        panel_x + 40 + half_width + 10,
        435,
        half_width,
        36
    )

    resign_rect = pygame.Rect(
        panel_x + 40,
        480,
        half_width,
        36
    )

    rematch_rect = pygame.Rect(
        panel_x + 40 + half_width + 10,
        480,
        half_width,
        36
    )

    save_rect = pygame.Rect(
        panel_x + 40,
        525,
        half_width,
        36
    )

    load_rect = pygame.Rect(
        panel_x + 40 + half_width + 10,
        525,
        half_width,
        36
    )

    pgn_rect = pygame.Rect(
        panel_x + 40,
        570,
        button_width,
        36
    )

    menu_rect = pygame.Rect(
        panel_x + 40,
        615,
        button_width,
        36
    )

    draw_button(
        undo_rect,
        "UNDO",
        disabled=len(state.undo_stack) == 0
    )

    draw_button(
        flip_rect,
        "FLIP",
        active=state.board_flipped
    )

    draw_button(
        resign_rect,
        "RESIGN",
        disabled=state.game_over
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
        disabled=not actions.save_file_exists()
    )

    draw_button(
        pgn_rect,
        "EXPORT PGN",
        disabled=len(state.move_history) == 0
    )

    draw_button(
        menu_rect,
        "MAIN MENU"
    )

    if (
        state.save_status_message
        and
        time.time() - state.save_status_time < 2.0
    ):

        status_image = state.small_font.render(
            state.save_status_message,
            True,
            constants.GREEN
        )

        status_rect = status_image.get_rect(
            center=(
                panel_x
                +
                constants.SIDE_PANEL_WIDTH // 2,
                665
            )
        )

        state.screen.blit(
            status_image,
            status_rect
        )

# ============================================================
# GAME OVER
# ============================================================

def draw_game_over():

    if state.game_over_started_at is None:

        state.game_over_started_at = time.time()

    elapsed = (
        time.time()
        -
        state.game_over_started_at
    )

    fade = min(
        1.0,
        elapsed / 0.4
    )

    overlay = pygame.Surface(
        (
            constants.BOARD_SIZE,
            constants.BOARD_SIZE
        ),
        pygame.SRCALPHA
    )

    overlay.fill(
        (
            0,
            0,
            0,
            int(175 * fade)
        )
    )

    state.screen.blit(
        overlay,
        (0, 0)
    )

    result_upper = state.game_result.upper()

    if "CHECKMATE" in result_upper:

        banner = "CHECKMATE"

        banner_color = (
            255,
            90,
            90
        )

    elif "STALEMATE" in result_upper:

        banner = "STALEMATE"

        banner_color = constants.YELLOW

    elif "RESIGN" in result_upper:

        banner = "RESIGNATION"

        banner_color = (
            255,
            170,
            80
        )

    elif "TIME" in result_upper:

        banner = "TIME OUT"

        banner_color = (
            255,
            170,
            80
        )

    else:

        banner = "GAME OVER"

        banner_color = constants.WHITE

    slide = min(
        1.0,
        elapsed / 0.35
    )

    banner_y = (
        constants.BOARD_SIZE // 2
        -
        40
        +
        int(
            (1 - slide) * 30
        )
    )

    panel_rect = pygame.Rect(
        constants.BOARD_SIZE // 2 - 260,
        banner_y - 35,
        520,
        150
    )

    panel_surface = pygame.Surface(
        panel_rect.size,
        pygame.SRCALPHA
    )

    panel_surface.fill(
        (
            25,
            25,
            30,
            int(220 * fade)
        )
    )

    state.screen.blit(
        panel_surface,
        panel_rect.topleft
    )

    pygame.draw.rect(
        state.screen,
        banner_color,
        panel_rect,
        3,
        border_radius=12
    )

    title_image = state.subtitle_font.render(
        banner,
        True,
        banner_color
    )

    title_rect = title_image.get_rect(
        center=(
            constants.BOARD_SIZE // 2,
            banner_y
        )
    )

    state.screen.blit(
        title_image,
        title_rect
    )

    result_image = state.menu_font.render(
        state.game_result,
        True,
        constants.WHITE
    )

    result_rect = result_image.get_rect(
        center=(
            constants.BOARD_SIZE // 2,
            banner_y + 42
        )
    )

    state.screen.blit(
        result_image,
        result_rect
    )

    hint_pulse = 0.5 + 0.5 * math.sin(
        time.time() * 3
    )

    hint_color = (
        int(140 + 80 * hint_pulse),
        int(140 + 80 * hint_pulse),
        int(140 + 80 * hint_pulse)
    )

    hint_image = state.small_font.render(
        "Rematch or Main Menu to continue",
        True,
        hint_color
    )

    hint_rect = hint_image.get_rect(
        center=(
            constants.BOARD_SIZE // 2,
            banner_y + 78
        )
    )

    state.screen.blit(
        hint_image,
        hint_rect
    )


def draw_chess():

    state.screen.fill(
        constants.PANEL_COLOR
    )

    draw_board()

    draw_last_move()

    draw_check()

    draw_selected_square()

    draw_legal_moves()

    draw_pieces()

    draw_check_overlay()

    draw_coordinates()

    draw_chess_panel()

    if state.promotion_pending:

        draw_promotion_menu()

    if state.game_over:

        draw_game_over()

# ============================================================
# START PLAYER GAME
# ============================================================

