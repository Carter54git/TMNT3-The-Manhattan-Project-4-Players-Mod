"""Read-only cross-check of the two player banks in campaign checkpoints."""
from report29 import Path, tags, rows

for tag in tags:
    n = int(tag[-1])
    signature = Path('r29-' + tag[:2] + '.nes').read_bytes()[0x24010:0x24030]
    previous = None
    drops = [0] * n
    checked = 0
    for frame, section, phase, *_ in rows(tag):
        checkpoint = Path('run29' + tag, str(frame))
        if phase != 14 or not checkpoint.is_file():
            continue
        data = checkpoint.read_bytes()
        offset = data.index(signature)
        if not data[offset + 0x1ff1] or data[offset + 0x1ff2] != section:
            continue
        ram = data.index(b'RAM\0\x00\x08\x00\x00') + 8
        slots = [ram, ram + 1, offset + 4096, offset + 4097][:n]
        assert [data[p + 104] for p in slots] == list(range(n)), (tag, frame)
        lives = [data[p + 106] & 63 for p in slots]
        if previous:
            for i, current in enumerate(lives):
                if current < previous[i]:
                    drops[i] += 1
        previous = lives
        checked += 1
    print(tag, 'checkpoints', checked, 'life count decreases', drops)
    assert checked and min(drops) > 0
