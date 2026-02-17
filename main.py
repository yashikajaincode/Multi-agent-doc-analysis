import sys
import time
import argparse

from core.logger import get_logger, setup_logging
from agents.manager import ManagerAgent
from agents.specialist import SpecialistAgent

setup_logging()
logger = get_logger(__name__)

# Entry point. Wires together the Manager and Specialist agents and prints the result.
# Usage: python main.py "your question"  or  python main.py  for interactive mode.


def run(question: str):
    manager = ManagerAgent()
    specialist = SpecialistAgent()

    try:
        start = time.monotonic()
        context = manager.decide_and_retrieve(question)
        result = specialist.synthesize(context)
        elapsed = (time.monotonic() - start) * 1000

        print(f"\nQ: {question}\n")
        print(result.answer)
        print(f"\nSources: {', '.join(result.documents_used)}")
        print(f"Time: {elapsed:.0f}ms | tokens in: {result.prompt_tokens} out: {result.completion_tokens}\n")

    except ConnectionError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        manager.close()


def main():
    parser = argparse.ArgumentParser(description="Multi-Agent Document Analysis System")
    parser.add_argument("question", nargs="?", help="Question to ask. Leave empty for interactive mode.")
    args = parser.parse_args()

    if args.question:
        run(args.question.strip())
    else:
        print("Ask anything about this project. Type 'quit' to exit.\n")
        while True:
            try:
                q = input("Question: ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if not q:
                continue
            if q.lower() in ("quit", "exit", "q"):
                break
            run(q)


if __name__ == "__main__":
    main()
