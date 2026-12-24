"""Handbook loading and splitting"""
import logging
from dataclasses import dataclass, field
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from ..core.config import settings

logger = logging.getLogger(__name__)


@dataclass
class Chunk:
    text: str
    metadata: dict = field(default_factory=dict)


def load_and_split_pdf(pdf_path: str | None = None) -> list[Chunk]:
    """Split each page of the PDF into chunks, keeping its page number."""
    path = Path(pdf_path or settings.PDF_PATH)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""],
    )
    pages = PdfReader(path).pages
    chunks = [
        Chunk(text, {"page_number": number, "source": "PDF"})
        for number, page in enumerate(pages, start=1)
        for text in splitter.split_text(page.extract_text())
    ]
    logger.info("%s pages split into %s chunks", len(pages), len(chunks))
    return chunks
