"""Find the director's cue for a frame in A Little Further. Python 3.8+, standard library."""
# SPDX-License-Identifier: Apache-2.0
from argparse import ArgumentParser, ArgumentTypeError
from pathlib import Path
import csv
import re

ROOT = Path(__file__).resolve().parents[1]
FPS = 30
END = 5124

def read_frame(value):
    parts = re.sub('^F', '', value.upper())
    if re.fullmatch('[0-9]+', parts):
        n = int(parts)
    elif re.fullmatch('[0-9]+:[0-5][0-9]:[0-2][0-9]', parts):
        minute, second, frame = map(int, parts.split(':'))
        n = (minute * 60 + second) * FPS + frame
    else:
        raise ArgumentTypeError('Use 3500, F3500 or 01:56:20 (minutes, seconds, frames).')
    if not 0 <= n < END:
        raise ArgumentTypeError('Frame must be between 0 and 5123.')
    return n

def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('frame', type=read_frame)
    n = cli.parse_args().frame
    timeline = ROOT / 'timeline'
    with (timeline / 'directors-cues.csv').open(newline='', encoding='utf-8-sig') as fh:
        row = next(r for r in csv.DictReader(fh)
                   if int(r['01 first frame']) <= n < int(r['01 end exclusive']))
    key = '| ' + row['01 film in MM:SS:FF 30 fps'] + ' |'
    line = next(t for t in (timeline / 'README.md').read_text(encoding='utf-8').splitlines()
                if t.startswith(key))
    print(f'F{n}   {n//1800:02}:{n//30%60:02}:{n%30:02}   |   Chapter {line.split("|")[3].strip()}')
    print('Original cue:', row['Shot intention'], row['Action or proposed wording'])
    print('See SOURCE_MAP.md for the chapter files.')
    for label, rel, number in re.findall(r'\[([^\]]+)\]\(\.\./(prompts/[^)#]+)#L([0-9]+)\)', line):
        text = (ROOT / rel).read_text(encoding='utf-8').splitlines()
        start = int(number)-1
        print(f'\n{label}  |  {rel}  |  line {number}')
        print('\n'.join(text[start:start+5]).rstrip())

if __name__ == '__main__':
    main()
