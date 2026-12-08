import json
from src.text import job_to_text

_model = None

def embed(texts):
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        
        _model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    return _model.encode(texts)
        
if __name__ == "__main__":
    data = json.load(open("data/processed/jobs_extracted.json", "r", encoding="utf-8"))
    text = job_to_text(data[0])
    embeddings = embed([text])
    print(f"Embedding for job '{text}': {len(embeddings[0])}")