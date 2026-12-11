import re
from collections import Counter
from .rules import DELETE, DELETE_SENTENCE, REPLACE, DETECT

F = re.IGNORECASE


def _tidy(text: str) -> str:
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r",\s*,", ",", text)
    text = re.sub(r"^\s*[,;]\s*", "", text, flags=re.M)
    text = re.sub(r"(?<=[.!?])\s*,", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    # viết hoa đầu câu / đầu dòng
    def cap(m):
        return m.group(1) + m.group(2).upper()
    text = re.sub(r"(^|[.!?]\s+|\n)([^\W\d_])", cap, text, flags=re.U)
    return text.strip()


def humanize(text: str, register: str = "chung") -> str:
    for p in DELETE_SENTENCE:
        text = re.sub(r"\s*" + p, "", text, flags=F)
    for p in DELETE:
        text = re.sub(p + r"\s*", "", text, flags=F)
    for p, r in REPLACE:
        text = re.sub(p, r, text, flags=F)
    if register == "hoc-thuat":
        text = re.sub(r"\s*;\s*", ", ", text)
        text = re.sub(r'"([^"\n]+)"', "\u201c\\1\u201d", text)
        text = re.sub(r"\bbạn\b", "người đọc", text, flags=F)
    return _tidy(text)


def analyze(text: str) -> dict:
    words = max(len(text.split()), 1)
    hits = Counter()
    for p, label in DETECT:
        n = len(re.findall(p, text, flags=F))
        if n:
            hits[label] += n
    for p in DELETE + DELETE_SENTENCE:
        n = len(re.findall(p, text, flags=F))
        if n:
            hits["cụm sáo/câu đệm: " + p[:30]] += n
    sents = [s for s in re.split(r"[.!?\n]+", text) if s.strip()]
    lens = [len(s.split()) for s in sents]
    uniform = False
    if len(lens) >= 5:
        mean = sum(lens) / len(lens)
        var = sum((l - mean) ** 2 for l in lens) / len(lens)
        uniform = var ** 0.5 < 4  # câu dài đều đều → nhịp máy
        if uniform:
            hits["nhịp câu đều (độ lệch < 4 từ)"] += 1
    total = sum(hits.values())
    density = total / words * 100
    score = min(100, round(density * 3))
    return {"words": words, "score": score, "hits": dict(hits.most_common())}
