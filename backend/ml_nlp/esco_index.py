"""Dual-backend ESCO vector index: native pgvector on PostgreSQL, NumPy cosine on SQLite."""

import hashlib
import logging
from typing import Any, Optional

import numpy as np
from sqlalchemy.orm import Session

from backend.db.database import IS_POSTGRES
from backend.db.models import ESCOSkill

logger = logging.getLogger(__name__)

_EMBEDDING_DIM = 384
_ST_MODEL: Any = None
_ST_LOAD_ATTEMPTED = False


def _get_sentence_transformer() -> Any:
    global _ST_MODEL, _ST_LOAD_ATTEMPTED
    if _ST_LOAD_ATTEMPTED:
        return _ST_MODEL
    _ST_LOAD_ATTEMPTED = True
    try:
        from sentence_transformers import SentenceTransformer

        _ST_MODEL = SentenceTransformer("all-MiniLM-L6-v2")
    except Exception as exc:
        logger.warning("SentenceTransformer unavailable (%s); using deterministic projection.", exc)
        _ST_MODEL = None
    return _ST_MODEL


def _deterministic_embedding(text: str, dim: int = _EMBEDDING_DIM) -> list[float]:
    """Deterministic normalized 384-d character n-gram projection fallback."""
    vec = np.zeros(dim, dtype=np.float32)
    cleaned = text.lower().strip()
    if not cleaned:
        return vec.tolist()
    tokens = cleaned.split() + [cleaned[i : i + 3] for i in range(max(1, len(cleaned) - 2))]
    for tok in tokens:
        digest = hashlib.sha256(tok.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:2], "little") % dim
        sign = 1.0 if (digest[2] % 2 == 0) else -1.0
        vec[idx] += sign
    norm = float(np.linalg.norm(vec))
    if norm > 0:
        vec /= norm
    return vec.tolist()


def get_embedding(text: str) -> list[float]:
    """Encode text into a 384-d normalized embedding."""
    model = _get_sentence_transformer()
    if model is not None:
        emb = model.encode(text, normalize_embeddings=True)
        return emb.tolist()
    return _deterministic_embedding(text)


class ESCOVectorIndex:
    """Semantic search over ESCO skills supporting pgvector and in-memory NumPy."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self._skills_cache: list[ESCOSkill] = []
        self._matrix_cache: Optional[np.ndarray] = None

    def sync_embeddings(self) -> int:
        """Compute and persist embeddings for any ESCO skills missing them."""
        skills = self.db.query(ESCOSkill).all()
        updated = 0
        for skill in skills:
            if not skill.embedding:
                text = f"{skill.preferred_label}. {' '.join(skill.alt_labels or [])}. {skill.description or ''}"
                skill.embedding = get_embedding(text)
                updated += 1
        if updated:
            self.db.commit()
        self._skills_cache = skills
        self._matrix_cache = None
        return updated

    def _ensure_in_memory_index(self) -> None:
        if self._matrix_cache is not None:
            return
        if not self._skills_cache:
            self._skills_cache = self.db.query(ESCOSkill).all()
        vecs = []
        for s in self._skills_cache:
            if s.embedding:
                vecs.append(np.array(s.embedding, dtype=np.float32))
            else:
                vecs.append(np.array(_deterministic_embedding(s.preferred_label), dtype=np.float32))
        self._matrix_cache = np.vstack(vecs) if vecs else np.zeros((0, _EMBEDDING_DIM), dtype=np.float32)

    def search(self, query_text: str, top_k: int = 5, min_score: float = 0.25) -> list[dict[str, Any]]:
        """Return top-k ESCO skills by cosine similarity."""
        query_vec = np.array(get_embedding(query_text), dtype=np.float32)

        if IS_POSTGRES:
            try:
                rows = (
                    self.db.query(
                        ESCOSkill,
                        (1 - ESCOSkill.embedding.cosine_distance(query_vec.tolist())).label("score"),
                    )
                    .order_by(ESCOSkill.embedding.cosine_distance(query_vec.tolist()))
                    .limit(top_k)
                    .all()
                )
                return [
                    {
                        "concept_uri": s.concept_uri,
                        "preferred_label": s.preferred_label,
                        "skill_type": s.skill_type,
                        "score": round(float(score), 4),
                    }
                    for s, score in rows
                    if float(score) >= min_score
                ]
            except Exception as exc:
                logger.warning("pgvector query failed (%s); falling back to NumPy.", exc)

        self._ensure_in_memory_index()
        if self._matrix_cache is None or len(self._skills_cache) == 0:
            return []

        norms = np.linalg.norm(self._matrix_cache, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        normed = self._matrix_cache / norms
        q_norm = np.linalg.norm(query_vec) or 1.0
        scores = normed @ (query_vec / q_norm)

        top_indices = np.argsort(scores)[::-1][:top_k]
        results = []
        for idx in top_indices:
            score = float(scores[idx])
            if score >= min_score:
                s = self._skills_cache[int(idx)]
                results.append(
                    {
                        "concept_uri": s.concept_uri,
                        "preferred_label": s.preferred_label,
                        "skill_type": s.skill_type,
                        "score": round(score, 4),
                    }
                )
        return results
