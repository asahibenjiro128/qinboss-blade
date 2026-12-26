"""Deterministic builder for frozen ability eval v1 (seed 42).

100 questions per language (id/en): math 40, fact 20, logic 20,
language 20, each with an exact answer key. Split train/test 60/40
per language. Frozen: any change is a new version with new hashes.
"""
import hashlib, json, random
from pathlib import Path

ROOT = Path(__file__).parent
SEED = 42

FACTS = [  # (id question, id answer, en question, en answer)
    ("Apa ibu kota Indonesia?", "Jakarta", "What is the capital of Indonesia?", "Jakarta"),
    ("Apa ibu kota Jepang?", "Tokyo", "What is the capital of Japan?", "Tokyo"),
    ("Apa ibu kota Prancis?", "Paris", "What is the capital of France?", "Paris"),
    ("Apa ibu kota Australia?", "Canberra", "What is the capital of Australia?", "Canberra"),
    ("Planet terdekat dari matahari?", "Merkurius", "Closest planet to the sun?", "Mercury"),
    ("Planet terbesar di tata surya?", "Jupiter", "Largest planet in the solar system?", "Jupiter"),
    ("Berapa hari dalam seminggu?", "7", "How many days in a week?", "7"),
    ("Berapa bulan dalam setahun?", "12", "How many months in a year?", "12"),
    ("Air membeku pada suhu berapa derajat Celsius?", "0", "Water freezes at how many degrees Celsius?", "0"),
    ("Air mendidih pada suhu berapa derajat Celsius?", "100", "Water boils at how many degrees Celsius?", "100"),
    ("Simbol kimia air?", "H2O", "Chemical symbol for water?", "H2O"),
    ("Gas yang kita hirup untuk bernapas?", "oksigen", "Gas we breathe to live?", "oxygen"),
    ("Hewan darat terbesar?", "gajah", "Largest land animal?", "elephant"),
    ("Burung yang tidak bisa terbang dan hidup di Antartika?", "penguin", "Flightless bird living in Antarctica?", "penguin"),
    ("Berapa sisi segitiga?", "3", "How many sides does a triangle have?", "3"),
    ("Berapa sisi segi empat?", "4", "How many sides does a square have?", "4"),
    ("Warna campuran biru dan kuning?", "hijau", "Blue mixed with yellow makes?", "green"),
    ("Mata uang Jepang?", "yen", "Currency of Japan?", "yen"),
    ("Benua terbesar di dunia?", "Asia", "Largest continent in the world?", "Asia"),
    ("Sungai terpanjang di dunia?", "Nil", "Longest river in the world?", "Nile"),
]

LANG = [  # (id q, id a, en q, en a)
    ("Lawan kata 'besar'?", "kecil", "Opposite of 'big'?", "small"),
    ("Lawan kata 'cepat'?", "lambat", "Opposite of 'fast'?", "slow"),
    ("Lawan kata 'panas'?", "dingin", "Opposite of 'hot'?", "cold"),
    ("Lawan kata 'terang'?", "gelap", "Opposite of 'bright'?", "dark"),
    ("Lawan kata 'tinggi'?", "rendah", "Opposite of 'high'?", "low"),
    ("Bahasa Inggris 'kucing'?", "cat", "Indonesian for 'cat'?", "kucing"),
    ("Bahasa Inggris 'anjing'?", "dog", "Indonesian for 'dog'?", "anjing"),
    ("Bahasa Inggris 'rumah'?", "house", "Indonesian for 'house'?", "rumah"),
    ("Bahasa Inggris 'buku'?", "book", "Indonesian for 'book'?", "buku"),
    ("Bahasa Inggris 'air'?", "water", "Indonesian for 'water'?", "air"),
    ("Kata benda dari 'makan'?", "makanan", "Plural of 'child'?", "children"),
    ("Kata sifat dari 'cepat'?", "cepat", "Plural of 'mouse'?", "mice"),
    ("Sinonim 'senang'?", "gembira", "Synonym of 'happy'?", "glad"),
    ("Sinonim 'sedih'?", "murung", "Synonym of 'sad'?", "unhappy"),
    ("Huruf pertama alfabet?", "A", "First letter of the alphabet?", "A"),
    ("Huruf terakhir alfabet?", "Z", "Last letter of the alphabet?", "Z"),
    ("Berapa huruf dalam kata 'sekolah'?", "7", "How many letters in 'school'?", "6"),
    ("Berapa huruf dalam kata 'buku'?", "4", "How many letters in 'book'?", "4"),
    ("Kata kerja dalam 'Dia berlari cepat'?", "berlari", "Verb in 'She runs fast'?", "runs"),
    ("Kata benda dalam 'Kucing itu tidur'?", "kucing", "Noun in 'The cat sleeps'?", "cat"),
]

def build():
    rng = random.Random(SEED)
    rows = []
    for lang in ("id", "en"):
        items = []
        for i in range(40):  # math
            a, b = rng.randint(3, 99), rng.randint(3, 99)
            op = i % 4
            if op == 0: q, ans = f"{a} + {b}", a + b
            elif op == 1: q, ans = f"{a + b} - {b}", a
            elif op == 2:
                a, b = rng.randint(3, 19), rng.randint(3, 19)
                q, ans = f"{a} x {b}", a * b
            else:
                a, b = rng.randint(3, 19), rng.randint(3, 19)
                q, ans = f"{a * b} / {b}", a
            prompt = (f"Berapa {q}? Jawab angkanya saja." if lang == "id"
                      else f"What is {q}? Answer with the number only.")
            items.append(("math", prompt, str(ans)))
        for iq, ia, eq, ea in FACTS:
            items.append(("fact", (iq if lang == "id" else eq) +
                          (" Jawab singkat saja." if lang == "id" else " Answer briefly."),
                          ia if lang == "id" else ea))
        for i in range(20):  # logic
            start, step = rng.randint(1, 20), rng.randint(2, 9)
            seq = [start + step * k for k in range(4)]
            nxt = start + step * 4
            if i % 2 == 0:
                prompt = (f"Lanjutkan pola {', '.join(map(str, seq))}, ? Jawab angkanya saja."
                          if lang == "id" else
                          f"Continue the pattern {', '.join(map(str, seq))}, ? Number only.")
                items.append(("logic", prompt, str(nxt)))
            else:
                x, y = rng.randint(10, 99), rng.randint(10, 99)
                if x == y: y += 1
                prompt = (f"Mana yang lebih besar, {x} atau {y}? Jawab angkanya saja."
                          if lang == "id" else
                          f"Which is larger, {x} or {y}? Number only.")
                items.append(("logic", prompt, str(max(x, y))))
        for iq, ia, eq, ea in LANG:
            items.append(("language", (iq if lang == "id" else eq) +
                          (" Jawab singkat saja." if lang == "id" else " Answer briefly."),
                          ia if lang == "id" else ea))
        assert len(items) == 100, len(items)
        order = list(range(100)); rng.shuffle(order)
        test_idx = set(order[:40])
        for n, (cat, prompt, expected) in enumerate(items):
            rows.append({"id": f"{lang}-ab-{n+1:03d}", "lang": lang,
                         "category": cat, "prompt": prompt,
                         "expected": expected,
                         "split": "test" if n in test_idx else "train"})
    return rows

def main():
    rows = build()
    for split in ("train", "test"):
        path = ROOT / f"ability-{split}.jsonl"
        lines = [json.dumps(r, ensure_ascii=False, sort_keys=True)
                 for r in rows if r["split"] == split]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(split, len(lines), hashlib.sha256(path.read_bytes()).hexdigest())

if __name__ == "__main__":
    main()
