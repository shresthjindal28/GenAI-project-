from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import faiss
import fitz  # PyMuPDF
import numpy as np
from sentence_transformers import SentenceTransformer


@dataclass
class AnswerResult:
    answer: str
    confidence: float
    source_index: int
    file_name: str
    page_number: int
    word_start: int
    word_end: int


@dataclass
class SummaryResult:
    text: str
    locations: list[str]


@dataclass
class ChunkRecord:
    text: str
    file_name: str
    page_number: int
    word_start: int
    word_end: int


class SmartPDFAssistant:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        self.model = SentenceTransformer(model_name)
        self.chunks: list[ChunkRecord] = []
        self.embeddings: np.ndarray | None = None
        self.index: faiss.Index | None = None

    def load_pdfs(self, pdf_paths: Iterable[str]) -> None:
        chunk_records: list[ChunkRecord] = []
        for pdf_path in pdf_paths:
            path = Path(pdf_path)
            if not path.exists():
                raise FileNotFoundError(f"PDF not found: {pdf_path}")
            chunk_records.extend(self._extract_chunks_from_pdf(path))

        self.chunks = chunk_records
        if not self.chunks:
            raise ValueError("No chunks generated from document text.")

        vectors = self.model.encode([chunk.text for chunk in self.chunks], convert_to_numpy=True).astype("float32")
        faiss.normalize_L2(vectors)
        self.embeddings = vectors
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def ask(self, query: str) -> AnswerResult:
        if self.index is None or self.embeddings is None or not self.chunks:
            raise RuntimeError("Assistant is not initialized. Load PDFs first.")

        qvec = self.model.encode([query], convert_to_numpy=True).astype("float32")
        faiss.normalize_L2(qvec)
        scores, indices = self.index.search(qvec, 1)

        best_score = float(scores[0][0])
        best_idx = int(indices[0][0])
        confidence = max(0.0, min(1.0, (best_score + 1.0) / 2.0))
        best_chunk = self.chunks[best_idx]

        return AnswerResult(
            answer=best_chunk.text.strip(),
            confidence=confidence,
            source_index=best_idx + 1,
            file_name=best_chunk.file_name,
            page_number=best_chunk.page_number,
            word_start=best_chunk.word_start,
            word_end=best_chunk.word_end,
        )

    def summary(self, max_sentences: int = 4, from_chunks: int = 4) -> SummaryResult:
        if not self.chunks:
            raise RuntimeError("Assistant is not initialized. Load PDFs first.")

        selected_chunks = self.chunks[: max(1, min(from_chunks, len(self.chunks)))]
        joined = " ".join(chunk.text for chunk in selected_chunks)
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", joined) if s.strip()]
        summary_text = " ".join(sentences[:max_sentences]) if sentences else selected_chunks[0].text
        locations = [
            f"chunk={idx + 1} file={chunk.file_name} page={chunk.page_number} words={chunk.word_start}-{chunk.word_end}"
            for idx, chunk in enumerate(selected_chunks)
        ]
        return SummaryResult(text=summary_text, locations=locations)

    def keywords(self, top_n: int = 12) -> list[str]:
        if not self.chunks:
            raise RuntimeError("Assistant is not initialized. Load PDFs first.")

        text = " ".join(chunk.text for chunk in self.chunks).lower()
        tokens = re.findall(r"[a-zA-Z]{3,}", text)
        filtered = [t for t in tokens if t not in STOPWORDS]
        common = Counter(filtered).most_common(top_n)
        return [word for word, _ in common]

    def _extract_chunks_from_pdf(self, pdf_path: Path) -> list[ChunkRecord]:
        chunks: list[ChunkRecord] = []
        doc = fitz.open(pdf_path)
        try:
            for page_idx, page in enumerate(doc, start=1):
                page_text = page.get_text("text")
                chunks.extend(self._chunk_page_text(pdf_path.name, page_idx, page_text))
        finally:
            doc.close()
        return chunks

    @staticmethod
    def _chunk_page_text(
        file_name: str,
        page_number: int,
        text: str,
        chunk_size_words: int = 110,
        overlap_words: int = 25,
    ) -> list[ChunkRecord]:
        clean = re.sub(r"\s+", " ", text).strip()
        if not clean:
            return []

        words = clean.split()
        if not words:
            return []

        chunks: list[ChunkRecord] = []
        start = 0
        while start < len(words):
            end = min(start + chunk_size_words, len(words))
            chunk_text = " ".join(words[start:end])
            chunks.append(
                ChunkRecord(
                    text=chunk_text,
                    file_name=file_name,
                    page_number=page_number,
                    word_start=start + 1,
                    word_end=end,
                )
            )
            if end == len(words):
                break
            start = max(0, end - overlap_words)
        return chunks


STOPWORDS = {
    "the",
    "and",
    "for",
    "that",
    "with",
    "this",
    "from",
    "are",
    "was",
    "were",
    "has",
    "have",
    "had",
    "into",
    "their",
    "there",
    "which",
    "will",
    "would",
    "about",
    "after",
    "before",
    "when",
    "where",
    "while",
    "because",
    "also",
    "been",
    "being",
    "than",
    "them",
    "they",
    "you",
    "your",
    "our",
    "out",
    "not",
    "can",
    "all",
    "any",
    "each",
    "use",
    "used",
    "using",
}
