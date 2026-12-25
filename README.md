# Servo Loop Shaping — offline analysis

A small Python toolkit for exploring measured frequency-response functions
(FRFs) and previewing controller changes without communicating with hardware.
This is a deliberately limited, private starter subset of a larger personal
loop-shaping tool.

## Inputs

Frequency-domain acquisitions saved from ETEL ComET using **File → Save
Acquisition** (TXT) are the intended input. The parser expects a text export
containing a `[DATA]` section with comma-separated rows and optionally
`[Registers]` afterward. Each data row contains frequency (Hz) followed by
16 pairs of magnitude (dB) and phase (degrees), i.e. 33 columns total.
An equivalent CSV with the same column order is also accepted. Not all
ComET versions, acquisition types or export formats are supported.
Time-domain trace files are outside this starter subset.

The parser uses column order (not the exported gain/phase header spelling);
it rejects malformed rows, nonfinite values, and nonpositive or non-increasing
frequencies. Verify the channel mapping, feedback sign, units and data
quality from the acquisition before interpreting results. In particular,
do not assume a mechanical closed-loop FRF is the open-loop plant.

## Run locally

Python 3.10+.

```bash
python -m pip install -r requirements.txt
python examples/generate_example.py synthetic.txt
python preview.py synthetic.txt --channel 2 --fs 10000 --notch 100 --width 20 --depth 10 --output preview.png
python -m unittest discover -s tests -v
```

The example is computed from an arbitrary mathematical model, not an
acquisition from production equipment. Channel 2 is a synthetic open-loop
response. For a real acquisition, select the verified open-loop channel
and provide the actual controller execution rate.

## Included

- TXT / CSV complex FRF import and numeric CSV export.
- Complex FRF arithmetic with explicit identical-frequency-grid checks.
- Gain/phase crossings, gain/phase margins, sampled sensitivity peak.
- Generic digital PID, notch, anti-notch and low-pass filter models;
  offline response prediction with unity negative feedback.
- A lightweight command-line Bode comparison and synthetic smoke tests.

## Limitations and privacy

Sampled frequency-domain metrics do not establish full-band or internal
closed-loop stability. Narrow peaks or crossings may fall between samples;
an absent crossover is not proof of adequate margin. Models are generic
and not guaranteed to match manufacturer-specific digital implementation.
Do not deploy previewed gains or coefficients directly on real hardware.

No controller connectivity, EDI/SDK, device register writes, firmware,
production data or original acquisition logs are included. Real exports may
contain controller parameters and register metadata as well as frequency data:
keep them local and never commit them. The ignore rules are a convenience,
not a substitute for checking staged files.

This is an independent analysis utility, not affiliated with or endorsed by
ETEL. Product names identify the intended input format only. No distribution
license is granted at this stage; review ownership and disclosure permissions
before adding more code or changing the repository visibility.
