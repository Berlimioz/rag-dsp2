import voyageai

from rag_dsp2.core.config import Settings


class EmbeddingError(Exception):
    pass


def voyageai_client():
    return voyageai.Client()


def embed_documents(texts: list[str], settings: Settings) -> list[list[float]]:
    documents_embeddings = (
        voyageai_client()
        .embed(texts, model=settings.voyage_embedding_model, input_type="document")
        .embeddings
    )
    if len(documents_embeddings) == len(texts):
        return documents_embeddings
    else:
        raise EmbeddingError("Invalid embeddings length")
