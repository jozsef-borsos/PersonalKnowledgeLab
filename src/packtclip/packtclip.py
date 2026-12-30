"""PacktClip 1.2 – Windows, Python 3.9+. A program mappájában dolgozik."""
from pathlib import Path
import re
import sys
import time

TOTAL = 2169
SIZE = 24
LAST = (TOTAL + SIZE - 1) // SIZE
NAME = re.compile(r'PacktPage(\d+)\.txt', re.I)
END = re.compile(r'\d+ (?:Pages?|\s*hours?(?: \d+ minutes?)?|minutes?)', re.I)
DATE = re.compile(r'[A-Za-z]{3} \d{4}')

def entries(text):
    lines = [s.strip() for s in text.splitlines()]
    if 'Your Owned Content' not in lines or 'Filter owned content' not in lines:
        return None
    if 'Free learning' not in lines or 'Ebooks & Videos' not in lines:
        raise ValueError('Hiányos másolat. Ctrl+A, majd Ctrl+C az egész oldalon.')
    body = lines[lines.index('Free learning')+2:lines.index('Ebooks & Videos')]
    result = []
    start = 0
    for i, line in enumerate(body):
        # A Packt néha mértékegység nélküli nullát ad meg.
        if i and (line == '0' or END.fullmatch(line)) and DATE.fullmatch(body[i-1]):
            block = [s for s in body[start:i-1] if s and not s.startswith('Download ')]
            if not block:
                raise ValueError('Hiányzó cím.')
            author = next((s for s in reversed(block) if s.startswith('By ')), '')
            result.append((block[0], author, body[i-1], line))
            start = i+1
    return result

def validate(data, number):
    expected = min(SIZE, TOTAL - SIZE*(number-1))
    if data is None or len(data) != expected or expected <= 0:
        raise ValueError(f'{number}. oldal: {len(data or [])} tétel, várt darabszám: {expected}.')

class History:
    def __init__(self):
        self.pages = {}
        self.items = set()
        self.total = 0

    def add(self, n, data):
        unique = set(data)
        repeats = len(data) - len(unique - self.items)
        self.pages.setdefault(tuple(data), n)
        self.items.update(unique)
        self.total += len(data)
        if repeats:
            print(f'Info: {n}. oldal, {repeats} ismétlődő rekord megtartva.')

def scan(folder):
    files = sorted((int(m[1]), p) for p in folder.iterdir() if (m := NAME.fullmatch(p.name)))
    seen = History()
    for n, (num, path) in enumerate(files, 1):
        if num != n:
            raise ValueError(f'Hiányzó vagy dupla sorszám: {n} helyett {path.name}.')
        data = entries(path.read_text(encoding='utf-8-sig'))
        validate(data, n)
        seen.add(n, data)
    return len(files)+1, seen

def save(folder, n, seen, text):
    data = entries(text)
    if data is None:
        return False
    validate(data, n)
    previous = seen.pages.get(tuple(data))
    if previous is not None:
        raise ValueError(f'Teljes egyezés a(z) {previous}. oldal tételeivel, azonos sorrendben.')
    path = folder / f'PacktPage{n:03}.txt'
    with path.open('x', encoding='utf-8', newline='\r\n') as f:
        f.write(text.replace('\r\n','\n').replace('\r','\n'))
    seen.add(n, data)
    print(f'OK  {path.name}  |  {seen.total}/{TOTAL}  |  {data[0][0][:50]}', flush=True)
    return True

def main():
    import ctypes, winsound, tkinter as tk
    folder = Path(__file__).resolve().parent
    print('PacktClip 1.2 – mentés ide:', folder)
    n, seen = scan(folder)
    if n > LAST:
        print('Már minden fájl megvan.')
        return
    root = tk.Tk()
    root.withdraw()
    seq = ctypes.windll.user32.GetClipboardSequenceNumber
    last = seq()
    print(f'Következő oldal: {n}. Ctrl+A, Ctrl+C a böngészőben. Leállítás itt: Ctrl+C.')
    while n <= LAST:
        time.sleep(.25)
        current = seq()
        if current == last:
            continue
        last = current
        try:
            text = root.clipboard_get()
        except tk.TclError:
            continue
        try:
            if current != seq() or not save(folder, n, seen, text):
                continue
        except ValueError as exc:
            print('Nincs mentés.', exc)
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            continue
        finally:
            del text
        n += 1
        winsound.MessageBeep(winsound.MB_OK)
        if n <= LAST:
            print('Következő oldal:', n)
    print('Kész, a darabszám egyezik.')

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('Leállítva.')
    except (ValueError, OSError, ImportError) as exc:
        sys.exit(f'Leállás: {exc}')
