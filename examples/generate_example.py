"""Create a synthetic 16-channel frequency sweep, unrelated to any hardware."""
import argparse
from pathlib import Path
import numpy as np

def generate(path):
    f = np.geomspace(1, 2000, 300)
    s = 2j * np.pi * f
    p = 1 / ((1 + s / (2*np.pi*40)) * (1 + s / (2*np.pi*200)))
    c = 2 + 30/s
    l = p*c
    inner = 10/(s/(2*np.pi))
    groups = [l, l/(1+l), 1/(1+l), inner, inner/(1+inner),
              1/(1+inner), p, 1/p]
    columns = [f]
    for h in groups:
        for _ in range(2):
            columns.extend([20*np.log10(abs(h)), np.angle(h, deg=True)])
    with Path(path).open('w', encoding='utf-8') as out:
        for i in range(1, 17):
            out.write(f'{i}_Transfer function name,Synthetic FRF {i:02d}\n')
        out.write('[DATA]\nFrequency [Hz],' +
                  ','.join(f'Gain {i} [dB],Phase {i} [deg]' for i in range(1,17)) + '\n')
        np.savetxt(out, np.column_stack(columns), delimiter=',', fmt='%.12g')
        out.write('[Registers]\n')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    generate(parser.parse_args().output)
