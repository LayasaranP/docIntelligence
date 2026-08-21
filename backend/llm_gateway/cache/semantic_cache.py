from __future__ import annotations

import hashlib
import os
import time
import uuid
from dataclasses import dataclass
from typing import Any, Optional, Sequence

from google import genai
from google.genai import types
from qdrant_client import AsyncQdrantClient, models


@dataclass(frozen=True, slots=True)
class SemanticCacheConfig:
    # Google Gemini
    gemini_api_key: str
    embedding_model: str = "gemini-embedding-2"
    embedding_dimensions: int = 768

    # Qdrant
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: Optional[str] = None
    collection_name: str = "semantic_cache"
    qdrant_timeout: float = 5.0

    # Semantic matching
    similarity_threshold: float = 0.93
    search_limit: int = 1

    # TTL
    base_ttl_seconds: int = 86_400
    extended_ttl_seconds: int = 172_800
    hit_threshold: int = 3

    # Qdrant operation behavior
    upsert_wait: bool = True
    delete_wait: bool = False

    # Payload fields
    expires_at_field: str = "expires_at"
    hit_count_field: str = "hit_count"
    prompt_field: str = "prompt"
    response_field: str = "response"

    @classmethod
    def from_env(cls) -> "SemanticCacheConfig":
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY must be configured")

        return cls(
            gemini_api_key=api_key,
            embedding_model=os.getenv(
                "GEMINI_EMBEDDING_MODEL",
                "gemini-embedding-2",
            ),
            embedding_dimensions=int(
                os.getenv("GEMINI_EMBEDDING_DIMENSIONS", "768")
            ),
            qdrant_url=os.getenv(
                "QDRANT_URL",
                "http://localhost:6333",
            ),
            qdrant_api_key=os.getenv("QDRANT_API_KEY"),
            collection_name=os.getenv(
                "QDRANT_COLLECTION",
                "semantic_cache",
            ),
            qdrant_timeout=float(
                os.getenv("QDRANT_TIMEOUT", "5.0")
            ),
            similarity_threshold=float(
                os.getenv(
                    "CACHE_SIMILARITY_THRESHOLD",
                    "0.93",
                )
            ),
            search_limit=int(
                os.getenv("CACHE_SEARCH_LIMIT", "1")
            ),
            base_ttl_seconds=int(
                os.getenv("CACHE_BASE_TTL_SECONDS", "86400")
            ),
            extended_ttl_seconds=int(
                os.getenv(
                    "CACHE_EXTENDED_TTL_SECONDS",
                    "172800",
                )
            ),
            hit_threshold=int(
                os.getenv("CACHE_HIT_THRESHOLD", "3")
            ),
            upsert_wait=_env_bool(
                "CACHE_UPSERT_WAIT",
                True,
            ),
            delete_wait=_env_bool(
                "CACHE_DELETE_WAIT",
                False,
            ),
        )


@dataclass(frozen=True, slots=True)
class CacheEntry:
    point_id: str
    prompt: str
    response: Any
    hit_count: int
    expires_at: int
    similarity: float


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)

    if value is None:
        return default

    return value.strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


class SemanticCachingEngine:
    """
    Async semantic cache backed by:

        Gemini Embeddings
            +
        Qdrant

    Failure semantics:
        get()  -> None
        set()  -> False
        evict_expired() -> 0

    External-service failures never block the calling LLM pipeline.
    """

    _SEMANTIC_SIMILARITY_INSTRUCTION = (
        "Represent the following text for semantic similarity comparison. "
        "Texts with the same intent or meaning should have similar embeddings."
    )

    def __init__(
        self,
        config: SemanticCacheConfig,
        *,
        qdrant_client: Optional[AsyncQdrantClient] = None,
        gemini_client: Optional[genai.Client] = None,
    ) -> None:
        self.config = config

        self._qdrant = qdrant_client or AsyncQdrantClient(
            url=config.qdrant_url,
            api_key=config.qdrant_api_key,
            timeout=config.qdrant_timeout,
        )

        self._gemini = gemini_client or genai.Client(
            api_key=config.gemini_api_key,
        )

        import asyncio

        # Process-local protection for check-then-write.
        self._write_lock = asyncio.Lock()

        self._initialized = False

    async def initialize(self) -> None:
        """
        Explicit async initialization.

        This is intentionally separate from __init__ because Python does not
        support async constructors.
        """
        if self._initialized:
            return

        await self._initialize_storage()
        self._initialized = True

    # ------------------------------------------------------------------
    # Initialization
    # ------------------------------------------------------------------

    async def _initialize_storage(self) -> None:
        try:
            exists = await self._qdrant.collection_exists(
                collection_name=self.config.collection_name,
            )

            if not exists:
                await self._qdrant.create_collection(
                    collection_name=self.config.collection_name,
                    vectors_config=models.VectorParams(
                        size=self.config.embedding_dimensions,
                        distance=models.Distance.COSINE,
                    ),
                )

            await self._ensure_expiry_index()

        except Exception:
            # Fail fast during initialization because the schema itself
            # cannot safely be assumed to exist.
            raise

    async def _ensure_expiry_index(self) -> None:
        info = await self._qdrant.get_collection(
            collection_name=self.config.collection_name,
        )

        payload_schema = getattr(
            info,
            "payload_schema",
            {},
        ) or {}

        field_name = self.config.expires_at_field

        if field_name not in payload_schema:
            await self._qdrant.create_payload_index(
                collection_name=self.config.collection_name,
                field_name=field_name,
                field_schema=models.PayloadSchemaType.INTEGER,
                wait=True,
            )

        # Verify after creation.
        verified = await self._qdrant.get_collection(
            collection_name=self.config.collection_name,
        )

        verified_schema = getattr(
            verified,
            "payload_schema",
            {},
        ) or {}

        if field_name not in verified_schema:
            raise RuntimeError(
                f"Unable to verify Qdrant payload index "
                f"for {field_name!r}"
            )

    # ------------------------------------------------------------------
    # Embeddings
    # ------------------------------------------------------------------

    async def _embed(self, prompt: str) -> list[float]:
        """
        Async Gemini embedding call.

        gemini-embedding-2 does not use task_type=SEMANTIC_SIMILARITY;
        the semantic similarity objective is supplied as an instruction.
        """
        content = (
            f"{self._SEMANTIC_SIMILARITY_INSTRUCTION}\n\n"
            f"Text:\n{prompt}"
        )

        result = await self._gemini.aio.models.embed_content(
            model=self.config.embedding_model,
            contents=content,
            config=types.EmbedContentConfig(
                output_dimensionality=self.config.embedding_dimensions,
            ),
        )

        if not result.embeddings:
            raise RuntimeError(
                "Gemini returned no embeddings"
            )

        values = list(result.embeddings[0].values)

        if len(values) != self.config.embedding_dimensions:
            raise RuntimeError(
                "Unexpected embedding dimensionality: "
                f"expected={self.config.embedding_dimensions}, "
                f"actual={len(values)}"
            )

        return values

    # ------------------------------------------------------------------
    # Filters
    # ------------------------------------------------------------------

    def _validity_filter(self, now: int) -> models.Filter:
        return models.Filter(
            must=[
                models.FieldCondition(
                    key=self.config.expires_at_field,
                    range=models.Range(gt=now),
                )
            ]
        )

    def _expired_filter(self, now: int) -> models.Filter:
        return models.Filter(
            must=[
                models.FieldCondition(
                    key=self.config.expires_at_field,
                    range=models.Range(lt=now),
                )
            ]
        )

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    async def _find_valid_match(
        self,
        embedding: Sequence[float],
        now: int,
    ) -> Optional[models.ScoredPoint]:

        result = await self._qdrant.query_points(
            collection_name=self.config.collection_name,
            query=list(embedding),
            query_filter=self._validity_filter(now),
            limit=self.config.search_limit,
            score_threshold=self.config.similarity_threshold,
            with_payload=True,
            with_vectors=False,
        )

        points = result.points

        if not points:
            return None

        best = max(
            points,
            key=lambda point: float(point.score),
        )

        if (
            float(best.score)
            < self.config.similarity_threshold
        ):
            return None

        return best

    # ------------------------------------------------------------------
    # GET
    # ------------------------------------------------------------------

    async def get(
        self,
        prompt: str,
    ) -> Optional[Any]:

        if not prompt or not prompt.strip():
            return None

        now = int(time.time())

        # Fail-open around Gemini.
        try:
            embedding = await self._embed(prompt)
        except Exception:
            return None

        # Fail-open around Qdrant.
        try:
            match = await self._find_valid_match(
                embedding,
                now,
            )
        except Exception:
            return None

        if match is None or match.payload is None:
            return None

        payload = match.payload

        try:
            response = payload[
                self.config.response_field
            ]

            hit_count = int(
                payload.get(
                    self.config.hit_count_field,
                    0,
                )
            )

            expires_at = int(
                payload[self.config.expires_at_field]
            )

        except (KeyError, TypeError, ValueError):
            return None

        new_hit_count = hit_count + 1

        if new_hit_count >= self.config.hit_threshold:
            new_expires_at = (
                now + self.config.extended_ttl_seconds
            )
        else:
            new_expires_at = expires_at

        # Updating TTL/hit count is best-effort.
        # A failure must not turn a cache hit into a cache miss.
        try:
            await self._qdrant.set_payload(
                collection_name=self.config.collection_name,
                payload={
                    self.config.hit_count_field: new_hit_count,
                    self.config.expires_at_field: new_expires_at,
                    "last_accessed_at": now,
                },
                points=[match.id],
                wait=self.config.upsert_wait,
            )
        except Exception:
            pass

        return response

    # ------------------------------------------------------------------
    # SET
    # ------------------------------------------------------------------

    async def set(
        self,
        prompt: str,
        response: Any,
    ) -> bool:

        if not prompt or not prompt.strip():
            return False

        now = int(time.time())

        # Gemini failure -> fail open.
        try:
            embedding = await self._embed(prompt)
        except Exception:
            return False

        # Prevent same-process concurrent write races.
        async with self._write_lock:

            # Qdrant failure during dedup -> fail open.
            try:
                existing = await self._find_valid_match(
                    embedding,
                    now,
                )
            except Exception:
                return False

            # Semantic duplicate.
            if existing is not None:
                return False

            point_id = self._new_point_id(
                prompt=prompt,
                now=now,
            )

            payload = {
                self.config.prompt_field: prompt,
                self.config.response_field: response,
                self.config.hit_count_field: 0,
                self.config.expires_at_field: (
                    now + self.config.base_ttl_seconds
                ),
                "created_at": now,
                "last_accessed_at": now,
            }

            # Qdrant failure -> fail open.
            try:
                await self._qdrant.upsert(
                    collection_name=self.config.collection_name,
                    points=[
                        models.PointStruct(
                            id=point_id,
                            vector=list(embedding),
                            payload=payload,
                        )
                    ],
                    wait=self.config.upsert_wait,
                )

            except Exception:
                return False

        return True

    # ------------------------------------------------------------------
    # EVICTION
    # ------------------------------------------------------------------

    async def evict_expired(self) -> int:
        """
        Idempotently delete:

            expires_at < current_timestamp
        """

        now = int(time.time())

        try:
            result = await self._qdrant.delete(
                collection_name=self.config.collection_name,
                points_selector=models.FilterSelector(
                    filter=self._expired_filter(now),
                ),
                wait=self.config.delete_wait,
            )

            deleted = getattr(
                result,
                "deleted",
                None,
            )

            if deleted is not None:
                return int(deleted)

            return 0

        except Exception:
            return 0

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _new_point_id(
        prompt: str,
        now: int,
    ) -> str:

        digest = hashlib.sha256(
            f"{prompt}\x00{now}\x00{uuid.uuid4()}".encode(
                "utf-8"
            )
        ).hexdigest()

        return str(
            uuid.UUID(digest[:32])
        )

    async def close(self) -> None:
        """
        Close the async Qdrant client.
        """
        await self._qdrant.close()


def build_semantic_cache() -> SemanticCachingEngine:
    config = SemanticCacheConfig.from_env()

    if not 0.0 < config.similarity_threshold <= 1.0:
        raise ValueError(
            "CACHE_SIMILARITY_THRESHOLD must be in (0, 1]"
        )

    if config.base_ttl_seconds <= 0:
        raise ValueError(
            "CACHE_BASE_TTL_SECONDS must be > 0"
        )

    if config.extended_ttl_seconds <= 0:
        raise ValueError(
            "CACHE_EXTENDED_TTL_SECONDS must be > 0"
        )

    if config.hit_threshold <= 0:
        raise ValueError(
            "CACHE_HIT_THRESHOLD must be > 0"
        )

    return SemanticCachingEngine(config)