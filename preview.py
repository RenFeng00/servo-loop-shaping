"""Read an exported FRF and preview a generic notch filter offline."""
import argparse
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from core.data import load
from core.design import Filter, predict
from core.metrics import analyze

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--channel', type=int, required=True, choices=range(1,17),
                        help='Verified open-loop channel (1 through 16)')
    parser.add_argument('--fs', type=float, required=True, help='Controller execution rate in Hz')
    parser.add_argument('--notch', type=float, help='Notch center in Hz')
    parser.add_argument('--width', type=float, default=20, help='Nominal notch width in Hz')
    parser.add_argument('--depth', type=float, default=10, help='Notch depth in dB')
    parser.add_argument('--output', type=Path, default=Path('preview.png'))
    args = parser.parse_args()
    ds = load(args.input)
    frf = ds.channels[args.channel]
    filters = [] if args.notch is None else [
        Filter('Notch', args.notch, args.width, args.depth)]
    l, _, _, _ = predict(frf.f, frf.h, args.fs, filters)
    fig, axes = plt.subplots(2, 1, sharex=True, figsize=(8,6))
    for label, h in [('Original', frf.h), ('Offline preview', l)]:
        metrics = analyze(frf.f, h, 'open')
        print(label, 'gain crossings (Hz, PM deg, direction, phase):', metrics['gain_cross'])
        print(label, 'phase crossings (Hz, GM dB, direction, phase):', metrics['phase_cross'])
        print(label, 'sampled Ms:', metrics['ms'])
        axes[0].semilogx(frf.f, metrics['gain'], label=label)
        axes[1].semilogx(frf.f, metrics['phase'], label=label)
    for ax, ylabel in zip(axes, ['Magnitude (dB)', 'Unwrapped phase (deg)']):
        ax.set_ylabel(ylabel)
        ax.grid(True, which='both', alpha=.25)
        ax.legend()
    axes[1].set_xlabel('Frequency (Hz)')
    fig.tight_layout()
    fig.savefig(args.output, dpi=150)
    plt.close(fig)

if __name__ == '__main__':
    main()
