from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

from assistant import SmartPDFAssistant


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Smart PDF Assistant (mid-level mini project)")
    parser.add_argument(
        "--pdfs",
        nargs="+",
        required=True,
        help="Path(s) to one or more PDF files",
    )
    parser.add_argument(
        "--history-file",
        default="chat_history.txt",
        help="Where /save should store chat history",
    )
    parser.add_argument(
        "--fx-delay-ms",
        type=float,
        default=1.0,
        help="Per-frame delay for small terminal animation in milliseconds",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    assistant = SmartPDFAssistant()
    fx_delay_s = max(0.0, args.fx_delay_ms / 1000.0)

    thinking("Loading PDFs and building search index", seconds=0.7, step_delay=fx_delay_s)
    assistant.load_pdfs(args.pdfs)
    typewrite(f"Ready. Indexed {len(assistant.chunks)} chunks.\n", delay=fx_delay_s)
    print("Commands: /summary, /keywords, /save, /help, /exit\n")

    history: list[str] = []
    history_path = Path(args.history_file)

    while True:
        query = input("You: ").strip()
        if not query:
            continue

        if query in {"/exit", "exit", "bye"}:
            print("Bot: Bye.")
            break

        if query == "/help":
            thinking("Thinking", seconds=0.4, step_delay=fx_delay_s)
            typewrite("Bot: Use normal questions, or /summary, /keywords, /save, /exit", delay=fx_delay_s)
            continue

        if query == "/summary":
            thinking("Summarizing document", seconds=0.6, step_delay=fx_delay_s)
            summary_result = assistant.summary()
            location_text = "; ".join(summary_result.locations)
            response = (
                f"{summary_result.text}\n"
                f"[location: {location_text}]"
            )
            typewrite(f"Bot (summary): {response}\n", delay=fx_delay_s)
            history.append(f"You: {query}\nBot: {response}\n")
            continue

        if query == "/keywords":
            thinking("Extracting keywords", seconds=0.5, step_delay=fx_delay_s)
            words = assistant.keywords()
            response = ", ".join(words)
            typewrite(f"Bot (keywords): {response}\n", delay=fx_delay_s)
            history.append(f"You: {query}\nBot: {response}\n")
            continue

        if query == "/save":
            save_history(history_path, history)
            typewrite(f"Bot: Saved history to {history_path.resolve()}\n", delay=fx_delay_s)
            continue

        thinking("Searching best answer", seconds=0.7, step_delay=fx_delay_s)
        result = assistant.ask(query)
        response = (
            f"{result.answer}\n"
            f"[confidence: {result.confidence:.2f} | source_chunk: {result.source_index} | "
            f"file: {result.file_name} | page: {result.page_number} | "
            f"words: {result.word_start}-{result.word_end}]"
        )
        typewrite(f"Bot: {response}\n", delay=fx_delay_s)
        history.append(f"You: {query}\nBot: {response}\n")

    return 0


def save_history(path: Path, history: list[str]) -> None:
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    body = "\n".join(history) if history else "(No chat yet)"
    content = f"Smart PDF Assistant chat export\nGenerated: {stamp}\n\n{body}\n"
    path.write_text(content, encoding="utf-8")


def thinking(label: str, seconds: float, step_delay: float) -> None:
    # Keep a minimum delay so humans can see animation.
    frame_delay = max(0.02, step_delay)
    frames = ["|", "/", "-", "\\"]
    total_steps = max(1, int(seconds / frame_delay))
    for i in range(total_steps):
        frame = frames[i % len(frames)]
        sys.stdout.write(f"\r\033[36m{frame}\033[0m {label}...")
        sys.stdout.flush()
        time.sleep(frame_delay)
    sys.stdout.write(f"\r\033[32mOK\033[0m {label}.{' ' * 8}\n")
    sys.stdout.flush()


def typewrite(text: str, delay: float) -> None:
    # 1ms is very fast; keep a tiny visible minimum for terminal effect.
    char_delay = max(0.001, delay)
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(char_delay)


if __name__ == "__main__":
    raise SystemExit(main())
