# Добавить скины в общий каталог W Client.
#   python add-skin.py файл.png [ещё.png ...]   — проверить, положить в skins/ и обновить skins.json
#   python add-skin.py --list                   — что сейчас в каталоге
#   python add-skin.py --remove имя             — убрать скин
# Ничего не публикует сам: у друзей скины появятся после git commit и git push.
import json, os, re, shutil, sys
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(ROOT, 'skins')


def check(path):
    name = os.path.splitext(os.path.basename(path))[0]
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,23}', name):
        return 'имя: только латиница, цифры, _ и -, до 23 символов'
    if name.startswith('x_'):
        return 'имена на x_ заняты самой игрой'
    if os.path.getsize(path) > 10 * 1024 * 1024:
        return 'больше 10 МБ'
    try:
        with Image.open(path) as im:
            if im.format != 'PNG':
                return 'это не PNG'
            w, h = im.size
            frames = getattr(im, 'n_frames', 1)
            if w != h * 2 or w % 8 or w > 2048:
                return f'размер {w}x{h}, а нужно вдвое шире, чем выше (256x128, 512x256)'
            if frames > 150:
                return f'кадров {frames}, клиент показывает не больше 150'
            for i in range(frames):
                im.seek(i)
                im.load()
    except Exception as e:
        return f'файл не читается: {e}'
    print(f'  {name}: {w}x{h}, кадров {frames}, {os.path.getsize(path) // 1024} КБ')
    return None


def save():
    names = sorted(f[:-4] for f in os.listdir(DIR) if f.endswith('.png'))
    with open(os.path.join(DIR, 'skins.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(names, f, indent=1)
    print(f'В каталоге скинов: {len(names)}')


def main():
    args = sys.argv[1:]
    os.makedirs(DIR, exist_ok=True)
    if not args or args == ['--list']:
        print('\n'.join(sorted(f[:-4] for f in os.listdir(DIR) if f.endswith('.png'))) or 'Каталог пуст')
        return
    if args[0] == '--remove':
        for name in args[1:]:
            os.remove(os.path.join(DIR, os.path.basename(name) + '.png'))
        return save()
    bad = False
    for path in args:
        error = check(path)
        if error:
            bad = True
            print(f'  {os.path.basename(path)}: НЕ ДОБАВЛЕН, {error}')
        else:
            shutil.copy2(path, os.path.join(DIR, os.path.basename(path)))
    save()
    sys.exit(1 if bad else 0)


main()
