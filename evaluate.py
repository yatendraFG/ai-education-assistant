# evaluate.py (root me)
from rag.chains import build_rag_chain
from eval_questions import EVAL_QUESTIONS

# evaluate.py me ye function add karo
import re

def normalize(text):
    """Lowercase + hyphens/spaces hatao (back-propagation → backpropagation)"""
    return re.sub(r"[\s\-_]", "", text.lower())

# Check karo:
def keyword_match(keyword, answer):
    return normalize(keyword) in normalize(answer)

chain = build_rag_chain()

passed = 0
failed = 0
failures = []

for q, keywords, should_answer in EVAL_QUESTIONS:
    try:
        answer = chain.invoke(q).lower()
    except Exception as e:
        print(f"❌ ERROR: {q} → {e}")
        failed += 1
        continue

    says_idk = "i don't have" in answer or "i don't know" in answer

    if should_answer:
        # Should answer + have keywords
        keywords_hit = sum(1 for kw in keywords if keyword_match(kw, answer))

        ok = not says_idk and keywords_hit >= 1
    else:
        # Should say IDK
        ok = says_idk

    status = "✅" if ok else "❌"
    print(f"{status} [{q[:50]:50}] {'ANSWER' if should_answer else 'IDK'}")

    if ok:
        passed += 1
    else:
        failed += 1
        failures.append((q, answer[:200]))

print(f"\n{'='*60}")
print(f"📊 Score: {passed}/{passed+failed} ({passed*100//(passed+failed)}%)")
print(f"{'='*60}")

if failures:
    print("\n❌ Failed cases:")
    for q, a in failures:
        print(f"\nQ: {q}\nA: {a}...")