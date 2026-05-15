from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

import networkx as nx

from ibrs.models import CodeEntity, CodeRelation, EntityType, LogPattern

if TYPE_CHECKING:
    from ibrs.context_engine.scanner import ScanResult


class GraphStore:
    def __init__(self) -> None:
        self._graph = nx.DiGraph()

    def add_entity(self, entity: CodeEntity) -> None:
        self._graph.add_node(
            entity.qualified_name,
            name=entity.name,
            entity_type=entity.entity_type.value,
            file_path=entity.file_path,
            line_start=entity.line_start,
            line_end=entity.line_end,
            source=entity.source,
        )

    def add_relation(self, relation: CodeRelation) -> None:
        if not self._graph.has_node(relation.source):
            self._graph.add_node(relation.source)
        if not self._graph.has_node(relation.target):
            self._graph.add_node(relation.target)
        self._graph.add_edge(
            relation.source,
            relation.target,
            relation_type=relation.relation_type.value,
            **relation.metadata,
        )

    def has_node(self, name: str) -> bool:
        return self._graph.has_node(name)

    def has_edge(self, source: str, target: str) -> bool:
        return self._graph.has_edge(source, target)

    def get_neighbors(self, node: str) -> list[str]:
        if not self._graph.has_node(node):
            return []
        return list(self._graph.successors(node))

    def get_predecessors(self, node: str) -> list[str]:
        if not self._graph.has_node(node):
            return []
        return list(self._graph.predecessors(node))

    def get_node_data(self, node: str) -> dict:
        if not self._graph.has_node(node):
            return {}
        return dict(self._graph.nodes[node])

    @property
    def node_count(self) -> int:
        return self._graph.number_of_nodes()

    @property
    def edge_count(self) -> int:
        return self._graph.number_of_edges()

    @property
    def nodes(self) -> list[str]:
        return list(self._graph.nodes)

    def build_from_scan(self, scan_result: ScanResult) -> None:
        for entity in scan_result.entities:
            self.add_entity(entity)
        for relation in scan_result.relations:
            self.add_relation(relation)
        for pattern in scan_result.log_patterns:
            node_name = f"log:{pattern.pattern[:50]}"
            self._graph.add_node(
                node_name,
                entity_type=EntityType.LOG_PATTERN.value,
                pattern=pattern.pattern,
                level=pattern.level,
                occurrences=pattern.occurrences,
            )
            if pattern.source_file:
                self._graph.add_edge(
                    node_name, pattern.source_file, relation_type="logs_from"
                )

    def save(self, path: Path) -> None:
        data = nx.node_link_data(self._graph)
        path.write_text(json.dumps(data, indent=2))

    @classmethod
    def load(cls, path: Path) -> GraphStore:
        data = json.loads(path.read_text())
        store = cls()
        store._graph = nx.node_link_graph(data, directed=True)
        return store
