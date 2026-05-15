from __future__ import annotations

import networkx as nx

from ibrs.knowledge_graph.graph_store import GraphStore


class GraphQueries:
    def __init__(self, store: GraphStore) -> None:
        self._store = store

    def find_by_name(self, name: str) -> list[str]:
        matches: list[str] = []
        for node in self._store.nodes:
            data = self._store.get_node_data(node)
            if data.get("name") == name or node.endswith(f".{name}") or node == name:
                matches.append(node)
        # Sort so nodes with edges (more connected) come first for better query results
        matches.sort(
            key=lambda n: len(self._store.get_neighbors(n))
            + len(self._store.get_predecessors(n)),
            reverse=True,
        )
        return matches

    def get_impact_radius(self, node: str, depth: int = 3) -> list[str]:
        impacted: set[str] = set()
        current_layer = {node}
        for _ in range(depth):
            next_layer: set[str] = set()
            for n in current_layer:
                for neighbor in self._store.get_neighbors(n):
                    if neighbor not in impacted and neighbor != node:
                        impacted.add(neighbor)
                        next_layer.add(neighbor)
                for pred in self._store.get_predecessors(n):
                    if pred not in impacted and pred != node:
                        impacted.add(pred)
                        next_layer.add(pred)
            current_layer = next_layer
        return list(impacted)

    def find_path(self, source: str, target: str) -> list[str] | None:
        graph = self._store._graph
        # Try direct path first
        try:
            return list(nx.shortest_path(graph, source, target))
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            pass
        # Try undirected path
        try:
            return list(nx.shortest_path(graph.to_undirected(), source, target))
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            pass
        # Try all name-equivalent nodes (handles qualified vs short name mismatches)
        source_name = source.rsplit(".", 1)[-1] if "." in source else source
        target_name = target.rsplit(".", 1)[-1] if "." in target else target
        source_candidates = self.find_by_name(source_name)
        target_candidates = self.find_by_name(target_name)
        best_path: list[str] | None = None
        for s in source_candidates:
            for t in target_candidates:
                if s == t:
                    continue
                try:
                    path = list(nx.shortest_path(graph, s, t))
                    if best_path is None or len(path) < len(best_path):
                        best_path = path
                except (nx.NetworkXNoPath, nx.NodeNotFound):
                    pass
        if best_path is not None:
            return best_path
        # Last resort: undirected with all candidates
        undirected = graph.to_undirected()
        for s in source_candidates:
            for t in target_candidates:
                if s == t:
                    continue
                try:
                    path = list(nx.shortest_path(undirected, s, t))
                    if best_path is None or len(path) < len(best_path):
                        best_path = path
                except (nx.NetworkXNoPath, nx.NodeNotFound):
                    pass
        return best_path

    def get_entities_in_file(self, file_path: str) -> list[str]:
        results: list[str] = []
        for node in self._store.nodes:
            data = self._store.get_node_data(node)
            node_path = data.get("file_path", "")
            if node_path.endswith(file_path) or file_path in node_path:
                results.append(node)
        return results

    def get_error_log_patterns(self) -> list[dict]:
        errors: list[dict] = []
        for node in self._store.nodes:
            data = self._store.get_node_data(node)
            if (
                data.get("entity_type") == "log_pattern"
                and data.get("level") == "ERROR"
            ):
                errors.append({"node": node, **data})
        return errors
