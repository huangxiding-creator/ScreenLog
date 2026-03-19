#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q&A engine module for DigitalProfile."""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class Answer:
    """Answer from Q&A engine."""

    question: str
    answer: str
    sources: List[Dict[str, Any]]
    confidence: float

    def to_dict(self) -> dict:
        return {
            "question": self.question,
            "answer": self.answer,
            "sources": self.sources,
            "confidence": self.confidence,
        }


class QAEngine:
    """Question answering engine using RAG."""

    def __init__(
        self,
        vector_db,
        llm_client,
        max_context_docs: int = 5,
        min_relevance: float = 0.3,
    ):
        """Initialize Q&A engine.

        Args:
            vector_db: Vector database for retrieval
            llm_client: LLM client for answer generation
            max_context_docs: Maximum context documents
            min_relevance: Minimum relevance score
        """
        self.db = vector_db
        self.llm = llm_client
        self.max_context_docs = max_context_docs
        self.min_relevance = min_relevance

    def ask(self, question: str) -> Answer:
        """Ask a question and get an answer.

        Args:
            question: User question

        Returns:
            Answer object
        """
        # Retrieve relevant documents
        results = self.db.query(
            question,
            n_results=self.max_context_docs,
        )

        # Filter by relevance
        relevant_results = [
            r for r in results
            if r.score >= self.min_relevance
        ]

        if not relevant_results:
            return Answer(
                question=question,
                answer="I couldn't find any relevant information in your files to answer this question. Try rephrasing or asking about a different topic.",
                sources=[],
                confidence=0.0,
            )

        # Extract context
        context = [r.content for r in relevant_results]

        # Generate answer
        response = self.llm.answer_question(
            question=question,
            context=context,
            include_sources=True,
        )

        # Calculate confidence
        avg_score = sum(r.score for r in relevant_results) / len(relevant_results)

        # Format sources
        sources = [
            {
                "content": r.content[:200] + "...",
                "source": r.metadata.get("source", "Unknown"),
                "score": r.score,
            }
            for r in relevant_results
        ]

        return Answer(
            question=question,
            answer=response.get("answer", ""),
            sources=sources,
            confidence=avg_score,
        )

    def interactive_session(self):
        """Start interactive Q&A session."""
        print("\n" + "=" * 60)
        print("🤖 DigitalProfile Q&A Engine")
        print("=" * 60)
        print("Ask questions about your files. Type 'exit' or 'quit' to stop.\n")

        while True:
            try:
                question = input("❓ Your question: ").strip()

                if not question:
                    continue

                if question.lower() in ["exit", "quit", "q"]:
                    print("\n👋 Goodbye!")
                    break

                print("\n🔍 Searching...")
                answer = self.ask(question)

                print(f"\n💡 Answer (confidence: {answer.confidence:.0%}):")
                print("-" * 40)
                print(answer.answer)

                if answer.sources:
                    print("\n📚 Sources:")
                    for i, source in enumerate(answer.sources[:3], 1):
                        print(f"  {i}. {source['source']} (score: {source['score']:.2f})")

                print("\n" + "=" * 60 + "\n")

            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}\n")
