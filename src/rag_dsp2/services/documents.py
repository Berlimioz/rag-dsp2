from rag_dsp2.schemas.document import DocumentIn, DocumentOut


def in_to_out_document(document: DocumentIn) -> DocumentOut:
    return DocumentOut(
                        id=123,  # temporaire
                        title=document.title,
                        reference=document.reference,
                    )
