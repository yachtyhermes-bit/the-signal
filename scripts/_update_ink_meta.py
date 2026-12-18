import json

updates = {
    'articles/posts/sofi-deposit-moat-bank-charter-2026.json': {
        'alt': ('Ink-and-watercolour illustration of a stone bank branch at night, its lit banking '
                'hall open to the street with a teller counter and ATM, a customer at the counter '
                'and a delivery van parked outside'),
        'caption': ('Member deposits fund the loan book. Illustration: The Signal / AI-generated.'),
    },
    'articles/posts/pstg-all-flash-storage-moat-2026.json': {
        'alt': ('Ink-and-watercolour illustration of a data hall at night, an open storage chassis '
                'with rows of flash modules and one sled half out, a technician with a tablet '
                'beside it and racks receding behind'),
        'caption': ('Everpure\'s DirectFlash modules carry no per-drive controller or on-board '
                    'memory. Illustration: The Signal / AI-generated.'),
    },
}

for path, fields in updates.items():
    d = json.load(open(path))
    img = d.setdefault('image', {})
    img.update(fields)
    json.dump(d, open(path, 'w'), indent=2, ensure_ascii=False)
    print('updated', path)
