"""Small deterministic retrieval evaluation against the fictional sample."""
from pathlib import Path
from core import parse_document, retrieve, extractive_answer

data = (Path(__file__).parent / "sample" / "campus_handbook.txt").read_bytes()
chunks = parse_document(data, "campus_handbook.txt", size=55, overlap=10)
cases = [
    ("When does the centre open on Saturdays?", "10 AM"),
    ("How long can students reserve a study room?", "two hours"),
    ("How long is a tutoring session?", "45 minutes"),
    ("What ID is required to borrow laptops?", "student ID"),
    ("Is the centre open on Sundays?", "closed on Sundays"),
]
hits = 0
for question, expected in cases:
    ranked = retrieve(question, chunks, k=3)
    answer = extractive_answer(question, ranked)
    hit = any(expected.lower() in c.text.lower() for c, _ in ranked)
    hits += hit
    print(f"{'PASS' if hit else 'FAIL'} | {question}")
    print(f"  {answer.replace(chr(10), ' ')}")
print(f"Retrieval hit@3: {hits}/{len(cases)}")
