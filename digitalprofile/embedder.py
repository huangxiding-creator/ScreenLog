#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Document chunker and embedder for DigitalProfile."""

import re
import os
import logging
from typing import List, Optional
from dataclasses import dataclass

logger = logging.getLogger("DigitalProfile.Embedder")


@dataclass
class Chunk:
    """Document chunk."""

    content: str
    source: str
    chunk_index: int
    metadata: dict


class DocumentChunker:
    """Split documents into chunks for embedding."""

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        max_chunks_per_doc: int = 100,
    ):
        """Initialize document chunker.

        Args:
            chunk_size: Target chunk size in tokens/characters
            chunk_overlap: Overlap between chunks
            max_chunks_per_doc: Maximum chunks per document
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.max_chunks_per_doc = max_chunks_per_doc

    def chunk_text(
        self,
        text: str,
        source: str,
        metadata: dict = None,
    ) -> List[Chunk]:
        """Split text into chunks.

        Args:
            text: Text to chunk
            source: Source file path
            metadata: Additional metadata

        Returns:
            List of Chunk objects
        """
        if metadata is None:
            metadata = {}

        # Clean text
        text = self._clean_text(text)

        # Split into sentences/paragraphs
        sentences = self._split_sentences(text)

        chunks = []
        current_chunk = []
        current_length = 0
        chunk_index = 0

        for sentence in sentences:
            sentence_length = len(sentence)

            if current_length + sentence_length > self.chunk_size and current_chunk:
                # Save current chunk
                chunk_content = " ".join(current_chunk)
                chunks.append(Chunk(
                    content=chunk_content,
                    source=source,
                    chunk_index=chunk_index,
                    metadata={**metadata, "length": len(chunk_content)},
                ))

                chunk_index += 1

                # Start new chunk with overlap
                overlap_sentences = self._get_overlap(current_chunk)
                current_chunk = overlap_sentences
                current_length = sum(len(s) for s in overlap_sentences)

                if chunk_index >= self.max_chunks_per_doc:
                    break

            current_chunk.append(sentence)
            current_length += sentence_length

        # Add final chunk
        if current_chunk and chunk_index < self.max_chunks_per_doc:
            chunk_content = " ".join(current_chunk)
            chunks.append(Chunk(
                content=chunk_content,
                source=source,
                chunk_index=chunk_index,
                metadata={**metadata, "length": len(chunk_content)},
            ))

        return chunks

    def _clean_text(self, text: str) -> str:
        """Clean text for chunking."""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove control characters
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        return text.strip()

    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitting
        # Handle both English and Chinese
        pattern = r'(?<=[。！？.!?])\s*(?=[A-Z\u4e00-\u9fff])|(?<=\n)\s*'
        sentences = re.split(pattern, text)
        return [s.strip() for s in sentences if s.strip()]

    def _get_overlap(self, sentences: List[str]) -> List[str]:
        """Get overlap sentences for next chunk."""
        if not sentences:
            return []

        # Calculate overlap
        overlap_length = 0
        overlap_sentences = []

        for sentence in reversed(sentences):
            overlap_length += len(sentence)
            overlap_sentences.insert(0, sentence)
            if overlap_length >= self.chunk_overlap:
                break

        return overlap_sentences


class Embedder:
    """Generate embeddings for text chunks using Zhipu API or local model."""

    def __init__(
        self,
        model_name: str = "zhipu",
        api_key: Optional[str] = None,
        use_local: bool = False,
    ):
        """Initialize embedder.

        Args:
            model_name: Name of the embedding model or "zhipu" for API
            api_key: Zhipu API key (required if using zhipu)
            use_local: Force use local model
        """
        self.model_name = model_name
        self.api_key = api_key or os.environ.get("ZHIPU_API_KEY")
        self.use_local = use_local
        self._model = None
        self._zhipu_client = None

        # Check if we should use Zhipu API
        if model_name == "zhipu" or (not use_local and self.api_key):
            self._init_zhipu()
        else:
            self._init_local(model_name)

    def _init_zhipu(self):
        """Initialize Zhipu embedding client."""
        if not self.api_key:
            logger.warning("No Zhipu API key provided, falling back to simple embedding")
            self._use_simple = True
            return

        try:
            from zhipuai import ZhipuAI
            self._zhipu_client = ZhipuAI(api_key=self.api_key)
            self._use_simple = False
            logger.info("Initialized Zhipu embedding client")
        except ImportError:
            logger.warning("zhipuai not installed, using simple embedding")
            self._use_simple = True
        except Exception as e:
            logger.warning(f"Failed to initialize Zhipu client: {e}, using simple embedding")
            self._use_simple = True

    def _init_local(self, model_name: str):
        """Initialize local embedding model."""
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(model_name)
            self._use_simple = False
            logger.info(f"Initialized local embedding model: {model_name}")
        except ImportError:
            logger.warning("sentence-transformers not installed, using simple embedding")
            self._use_simple = True
        except Exception as e:
            logger.warning(f"Failed to load local model: {e}, using simple embedding")
            self._use_simple = True

    def embed(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for texts.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        if self._use_simple:
            return self._simple_embed(texts)

        if self._zhipu_client:
            return self._zhipu_embed(texts)

        if self._model:
            embeddings = self._model.encode(
                texts,
                show_progress_bar=False,
                convert_to_numpy=True,
            )
            return embeddings.tolist()

        # Fallback to simple embedding
        return self._simple_embed(texts)

    def _zhipu_embed(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using Zhipu API."""
        embeddings = []
        for text in texts:
            try:
                response = self._zhipu_client.embeddings.create(
                    model="embedding-3",
                    input=text,
                )
                embeddings.append(response.data[0].embedding)
            except Exception as e:
                logger.warning(f"Zhipu embedding failed: {e}, using simple embedding for this text")
                embeddings.append(self._simple_embed_single(text))
        return embeddings

    def _simple_embed(self, texts: List[str]) -> List[List[float]]:
        """Simple embedding using text hashing (fallback)."""
        return [self._simple_embed_single(text) for text in texts]

    def _simple_embed_single(self, text: str, dim: int = 384) -> List[float]:
        """Generate simple embedding for single text using hash."""
        import hashlib

        # Create a simple embedding based on text hash
        # This is a fallback when no model is available
        text_hash = hashlib.sha256(text.encode()).hexdigest()

        # Convert hash to float vector
        embedding = []
        for i in range(dim):
            # Use parts of the hash to generate values
            chunk = text_hash[i % len(text_hash): (i % len(text_hash)) + 4]
            if chunk:
                val = int(chunk, 16) / 65535.0 - 0.5
            else:
                val = 0.0
            embedding.append(val)

        # Normalize
        magnitude = sum(x * x for x in embedding) ** 0.5
        if magnitude > 0:
            embedding = [x / magnitude for x in embedding]

        return embedding

    def embed_single(self, text: str) -> List[float]:
        """Generate embedding for single text.

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        return self.embed([text])[0]
