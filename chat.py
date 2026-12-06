# chat.py (root me)
from rag.chains import build_rag_chain


def main():
    print("=" * 60)
    print("🎓 AI Education Assistant — Interactive Mode")
    print("=" * 60)
    print("Apna sawaal poochho. Band karne ke liye 'quit' likho.\n")

    chain = build_rag_chain()
    print("✅ RAG chain ready!\n")

    while True:
        try:
            question = input("🧑 Tum: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Bye!")
            break

        if not question:
            continue

        if question.lower() in ("quit", "exit", "q"):
            print("👋 Bye!")
            break

        print("\n🤖 Assistant: ", end="", flush=True)
        try:
            answer = chain.invoke(question)
            print(answer)
        except Exception as e:
            print(f"❌ Error: {e}")
        print()


if __name__ == "__main__":
    main()