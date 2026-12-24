"""Index the handbook: python -m app.scripts.init_vector_store"""
from app.services.document_loader import load_and_split_pdf
from app.services.vector_store import VectorStore


def main() -> int:
    """Return the number of indexed chunks. Raises FileNotFoundError without the PDF."""
    chunks = load_and_split_pdf()
    VectorStore().replace_documents(chunks)
    return len(chunks)


if __name__ == "__main__":
    print(f"Indexed {main()} chunks")
