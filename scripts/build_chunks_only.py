import json
from pathlib import Path


KB_DIR = Path("data/kb")
META_PATH = Path("storage/faiss/chunks.json")


def chunk_text(text: str, chunk_size: int = 260, overlap: int = 40):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def main():
    META_PATH.parent.mkdir(parents=True, exist_ok=True)

    all_chunks = []

    files = sorted(KB_DIR.glob("*.md"))

    if not files:
        raise RuntimeError("data/kb 目录下没有 .md 文件")

    for file in files:
        text = file.read_text(encoding="utf-8")

        for idx, chunk in enumerate(chunk_text(text)):
            all_chunks.append({
                "id": len(all_chunks),
                "source": file.name,
                "chunk_id": idx,
                "text": chunk
            })

    META_PATH.write_text(
        json.dumps(all_chunks, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"Loaded files: {len(files)}")
    print(f"Total chunks: {len(all_chunks)}")
    print(f"Saved metadata to {META_PATH}")


if __name__ == "__main__":
    main()
