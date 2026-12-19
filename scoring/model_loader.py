import threading

_embed_lock = threading.Lock()
_nli_lock = threading.Lock()
_embedding_model = None
_nli_pipeline = None


def get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        with _embed_lock:
            if _embedding_model is None:
                from sentence_transformers import SentenceTransformer

                _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedding_model


def get_nli_pipeline():
    global _nli_pipeline
    if _nli_pipeline is None:
        with _nli_lock:
            if _nli_pipeline is None:
                from transformers import pipeline

                _nli_pipeline = pipeline(
                    "text-classification",
                    model="typeform/distilbert-base-uncased-mnli",
                )
    return _nli_pipeline
