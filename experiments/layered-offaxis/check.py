from decimal import Decimal, localcontext
from math import factorial
from pathlib import Path


def recount():
    # The fractional term orders start at x and end at x^23/23!.
    with localcontext() as context:
        context.prec = 45
        angle = Decimal("3.1415926535897932384626433832795028841971693993751") / 18
        sine = sum((-1)**i * angle**(2 * i + 1) / factorial(2 * i + 1) for i in range(12))
        y_source = 940 * sine
        duration = Decimal(1797) / 9766
        offsets = [0, 25, 50, 100, 150, 200, 250, 300]
        expected = ["offset_m layered_lower_ms constant_ms"]
        gaps = []

        for offset in offsets:
            # Use the radial identity rather than computing the two 3D coordinates.
            midpoint = 940**2 + offset**2 + (200 - 5)**2
            far = (midpoint + 2 * offset * y_source).sqrt()
            near = (midpoint - 2 * offset * y_source).sqrt()
            spread = 4 * offset * y_source
            gaps.append((1000 * 1400 * spread / (2 * 1600**2 * far),
                         1000 * spread / (1500 * (far + near))))
            expected.append(f"{offset} {gaps[-1][0]:.6f} {gaps[-1][1]:.6f}")

        for pick_ms in (1, 5, 10):
            for key, (name, speed) in enumerate((("layered", 1400), ("constant", 1500))):
                # Convert to milliseconds before applying the displacement bound.
                mover_ms = 20 * (1000 * duration + 2 * pick_ms) / (speed - 10)
                threshold_ms = 8 * pick_ms + mover_ms
                wins = [b for b, pair in zip(offsets, gaps) if pair[key] > threshold_ms]
                first = wins[0] if wins else "none"
                expected.append(
                    f"{name} +/-{pick_ms} ms: {len(wins)}/{len(offsets)}"
                    f" first={first} m cutoff={threshold_ms:.6f} ms"
                    f" offsets={','.join(str(win) for win in wins) or 'none'}"
                )

    # Reflection changes only x. Both horizontal squared ranges and endpoint
    # depths agree exactly, which suffices for identical travel times in c(z).
    receivers = [(0, depth) for depth in (175, 200, 250, 275)]
    receivers.extend((y, 200) for b in offsets for y in (-b, b))
    for receiver_y, depth in receivers:
        first = (940**2 + receiver_y**2, 5, depth)
        reflected = ((-940)**2 + receiver_y**2, 5, depth)
        assert first == reflected
    expected.append("mirror control: equal ranges at every receiver")
    return expected


if __name__ == "__main__":
    path = Path(__file__).with_name("output.txt")
    assert path.read_text(encoding="utf-8").splitlines() == recount()
    print("CHECK PASS: decimal design recount and planar mirror control")
