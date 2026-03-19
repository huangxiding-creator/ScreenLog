#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Document chunker and embedder for DigitalProfile."""

import re
from typing import List, Generator
from dataclasses import dataclass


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
    """Generate embeddings for text chunks."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize embedder.

        Args:
            model_name: Name of the sentence transformer model
        """
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        """Lazy load the model."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self.model_name)
            except ImportError:
                raise ImportError(
                    "sentence-transformers not installed. "
                    "Install with: pip install sentence-transformers"
                )
        return self._model

    def embed(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for texts.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        embeddings = self.model.encode(
            texts,
            show_progress_bar=False,
            convert_to_numpy=True,
        )
        return embeddings.tolist()

    def embed_single(self, text: str) -> List[float]:
        """Generate embedding for single text.

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        return self.embed([text])[0]
