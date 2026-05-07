import subprocess
import sys


commands = [
    [sys.executable, "scripts/build_chunks_only.py"],
    [sys.executable, "scripts/eval_rag.py"],
    [sys.executable, "scripts/eval_intent.py"],
    [sys.executable, "scripts/eval_chat_smoke.py"],
]


def main():
    for cmd in commands:
        print("=" * 80)
        print("Running:", " ".join(cmd))
        print("=" * 80)

        result = subprocess.run(cmd)

        if result.returncode != 0:
            raise SystemExit(result.returncode)

    print("=" * 80)
    print("All eval scripts finished.")
    print("=" * 80)


if __name__ == "__main__":
    main()
