from app.services.rag.vector_store import SimpleVectorStore


class RAGRetriever:
    def __init__(self):
        self.vector_store = SimpleVectorStore()

    def build_index(self) -> dict:
        return self.vector_store.build()

    def retrieve(self, query: str, top_k: int = 4) -> dict:
        results = self.vector_store.search(query=query, top_k=top_k)

        context = self._build_context(results)
        sources = self._extract_sources(results)

        return {
            "context": context,
            "sources": sources,
            "results": results
        }

    def retrieve_context_only(self, query: str, top_k: int = 4) -> str:
        result = self.retrieve(query=query, top_k=top_k)
        return result["context"]

    def _build_context(self, results: list[dict]) -> str:
        if not results:
            return ""

        context_parts = []

        for index, result in enumerate(results, start=1):
            context_parts.append(
                f"[Document {index} - {result['source']}]\n{result['content']}"
            )

        return "\n\n".join(context_parts)

    def _extract_sources(self, results: list[dict]) -> list[str]:
        sources = []

        for result in results:
            source = result["source"]
            if source not in sources:
                sources.append(source)

        return sources