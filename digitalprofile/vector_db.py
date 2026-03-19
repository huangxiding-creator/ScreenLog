#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vector database module for DigitalProfile using ChromaDB."""

import os
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class SearchResult:
    """Search result from vector database."""

    id: str
    content: str
    score: float
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "content": self.content,
            "score": self.score,
            "metadata": self.metadata,
        }


@dataclass
class DocumentChunk:
    """Document chunk for indexing."""

    id: str
    content: str
    source: str
    chunk_index: int
    metadata: dict = field(default_factory=dict)


class VectorDatabase:
    """ChromaDB wrapper for document embeddings and semantic search."""

    def __init__(
        self,
        db_path: str = "profile_output/database/chroma",
        collection_name: str = "personal_files",
        embedding_model: str = "all-MiniLM-L6-v2",
    ):
        """Initialize vector database.

        Args:
            db_path: Path to ChromaDB storage
            collection_name: Name of the collection
            embedding_model: Name of the embedding model
        """
        self.db_path = db_path
        self.collection_name = collection_name
        self.embedding_model_name = embedding_model

        # Ensure directory exists
        os.makedirs(db_path, exist_ok=True)

        # Initialize ChromaDB
        self._init_chroma()

        # Initialize embedding model
        self._init_embedder()

    def _init_chroma(self) -> None:
        """Initialize ChromaDB client and collection."""
        try:
            import chromadb
            from chromadb.config import Settings

            self.client = chromadb.PersistentClient(
                path=self.db_path,
                settings=Settings(anonymized_telemetry=False)
            )

            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )

        except ImportError:
            raise ImportError(
                "chromadb not installed. Install with: pip install chromadb"
            )

    def _init_embedder(self) -> None:
        """Initialize sentence transformer for embeddings."""
        try:
            from sentence_transformers import SentenceTransformer

            self.embedder = SentenceTransformer(self.embedding_model_name)

        except ImportError:
            raise ImportError(
                "sentence-transformers not installed. Install with: pip install sentence-transformers"
            )

    def add_documents(
        self,
        documents: List[DocumentChunk],
        batch_size: int = 100,
    ) -> int:
        """Add documents to the vector database.

        Args:
            documents: List of document chunks to add
            batch_size: Batch size for processing

        Returns:
            Number of documents added
        """
        if not documents:
            return 0

        added_count = 0

        # Process in batches
        for i in range(0, len(documents), batch_size):
            batch = documents[i : i + batch_size]

            # Extract data
            ids = [doc.id for doc in batch]
            contents = [doc.content for doc in batch]
            metadatas = [
                {
                    "source": doc.source,
                    "chunk_index": doc.chunk_index,
                    "added_at": datetime.now().isoformat(),
                    **doc.metadata,
                }
                for doc in batch
            ]

            # Generate embeddings
            embeddings = self.embedder.encode(
                contents,
                show_progress_bar=False,
                convert_to_numpy=True,
            ).tolist()

            # Add to collection
            self.collection.add(
                ids=ids,
                documents=contents,
                embeddings=embeddings,
                metadatas=metadatas,
            )

            added_count += len(batch)

        return added_count

    def query(
        self,
        query_text: str,
        n_results: int = 10,
        where: Optional[Dict] = None,
    ) -> List[SearchResult]:
        """Search for relevant documents.

        Args:
            query_text: Query text
            n_results: Number of results to return
            where: Optional filter conditions

        Returns:
            List of search results
        """
        # Generate query embedding
        query_embedding = self.embedder.encode(
            [query_text],
            show_progress_bar=False,
            convert_to_numpy=True,
        ).tolist()[0]

        # Query collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
            include=["documents", "metadatas", "distances"],
        )

        # Format results
        search_results = []

        if results["ids"] and results["ids"][0]:
            for i, doc_id in enumerate(results["ids"][0]):
                # Convert distance to similarity score (1 - distance for cosine)
                distance = results["distances"][0][i] if results["distances"] else 0
                score = 1 - distance

                search_results.append(
                    SearchResult(
                        id=doc_id,
                        content=results["documents"][0][i] if results["documents"] else "",
                        score=score,
                        metadata=results["metadatas"][0][i] if results["metadatas"] else {},
                    )
                )

        return search_results

    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get a specific document by ID.

        Args:
            doc_id: Document ID

        Returns:
            Document data or None if not found
        """
        try:
            results = self.collection.get(
                ids=[doc_id],
                include=["documents", "metadatas"],
            )

            if results["ids"]:
                return {
                    "id": results["ids"][0],
                    "content": results["documents"][0] if results["documents"] else "",
                    "metadata": results["metadatas"][0] if results["metadatas"] else {},
                }
        except Exception:
            pass

        return None

    def delete_document(self, doc_id: str) -> bool:
        """Delete a document by ID.

        Args:
            doc_id: Document ID

        Returns:
            True if deleted successfully
        """
        try:
            self.collection.delete(ids=[doc_id])
            return True
        except Exception:
            return False

    def delete_by_source(self, source_path: str) -> int:
        """Delete all chunks from a source file.

        Args:
            source_path: Source file path

        Returns:
            Number of chunks deleted
        """
        try:
            # Get all documents with this source
            results = self.collection.get(
                where={"source": source_path},
            )

            if results["ids"]:
                self.collection.delete(ids=results["ids"])
                return len(results["ids"])
        except Exception:
            pass

        return 0

    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics.

        Returns:
            Statistics dictionary
        """
        count = self.collection.count()

        return {
            "total_chunks": count,
            "collection_name": self.collection_name,
            "embedding_model": self.embedding_model_name,
            "db_path": self.db_path,
        }

    def clear(self) -> None:
        """Clear all documents from the collection."""
        # Get all IDs
        results = self.collection.get()

        if results["ids"]:
            self.collection.delete(ids=results["ids"])

    def count(self) -> int:
        """Get total number of documents.

        Returns:
            Document count
        """
        return self.collection.count()
