from chain import ask_question


def main():

    print("=" * 50)
    print("        RAG DOCUMENT CHATBOT")
    print("=" * 50)

    print("Ask questions about your documents.")
    print("Type 'exit' to quit.\n")

    while True:

        question = input("You: ").strip()

        if question.lower() == "exit":
            print("\nGoodbye! 👋")
            break

        if not question:
            print("Please enter a question.\n")
            continue

        try:
            answer, documents = ask_question(question)

            print("\nBot:")
            print(answer)

            # Display unique sources
            sources = set()

            for document in documents:
                source = document.metadata.get("source")

                if source:
                    sources.add(source.split("\\")[-1])

            if sources:
                print("\nSources:")

                for source in sources:
                    print(f"- {source}")

            print("\n" + "-" * 50)

        except Exception as error:
            print(f"\nError: {error}\n")


if __name__ == "__main__":
    main()