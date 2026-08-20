import array
import math

import pygame

import state

def make_tone(
    frequency,
    duration_ms,
    volume=0.35
):

    if not state.mixer_ready:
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

    if not state.mixer_ready:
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


def play_game_sound(kind):

    if not state.sound_enabled:
        return

    if not state.mixer_ready:
        return

    sound = None

    if kind == "move":

        sound = state.sound_move

    elif kind == "capture":

        sound = state.sound_capture

    elif kind == "check":

        sound = state.sound_check

    elif kind == "promote":

        sound = state.sound_promote

    if sound is not None:

        sound.play()

