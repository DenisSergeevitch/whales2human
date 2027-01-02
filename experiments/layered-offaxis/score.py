from math import cos, dist, radians, sin


OFFSETS = (0, 25, 50, 100, 150, 200, 250, 300)
ERRORS_MS = (1, 5, 10)
SOURCE_A = (940, 0, 5)
SOURCE_B = (940 * cos(radians(10)), 940 * sin(radians(10)), 5)
REFERENCE_INTERVAL = 1797 / 9766
MOVER_SPEED = 10
MIN_SPEED, MAX_SPEED, CONSTANT_SPEED = 1400, 1600, 1500


def witness_separation(offset):
    far = (0, -offset, 200)
    near = (0, offset, 200)
    assert dist(SOURCE_A, far) == dist(SOURCE_A, near)
    far_chord = dist(SOURCE_B, far)
    near_chord = dist(SOURCE_B, near)
    chord_difference = far_chord - near_chord
    layered_lower = (
        MIN_SPEED * chord_difference * (far_chord + near_chord)
        / (2 * MAX_SPEED**2 * far_chord)
    )
    return layered_lower, chord_difference / CONSTANT_SPEED


def threshold(mark_error, minimum_speed):
    emission_gap = (REFERENCE_INTERVAL + 2 * mark_error) / (1 - MOVER_SPEED / minimum_speed)
    one_mover_upper = 2 * MOVER_SPEED * emission_gap / minimum_speed
    return one_mover_upper + 8 * mark_error


def main():
    print("offset_m layered_lower_ms constant_ms")
    separations = [witness_separation(offset) for offset in OFFSETS]
    for offset, (layered, constant) in zip(OFFSETS, separations):
        print(f"{offset} {1000 * layered:.6f} {1000 * constant:.6f}")

    for error_ms in ERRORS_MS:
        error = error_ms / 1000
        for column, (name, speed) in enumerate(
            (("layered", MIN_SPEED), ("constant", CONSTANT_SPEED))
        ):
            cutoff = threshold(error, speed)
            passed = [
                offset
                for offset, separation in zip(OFFSETS, separations)
                if separation[column] > cutoff
            ]
            first = str(passed[0]) if passed else "none"
            passes = ",".join(map(str, passed)) if passed else "none"
            print(
                f"{name} +/-{error_ms} ms: {len(passed)}/{len(OFFSETS)}"
                f" first={first} m cutoff={1000 * cutoff:.6f} ms offsets={passes}"
            )

    mirrored = (-SOURCE_A[0], 0, SOURCE_A[2])
    receivers = [(0, 0, depth) for depth in (175, 200, 250, 275)]
    receivers.extend((0, sign * offset, 200) for offset in OFFSETS for sign in (-1, 1))
    assert all(dist(SOURCE_A, receiver) == dist(mirrored, receiver) for receiver in receivers)
    print("mirror control: equal ranges at every receiver")


if __name__ == "__main__":
    main()
