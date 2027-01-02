## What the 1.388 ms correction means

The [Rychen et al. archive](https://doi.org/10.5281/zenodo.7886409)
includes `Python.zip`. In `Python/Explore/Transmission.ipynb` the authors
use 1.388 ms and start the pressure segment `int(0.001388 * 50000)`
samples later, or 69 samples. Here the [plan](plan.md) subtracts the
full 69.4 samples after peak selection. The 0.4 sample difference
amounts to 8 µs, or 1.14 cm at 1425.45 m/s.

This is a reasonable **nominal converter latency**. At the original
51.2 kHz before [resampling](https://arxiv.org/pdf/2306.04276#page=12),
the [NI 9234 input](https://download.ni.com/support/manuals/374238a_02.pdf#page=9)
takes (40 + 5/512)/51200 s + 2.6 µs, or 784.041 µs. The
[NI 9260 output](https://download.ni.com/support/manuals/376926a_02.pdf#page=8)
takes 30.767/51200 s + 3.2 µs, or 604.118 µs. Their sum rounds to
1.388 ms.

The same archive's `Python/Speaker Calibration/Speaker Calibration.tex`,
section *Impulse response function*, uses another setting. On
28 December 2021 near Skjervøy, Norway, the authors found a power peak
at 2.18 ms for a nominal 1 m path. Subtracting 1 m at their assumed
1500 m/s leaves about 1.51 ms for all other effects. The component
delays printed there sum to 1.396 ms despite a stated 1.388 ms.
The module specifications above explain the nominal choice. This
other recording cannot fix the end-to-end delay at Lake Zurich.
A common subtraction cancels exactly in the span across sensors.
Channel mismatch, filtering and hydrophone response are separate
uncertainties.

To locate these sources in the [version 1 files](https://zenodo.org/records/7886409),
the ZIP member CRC-32 values for the notebook and TeX file are
`dc1efe53` and `10a343ae`. Their compressed ranges including local
headers are 7202069–7458355 and 436029416–436045563, inclusive,
in the 439358250-byte archive. Neither file is an input to the
measurement scripts.
