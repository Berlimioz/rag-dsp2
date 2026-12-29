import voyageai

from rag_dsp2.core.config import Settings


class EmbeddingError(Exception):
    pass


def voyageai_client():
    return voyageai.Client()


def embed_documents(
    texts: list[str], settings: Settings, input_type: str | None = "document"
) -> list[list[float]]:
    documents_embeddings = (
        voyageai_client()
        .embed(texts, model=settings.voyage_embedding_model, input_type=input_type)
        .embeddings
    )
    if len(documents_embeddings) == len(texts):
        return documents_embeddings
    else:
        raise EmbeddingError("Invalid embeddings length")


def query_embedding(query: str, settings: Settings) -> list[float]:
    result = voyageai_client().embed(
        query, model=settings.voyage_embedding_model, input_type="query"
    )
    return result.embeddings[0]
