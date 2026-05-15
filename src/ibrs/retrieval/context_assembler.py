from __future__ import annotations

from typing import TYPE_CHECKING

from ibrs.knowledge_graph.queries import GraphQueries
from ibrs.models import BugReport
from ibrs.retrieval.embedder import CodeEmbedder
from ibrs.retrieval.vector_store import VectorStore

if TYPE_CHECKING:
    from ibrs.context_engine.scanner import ScanResult


class ContextAssembler:
    def __init__(
        self,
        graph_queries: GraphQueries,
        scan_result: ScanResult,
        vector_persist_dir: str = "./data/chroma",
    ) -> None:
        self._queries = graph_queries
        self._scan_result = scan_result
        self._embedder = CodeEmbedder()
        self._vector_store = VectorStore(persist_dir=vector_persist_dir)

    def index_scan_result(self) -> None:
        ids: list[str] = []
        documents: list[str] = []
        embeddings: list[list[float]] = []
        metadatas: list[dict] = []

        for entity in self._scan_result.entities:
            if not entity.source:
                continue
            eid = entity.qualified_name
            ids.append(eid)
            documents.append(entity.source)
            embeddings.append(self._embedder.embed(entity.source))
            metadatas.append({
                "name": entity.name,
                "type": entity.entity_type.value,
                "file_path": entity.file_path,
                "line_start": entity.line_start,
                "line_end": entity.line_end,
            })

        if ids:
            self._vector_store.add(
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
            )

    def assemble(self, bug: BugReport) -> dict:
        query_text = f"{bug.error_message} {bug.stack_trace} {bug.title}"
        query_embedding = self._embedder.embed(query_text)
        similar = self._vector_store.query(query_embedding=query_embedding, n_results=10)

        relevant_code = [
            {
                "id": r["id"],
                "source": r["document"],
                "metadata": r["metadata"],
                "relevance": 1.0 - r.get("distance", 0.0),
            }
            for r in similar
        ]

        mentioned_nodes: list[str] = []
        for r in similar:
            mentioned_nodes.append(r["id"])

        dep_context: list[str] = []
        flow_context: list[str] = []
        for node in mentioned_nodes:
            neighbors = self._queries.get_impact_radius(node, depth=1)
            dep_context.extend(neighbors)
            path_parts = node.split(".")
            if len(path_parts) >= 2:
                func_name = path_parts[-1]
                matches = self._queries.find_by_name(func_name)
                for m in matches:
                    impact = self._queries.get_impact_radius(m, depth=2)
                    flow_context.extend(impact)

        error_patterns = self._queries.get_error_log_patterns()

        return {
            "error_message": bug.error_message,
            "stack_trace": bug.stack_trace,
            "relevant_code": relevant_code,
            "dependency_context": list(set(dep_context)),
            "execution_flow": list(set(flow_context)),
            "log_patterns": error_patterns,
            "affected_files": list({
                r["metadata"].get("file_path", "") for r in similar if r.get("metadata")
            }),
        }
