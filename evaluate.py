"""Deterministic synthetic pair challenge, separate from the five-photo demo."""
import json
from samples import encode, pack
from vision import compare, decode, features


def evaluate():
    results = []
    for seed in range(300, 320):
        original = pack(seed)
        anchor = features(decode(encode(original)))
        for group, image, quality, truth in [
            ("jpeg", original, 38, True),
            ("resize", original.resize((264,297)), 66, True),
            ("crop", original.crop((44,30,429,485)), 70, True),
            ("variant", pack(seed, True), 85, False),
            ("label_only", pack(seed, label_only=True), 85, False),
            ("different", pack(seed+1), 85, False),
            ("same_template", pack(seed+3), 85, False),
        ]:
            r = compare(anchor, features(decode(encode(image, quality))))
            results.append((group, truth, r["distance"] <= 8,
                            r["kind"] in ["Same preview","Likely copy"], r["kind"]))
    report = {}
    for idx, label in [(2,"hash"),(3,"aligned")]:
        report[label] = {g:sum(r[idx] for r in results if r[0] == g)
                         for g in sorted(set(r[0] for r in results))}
        report[label]["true_flags"] = sum(r[idx] and r[1] for r in results)
        report[label]["false_flags"] = sum(r[idx] and not r[1] for r in results)
    report["extra_reviews"] = sum(r[4] in ["Variant check","Low detail"] for r in results)
    return report


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
