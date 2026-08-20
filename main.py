import os

import pygame

import actions
import audio
import constants
import rules
import state
import ui


def init_mixer():

    try:

        pygame.mixer.init(
            frequency=22050,
            size=-16,
            channels=1,
            buffer=512
        )

        state.mixer_ready = True

    except Exception:

        state.mixer_ready = False


def init_display():

    state.screen = pygame.display.set_mode(
        (
            constants.WIDTH,
            constants.HEIGHT
        )
    )

    pygame.display.set_caption(
        "Python Chess"
    )

    state.clock = pygame.time.Clock()

    state.title_font = pygame.font.SysFont(
        "arial",
        70,
        bold=True
    )

    state.subtitle_font = pygame.font.SysFont(
        "arial",
        28,
        bold=True
    )

    state.menu_font = pygame.font.SysFont(
        "arial",
        22,
        bold=True
    )

    state.small_font = pygame.font.SysFont(
        "arial",
        17,
        bold=True
    )

    state.piece_font = pygame.font.SysFont(
        "segoeuisymbol",
        80
    )

    state.coordinate_font = pygame.font.SysFont(
        "arial",
        18,
        bold=True
    )

    state.message_font = pygame.font.SysFont(
        "arial",
        30,
        bold=True
    )

    state.input_font = pygame.font.SysFont(
        "arial",
        24
    )

    load_piece_images()


def load_piece_images():

    state.piece_images = {}

    size = int(
        constants.SQUARE_SIZE * 0.86
    )

    pieces_path = constants.pieces_dir()

    for piece_code, file_stem in constants.piece_image_names.items():

        image_path = os.path.join(
            pieces_path,
            file_stem + ".png"
        )

        if not os.path.exists(image_path):

            continue

        image = pygame.image.load(
            image_path
        ).convert_alpha()

        state.piece_images[piece_code] = (
            pygame.transform.smoothscale(
                image,
                (
                    size,
                    size
                )
            )
        )


def init_sounds():

    state.sound_move = audio.make_tone(
        520,
        70,
        0.28
    )

    state.sound_capture = audio.make_chord(
        [240, 360],
        110,
        0.32
    )

    state.sound_check = audio.make_chord(
        [660, 880],
        160,
        0.34
    )

    state.sound_promote = audio.make_chord(
        [523, 659, 784],
        180,
        0.30
    )


def init_name_rects():

    state.name_box_1 = pygame.Rect(
        constants.WIDTH // 2 - 180,
        300,
        360,
        55
    )

    state.name_box_2 = pygame.Rect(
        constants.WIDTH // 2 - 180,
        410,
        360,
        55
    )

    state.start_game_rect = pygame.Rect(
        constants.WIDTH // 2 - 140,
        530,
        280,
        60
    )

    state.back_name_rect = pygame.Rect(
        constants.WIDTH // 2 - 140,
        610,
        280,
        55
    )


def main():

    pygame.init()

    init_mixer()

    init_display()

    init_sounds()

    init_name_rects()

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

                if state.game_screen == constants.PLAYER_NAMES:

                    if event.key == pygame.K_TAB:

                        if state.active_name_input == 1:

                            state.active_name_input = 2

                        else:

                            state.active_name_input = 1

                    elif event.key == pygame.K_BACKSPACE:

                        if state.active_name_input == 1:

                            state.name_input_1 = (
                                state.name_input_1[:-1]
                            )

                        else:

                            state.name_input_2 = (
                                state.name_input_2[:-1]
                            )

                    elif event.key == pygame.K_RETURN:

                        if state.active_name_input == 1:

                            state.active_name_input = 2

                        else:

                            actions.start_player_game()

                            state.game_screen = constants.CHESS

                    else:

                        if len(event.unicode) > 0:

                            if (
                                event.unicode.isprintable()
                                and
                                len(
                                    state.name_input_1
                                    if state.active_name_input == 1
                                    else
                                    state.name_input_2
                                ) < 18
                            ):

                                if state.active_name_input == 1:

                                    state.name_input_1 += (
                                        event.unicode
                                    )

                                else:

                                    state.name_input_2 += (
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
                state.game_screen == constants.MENU
            ):

                mouse_x, mouse_y = event.pos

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

                if play_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_screen = constants.GAME_MODE_MENU

                elif load_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    if actions.save_file_exists():

                        actions.load_game_from_file()

                elif settings_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_screen = constants.SETTINGS

                elif how_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_screen = constants.HOW_TO_PLAY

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
                state.game_screen == constants.GAME_MODE_MENU
            ):

                mouse_x, mouse_y = event.pos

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

                if computer_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_mode = "computer"

                    state.game_screen = constants.DIFFICULTY_MENU

                elif player_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_mode = "player"

                    state.name_input_1 = ""

                    state.name_input_2 = ""

                    state.active_name_input = 1

                    state.game_screen = constants.PLAYER_NAMES

                elif back_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_screen = constants.MENU

            # ====================================================
            # PLAYER NAMES
            # ====================================================

            elif (
                event.type
                ==
                pygame.MOUSEBUTTONDOWN
                and
                state.game_screen == constants.PLAYER_NAMES
            ):

                mouse_x, mouse_y = event.pos

                if state.name_box_1.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.active_name_input = 1

                elif state.name_box_2.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.active_name_input = 2

                elif state.start_game_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.start_player_game()

                    state.game_screen = constants.CHESS

                elif state.back_name_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_screen = constants.GAME_MODE_MENU

            # ====================================================
            # DIFFICULTY
            # ====================================================

            elif (
                event.type
                ==
                pygame.MOUSEBUTTONDOWN
                and
                state.game_screen == constants.DIFFICULTY_MENU
            ):

                mouse_x, mouse_y = event.pos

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

                if easy_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.set_difficulty(
                        "EASY"
                    )

                    state.game_screen = constants.COLOR_MENU

                elif medium_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.set_difficulty(
                        "MEDIUM"
                    )

                    state.game_screen = constants.COLOR_MENU

                elif hard_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.set_difficulty(
                        "HARD"
                    )

                    state.game_screen = constants.COLOR_MENU

                elif back_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_screen = constants.GAME_MODE_MENU

            # ====================================================
            # COLOR MENU
            # ====================================================

            elif (
                event.type
                ==
                pygame.MOUSEBUTTONDOWN
                and
                state.game_screen == constants.COLOR_MENU
            ):

                mouse_x, mouse_y = event.pos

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

                if white_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.start_computer_game(
                        "W"
                    )

                elif black_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.start_computer_game(
                        "B"
                    )

                elif back_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_screen = constants.DIFFICULTY_MENU

            # ====================================================
            # SETTINGS
            # ====================================================

            elif (
                event.type
                ==
                pygame.MOUSEBUTTONDOWN
                and
                state.game_screen == constants.SETTINGS
            ):

                mouse_x, mouse_y = event.pos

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

                if difficulty_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_screen = constants.DIFFICULTY_MENU

                elif sound_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.sound_enabled = not state.sound_enabled

                elif theme_button_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.cycle_board_theme()

                elif time_button_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.cycle_time_control()

                elif back_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_screen = constants.MENU

            # ====================================================
            # HOW TO PLAY
            # ====================================================

            elif (
                event.type
                ==
                pygame.MOUSEBUTTONDOWN
                and
                state.game_screen == constants.HOW_TO_PLAY
            ):

                mouse_x, mouse_y = event.pos

                back_rect = pygame.Rect(
                    constants.WIDTH // 2 - 140,
                    650,
                    280,
                    55
                )

                if back_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    state.game_screen = constants.MENU

            # ====================================================
            # CHESS GAME
            # ====================================================

            elif (
                event.type
                ==
                pygame.MOUSEBUTTONDOWN
                and
                state.game_screen == constants.CHESS
            ):

                mouse_x, mouse_y = event.pos

                # -----------------------------------------------
                # PANEL BUTTONS
                # -----------------------------------------------

                button_width = constants.SIDE_PANEL_WIDTH - 80

                half_width = (
                    button_width - 10
                ) // 2

                undo_rect = pygame.Rect(
                    constants.BOARD_SIZE + 40,
                    435,
                    half_width,
                    36
                )

                flip_rect = pygame.Rect(
                    constants.BOARD_SIZE + 40 + half_width + 10,
                    435,
                    half_width,
                    36
                )

                resign_rect = pygame.Rect(
                    constants.BOARD_SIZE + 40,
                    480,
                    half_width,
                    36
                )

                rematch_rect = pygame.Rect(
                    constants.BOARD_SIZE + 40 + half_width + 10,
                    480,
                    half_width,
                    36
                )

                save_rect = pygame.Rect(
                    constants.BOARD_SIZE + 40,
                    525,
                    half_width,
                    36
                )

                load_rect = pygame.Rect(
                    constants.BOARD_SIZE + 40 + half_width + 10,
                    525,
                    half_width,
                    36
                )

                pgn_rect = pygame.Rect(
                    constants.BOARD_SIZE + 40,
                    570,
                    button_width,
                    36
                )

                menu_rect = pygame.Rect(
                    constants.BOARD_SIZE + 40,
                    615,
                    button_width,
                    36
                )

                if rematch_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.rematch_game()

                    continue

                if menu_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.reset_game()

                    state.game_screen = constants.MENU

                    continue

                if save_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.save_game_to_file()

                    continue

                if load_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    if actions.save_file_exists():

                        actions.load_game_from_file()

                    continue

                if pgn_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    if state.move_history:

                        actions.export_pgn_to_file()

                    continue

                if flip_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    actions.toggle_board_flip()

                    continue

                if undo_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    if state.move_animation is None:

                        actions.undo_move()

                    continue

                if resign_rect.collidepoint(
                    mouse_x,
                    mouse_y
                ):

                    if state.move_animation is None:

                        actions.resign_game()

                    continue

                # -----------------------------------------------
                # BOT TURN
                # -----------------------------------------------

                if (
                    state.game_mode == "computer"
                    and
                    state.bot_thinking
                ):

                    continue

                if state.move_animation is not None:
                    continue

                if state.game_over:
                    continue

                if state.promotion_pending:

                    for (
                        option,
                        rect
                    ) in actions.get_promotion_option_rects():

                        if rect.collidepoint(
                            mouse_x,
                            mouse_y
                        ):

                            actions.choose_promotion(
                                option
                            )

                            break

                    continue

                # -----------------------------------------------
                # BOARD
                # -----------------------------------------------

                if (
                    mouse_x >= constants.BOARD_SIZE
                    or
                    mouse_y >= constants.BOARD_SIZE
                ):

                    continue

                col = (
                    mouse_x
                    //
                    constants.SQUARE_SIZE
                )

                row = (
                    mouse_y
                    //
                    constants.SQUARE_SIZE
                )

                row, col = actions.screen_to_board(
                    row,
                    col
                )

                clicked_square = (
                    row,
                    col
                )

                piece = state.board[row][col]

                # -----------------------------------------------
                # COMPUTER MODE
                # -----------------------------------------------

                if (
                    state.game_mode == "computer"
                    and
                    state.current_turn != state.player_color
                ):

                    continue

                # -----------------------------------------------
                # SELECT
                # -----------------------------------------------

                if state.selected_square is None:

                    if piece is not None:

                        if piece[0] == state.current_turn:

                            state.selected_square = (
                                row,
                                col
                            )

                            state.legal_moves = rules.get_legal_moves(
                                state.selected_square
                            )

                # -----------------------------------------------
                # SECOND CLICK
                # -----------------------------------------------

                else:

                    if (
                        piece is not None
                        and
                        piece[0] == state.current_turn
                    ):

                        state.selected_square = (
                            row,
                            col
                        )

                        state.legal_moves = rules.get_legal_moves(
                            state.selected_square
                        )

                    elif (
                        clicked_square
                        in
                        state.legal_moves
                    ):

                        actions.start_move_animation(
                            state.selected_square,
                            clicked_square,
                            auto_promote=False,
                            source="human"
                        )

                    else:

                        state.selected_square = None

                        state.legal_moves = []

        # ========================================================
        # ANIMATION
        # ========================================================

        if state.game_screen == constants.CHESS:

            actions.update_move_animation()

        # ========================================================
        # CLOCK
        # ========================================================

        if state.game_screen == constants.CHESS:

            actions.update_clocks()

        # ========================================================
        # BOT
        # ========================================================

        if (
            state.game_screen == constants.CHESS
            and
            state.game_mode == "computer"
        ):

            actions.execute_bot_turn()

        # ========================================================
        # DRAW
        # ========================================================

        if state.game_screen == constants.MENU:

            ui.draw_main_menu()

        elif state.game_screen == constants.GAME_MODE_MENU:

            ui.draw_game_mode_menu()

        elif state.game_screen == constants.PLAYER_NAMES:

            ui.draw_player_names()

        elif state.game_screen == constants.DIFFICULTY_MENU:

            ui.draw_difficulty_menu()

        elif state.game_screen == constants.COLOR_MENU:

            ui.draw_color_menu()

        elif state.game_screen == constants.SETTINGS:

            ui.draw_settings()

        elif state.game_screen == constants.HOW_TO_PLAY:

            ui.draw_how_to_play()

        elif state.game_screen == constants.CHESS:

            ui.draw_chess()

        pygame.display.flip()

        state.clock.tick(60)

    pygame.quit()


if __name__ == "__main__":

    main()
