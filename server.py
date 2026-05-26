from __future__ import annotations

import json
import math
import random
from collections import deque
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


ROOT = Path(__file__).parent
PORT = 8000


def label(node_id: int) -> str:
    return chr(65 + node_id)


def make_nodes(count: int) -> list[dict[str, Any]]:
    return [{"id": index, "label": label(index)} for index in range(count)]


def make_grid_graph(rows: int, cols: int, weighted: bool = False) -> dict[str, Any]:
    edges = []
    for row in range(rows):
        for col in range(cols):
            current = row * cols + col
            if col + 1 < cols:
                weight = ((row + col) % 4) + 1 if weighted else 1
                edges.append({"a": current, "b": current + 1, "weight": weight})
            if row + 1 < rows:
                weight = ((row * 2 + col) % 5) + 1 if weighted else 1
                edges.append({"a": current, "b": current + cols, "weight": weight})
    return {
        "layout": "grid",
        "rows": rows,
        "cols": cols,
        "nodes": make_nodes(rows * cols),
        "edges": edges,
    }


def make_triangular_graph(levels: int) -> dict[str, Any]:
    def idx(row: int, col: int) -> int:
        return row * (row + 1) // 2 + col

    edges = []
    for row in range(levels):
        for col in range(row + 1):
            current = idx(row, col)
            if col + 1 <= row:
                edges.append({"a": current, "b": idx(row, col + 1), "weight": 1})
            if row + 1 < levels:
                edges.append({"a": current, "b": idx(row + 1, col), "weight": 1})
                edges.append({"a": current, "b": idx(row + 1, col + 1), "weight": 1})
    return {
        "layout": "triangular",
        "levels": levels,
        "nodes": make_nodes(levels * (levels + 1) // 2),
        "edges": edges,
    }


def make_ladder_graph(length: int) -> dict[str, Any]:
    edges = []
    for col in range(length):
        top = col
        bottom = length + col
        edges.append({"a": top, "b": bottom, "weight": 1})
        if col + 1 < length:
            edges.append({"a": top, "b": top + 1, "weight": 1})
            edges.append({"a": bottom, "b": bottom + 1, "weight": 1})
            if col % 2 == 0:
                edges.append({"a": top, "b": bottom + 1, "weight": 1})
    return {
        "layout": "grid",
        "rows": 2,
        "cols": length,
        "nodes": make_nodes(length * 2),
        "edges": edges,
    }


SAMPLES: dict[str, dict[str, Any]] = {
    "layers": {
        "name": "Camadas para BFS",
        "algorithm": "bfs",
        "start": 0,
        "target": 8,
        "graph": {
            "nodes": [{"id": index, "label": label(index)} for index in range(10)],
            "edges": [
                {"a": 0, "b": 1, "weight": 1},
                {"a": 0, "b": 2, "weight": 1},
                {"a": 0, "b": 3, "weight": 1},
                {"a": 1, "b": 4, "weight": 1},
                {"a": 1, "b": 5, "weight": 1},
                {"a": 2, "b": 6, "weight": 1},
                {"a": 3, "b": 7, "weight": 1},
                {"a": 4, "b": 8, "weight": 1},
                {"a": 6, "b": 9, "weight": 1},
                {"a": 7, "b": 8, "weight": 1},
            ],
        },
    },
    "deep_branch": {
        "name": "Ramo profundo para DFS",
        "algorithm": "dfs",
        "start": 0,
        "target": 9,
        "graph": {
            "nodes": [{"id": index, "label": label(index)} for index in range(10)],
            "edges": [
                {"a": 0, "b": 1, "weight": 1},
                {"a": 1, "b": 2, "weight": 1},
                {"a": 2, "b": 3, "weight": 1},
                {"a": 3, "b": 4, "weight": 1},
                {"a": 4, "b": 9, "weight": 1},
                {"a": 0, "b": 5, "weight": 1},
                {"a": 5, "b": 6, "weight": 1},
                {"a": 5, "b": 7, "weight": 1},
                {"a": 7, "b": 8, "weight": 1},
                {"a": 6, "b": 9, "weight": 1},
            ],
        },
    },
    "weighted": {
        "name": "Pesos para Dijkstra",
        "algorithm": "dijkstra",
        "start": 0,
        "target": 7,
        "graph": {
            "nodes": [{"id": index, "label": label(index)} for index in range(8)],
            "edges": [
                {"a": 0, "b": 1, "weight": 2},
                {"a": 0, "b": 2, "weight": 5},
                {"a": 1, "b": 3, "weight": 2},
                {"a": 2, "b": 3, "weight": 1},
                {"a": 1, "b": 4, "weight": 7},
                {"a": 3, "b": 5, "weight": 3},
                {"a": 4, "b": 6, "weight": 2},
                {"a": 5, "b": 6, "weight": 1},
                {"a": 6, "b": 7, "weight": 2},
                {"a": 2, "b": 7, "weight": 12},
            ],
        },
    },
    "shortcut": {
        "name": "Atalho enganoso",
        "algorithm": "dijkstra",
        "start": 0,
        "target": 6,
        "graph": {
            "nodes": [{"id": index, "label": label(index)} for index in range(7)],
            "edges": [
                {"a": 0, "b": 6, "weight": 20},
                {"a": 0, "b": 1, "weight": 2},
                {"a": 1, "b": 2, "weight": 2},
                {"a": 2, "b": 6, "weight": 2},
                {"a": 0, "b": 3, "weight": 1},
                {"a": 3, "b": 4, "weight": 8},
                {"a": 4, "b": 5, "weight": 1},
                {"a": 5, "b": 6, "weight": 1},
                {"a": 2, "b": 4, "weight": 3},
            ],
        },
    },
    "square_grid": {
        "name": "Grade quadrada 4x4",
        "algorithm": "bfs",
        "start": 0,
        "target": 15,
        "graph": make_grid_graph(4, 4),
    },
    "triangular_mesh": {
        "name": "Malha triangular",
        "algorithm": "dfs",
        "start": 0,
        "target": 14,
        "graph": make_triangular_graph(5),
    },
    "extended_weighted_grid": {
        "name": "Grade ponderada extensa",
        "algorithm": "dijkstra",
        "start": 0,
        "target": 15,
        "graph": make_grid_graph(4, 4, weighted=True),
    },
    "ladder": {
        "name": "Grafo escada",
        "algorithm": "bfs",
        "start": 0,
        "target": 15,
        "graph": make_ladder_graph(8),
    },
}


def edge_key(a: int, b: int) -> str:
    return "-".join(map(str, sorted((a, b))))


def add_edge(edges: list[dict[str, int]], a: int, b: int) -> None:
    if any(edge_key(edge["a"], edge["b"]) == edge_key(a, b) for edge in edges):
        return
    edges.append({"a": a, "b": b, "weight": random.randint(1, 9)})


def generate_graph(node_count: int, density: int) -> dict[str, Any]:
    node_count = max(6, min(18, node_count))
    chance = max(20, min(75, density)) / 100
    nodes = [{"id": index, "label": label(index)} for index in range(node_count)]
    edges: list[dict[str, int]] = []

    for index in range(node_count):
        add_edge(edges, index, (index + 1) % node_count)

    for a in range(node_count):
        for b in range(a + 2, node_count):
            if b != (a + node_count - 1) % node_count and random.random() < chance:
                add_edge(edges, a, b)

    return {"nodes": nodes, "edges": edges}


def get_sample_graph(sample_name: str) -> dict[str, Any]:
    return SAMPLES.get(sample_name, SAMPLES["layers"])


def build_adjacency(graph: dict[str, Any]) -> dict[int, list[dict[str, int]]]:
    adjacency = {node["id"]: [] for node in graph["nodes"]}
    for edge in graph["edges"]:
        adjacency[edge["a"]].append({"to": edge["b"], "weight": edge["weight"]})
        adjacency[edge["b"]].append({"to": edge["a"], "weight": edge["weight"]})
    for neighbors in adjacency.values():
        neighbors.sort(key=lambda item: item["to"])
    return adjacency


def make_step(
    title: str,
    detail: str,
    code_line: int,
    visited: set[int],
    current: int | None = None,
    considered: dict[str, int] | None = None,
    path: list[int] | None = None,
    cost: int | None = None,
    action: str = "-",
    frontier_name: str = "Estrutura",
    frontier: list[int] | None = None,
    dijkstra_table: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "title": title,
        "detail": detail,
        "codeLine": code_line,
        "visited": sorted(visited),
        "current": current,
        "considered": considered,
        "path": path or [],
        "cost": cost,
        "action": action,
        "frontierName": frontier_name,
        "frontier": [label(node) for node in frontier] if frontier is not None else [],
        "dijkstraTable": dijkstra_table or [],
    }


def make_dijkstra_table(
    graph: dict[str, Any],
    dist: dict[int, float],
    previous: dict[int, int],
    open_nodes: set[int],
    current: int | None = None,
) -> list[dict[str, Any]]:
    rows = []
    for node in graph["nodes"]:
        node_id = node["id"]
        distance = dist.get(node_id, math.inf)
        rows.append(
            {
                "id": node_id,
                "label": label(node_id),
                "distance": "∞" if distance == math.inf else int(distance),
                "predecessor": label(previous[node_id]) if node_id in previous else "-",
                "status": "aberto" if node_id in open_nodes else "fechado",
                "current": node_id == current,
            }
        )
    return rows


def reconstruct_path(previous: dict[int, int], start: int, target: int) -> list[int]:
    path = []
    current: int | None = target
    while current is not None:
        path.insert(0, current)
        if current == start:
            return path
        current = previous.get(current)
    return []


def calculate_cost(graph: dict[str, Any], path: list[int]) -> int:
    total = 0
    weights = {edge_key(edge["a"], edge["b"]): edge["weight"] for edge in graph["edges"]}
    for index in range(1, len(path)):
        total += weights[edge_key(path[index - 1], path[index])]
    return total


def finish_steps(
    graph: dict[str, Any],
    steps: list[dict[str, Any]],
    previous: dict[int, int],
    start: int,
    target: int,
    visited: set[int],
    weighted: bool,
) -> list[dict[str, Any]]:
    path = reconstruct_path(previous, start, target)
    cost = calculate_cost(graph, path) if path else None
    suffix = f" | custo {cost}" if weighted and cost is not None else ""
    steps.append(
        make_step(
            "Caminho final" if path else "Sem caminho",
            " -> ".join(label(node) for node in path) + suffix if path else "Nao existe rota entre origem e destino.",
            16,
            visited,
            path=path,
            cost=cost,
            action="Reconstruiu o caminho a partir dos predecessores." if path else "Nenhum predecessor leva ao destino.",
        )
    )
    return steps


def run_dfs(graph: dict[str, Any], start: int, target: int) -> list[dict[str, Any]]:
    adjacency = build_adjacency(graph)
    call_stack: list[int] = []
    visited: set[int] = set()
    previous: dict[int, int] = {}
    steps = [
        make_step(
            "Inicia DFS",
            f"Comeca pela origem {label(start)}.",
            1,
            visited,
            action=f"A primeira chamada recursiva sera feita para {label(start)}.",
            frontier_name="Pilha de chamadas",
            frontier=call_stack,
        )
    ]

    def visit(current: int) -> bool:
        visited.add(current)
        call_stack.append(current)
        steps.append(
            make_step(
                "Entra no no",
                f"Entrou em {label(current)}. Pilha de chamadas: {', '.join(label(node) for node in call_stack)}.",
                4,
                visited,
                current,
                action=f"Marca {label(current)} como visitado no momento em que entra nele.",
                frontier_name="Pilha de chamadas",
                frontier=call_stack,
            )
        )
        if current == target:
            steps.append(
                make_step(
                    "Destino encontrado",
                    f"{label(target)} foi alcancado.",
                    5,
                    visited,
                    current,
                    action=f"{label(target)} e o destino; as chamadas recursivas podem parar.",
                    frontier_name="Pilha de chamadas",
                    frontier=call_stack,
                )
            )
            return True

        for neighbor in adjacency[current]:
            considered = {"from": current, "to": neighbor["to"]}
            steps.append(
                make_step(
                    "Analisa aresta",
                    f"Testando se {label(neighbor['to'])}, vizinho de {label(current)}, ainda nao foi visitado.",
                    7,
                    visited,
                    current,
                    considered,
                    action=f"Olhou a aresta {label(current)} -> {label(neighbor['to'])}.",
                    frontier_name="Pilha de chamadas",
                    frontier=call_stack,
                )
            )
            if neighbor["to"] not in visited:
                previous[neighbor["to"]] = current
                steps.append(
                    make_step(
                    "Chamada recursiva",
                    f"Vai de {label(current)} para {label(neighbor['to'])} antes de testar os proximos vizinhos de {label(current)}.",
                        9,
                        visited,
                        current,
                        considered,
                        action=f"Salva predecessor de {label(neighbor['to'])} como {label(current)} e aprofunda a busca.",
                        frontier_name="Pilha de chamadas",
                        frontier=call_stack + [neighbor["to"]],
                    )
                )
                if visit(neighbor["to"]):
                    return True
            else:
                steps.append(
                    make_step(
                        "Ignora visitado",
                        f"{label(neighbor['to'])} ja foi visitado; DFS nao entra nele novamente.",
                        7,
                        visited,
                        current,
                        considered,
                        action=f"Evita ciclo ou repeticao ignorando {label(neighbor['to'])}.",
                        frontier_name="Pilha de chamadas",
                        frontier=call_stack,
                    )
                )

        finished = call_stack.pop()
        steps.append(
            make_step(
                "Retorna chamada",
                f"Terminou {label(finished)} e voltou para {label(call_stack[-1]) if call_stack else 'fora da recursao'}.",
                10,
                visited,
                finished,
                action=f"Backtracking: nao ha mais vizinhos novos para explorar a partir de {label(finished)}.",
                frontier_name="Pilha de chamadas",
                frontier=call_stack,
            )
        )
        return False

    visit(start)

    return finish_steps(graph, steps, previous, start, target, visited, False)


def run_bfs(graph: dict[str, Any], start: int, target: int) -> list[dict[str, Any]]:
    adjacency = build_adjacency(graph)
    queue: deque[int] = deque([start])
    visited = {start}
    previous: dict[int, int] = {}
    steps = [
        make_step(
            "Inicia fila",
            f"Fila: {label(start)}",
            2,
            visited,
            action=f"Colocou {label(start)} na fila e marcou como visitado.",
            frontier_name="Fila",
            frontier=list(queue),
        )
    ]

    found = start == target
    while queue and not found:
        current = queue.popleft()
        steps.append(
            make_step(
                "Remove da fila",
                f"Removeu {label(current)} da frente. Fila restante: {', '.join(label(node) for node in queue) or 'vazia'}.",
                6,
                visited,
                current,
                action=f"Desenfileirou {label(current)} para explorar seus vizinhos.",
                frontier_name="Fila",
                frontier=list(queue),
            )
        )
        if current == target:
            steps.append(
                make_step(
                    "Destino encontrado",
                    f"{label(target)} foi alcancado.",
                    7,
                    visited,
                    current,
                    action=f"{label(target)} e o destino, entao a busca para.",
                    frontier_name="Fila",
                    frontier=list(queue),
                )
            )
            break
        for neighbor in adjacency[current]:
            considered = {"from": current, "to": neighbor["to"]}
            steps.append(
                make_step(
                    "Analisa aresta",
                    f"Testando se {label(neighbor['to'])}, vizinho de {label(current)}, ainda nao foi visitado.",
                    8,
                    visited,
                    current,
                    considered,
                    action=f"Olhou a aresta {label(current)} -> {label(neighbor['to'])}.",
                    frontier_name="Fila",
                    frontier=list(queue),
                )
            )
            if neighbor["to"] not in visited:
                visited.add(neighbor["to"])
                previous[neighbor["to"]] = current
                queue.append(neighbor["to"])
                queue_text = ", ".join(label(node) for node in queue) or "vazia"
                steps.append(
                    make_step(
                        "Enfileira vizinho",
                        f"Enfileirou {label(neighbor['to'])}, vindo de {label(current)}. Fila agora: {queue_text}.",
                        12,
                        visited,
                        current,
                        considered,
                        action=f"Enfileirando {label(neighbor['to'])}. O predecessor dele passa a ser {label(current)}.",
                        frontier_name="Fila",
                        frontier=list(queue),
                    )
                )
                if neighbor["to"] == target:
                    steps.append(
                        make_step(
                            "Destino descoberto",
                            f"{label(target)} entrou na fila vindo de {label(current)}; no BFS, isso ja garante o menor numero de arestas.",
                            12,
                            visited,
                            current,
                            considered,
                            action=f"Para aqui: {label(target)} foi descoberto na camada mais rasa possivel.",
                            frontier_name="Fila",
                            frontier=list(queue),
                        )
                    )
                    found = True
                    break

    return finish_steps(graph, steps, previous, start, target, visited, False)


def run_dijkstra(graph: dict[str, Any], start: int, target: int) -> list[dict[str, Any]]:
    if any(edge["weight"] < 0 for edge in graph["edges"]):
        raise ValueError("Dijkstra exige pesos nao negativos.")
    adjacency = build_adjacency(graph)
    open_nodes = {node["id"] for node in graph["nodes"]}
    visited: set[int] = set()
    dist = {node["id"]: math.inf for node in graph["nodes"]}
    previous: dict[int, int] = {}
    dist[start] = 0
    steps = [
        make_step(
            "Inicializa distancias",
            f"Distancia de {label(start)} = 0",
            3,
            visited,
            action=f"Define {label(start)} com custo 0 e os outros como infinito.",
            frontier_name="Abertos",
            frontier=sorted(open_nodes),
            dijkstra_table=make_dijkstra_table(graph, dist, previous, open_nodes),
        )
    ]

    while open_nodes:
        current = min(open_nodes, key=lambda node: dist[node])
        if dist[current] == math.inf:
            break
        open_nodes.remove(current)
        visited.add(current)
        steps.append(
            make_step(
                "Escolhe menor distancia",
                f"{label(current)} tem custo {dist[current]} e sai do conjunto de abertos.",
                7,
                visited,
                current,
                action=f"Selecionou {label(current)} porque ele tem a menor distancia conhecida.",
                frontier_name="Abertos",
                frontier=sorted(open_nodes),
                dijkstra_table=make_dijkstra_table(graph, dist, previous, open_nodes, current),
            )
        )
        if current == target:
            steps.append(
                make_step(
                    "Destino encontrado",
                    f"{label(target)} tem o menor custo definitivo.",
                    9,
                    visited,
                    current,
                    action=f"{label(target)} ja tem o menor custo possivel; Dijkstra pode parar.",
                    frontier_name="Abertos",
                    frontier=sorted(open_nodes),
                    dijkstra_table=make_dijkstra_table(graph, dist, previous, open_nodes, current),
                )
            )
            break
        for neighbor in adjacency[current]:
            if neighbor["to"] not in open_nodes:
                continue
            alternative = dist[current] + neighbor["weight"]
            considered = {"from": current, "to": neighbor["to"]}
            detail = f"{label(current)} -> {label(neighbor['to'])}: {dist[current]} + {neighbor['weight']} = {alternative}"
            steps.append(
                make_step(
                    "Relaxa aresta",
                    detail,
                    11,
                    visited,
                    current,
                    considered,
                    action=f"Calculou um custo alternativo para chegar em {label(neighbor['to'])}.",
                    frontier_name="Abertos",
                    frontier=sorted(open_nodes),
                    dijkstra_table=make_dijkstra_table(graph, dist, previous, open_nodes, current),
                )
            )
            if alternative < dist[neighbor["to"]]:
                dist[neighbor["to"]] = alternative
                previous[neighbor["to"]] = current
                steps.append(
                    make_step(
                        "Atualiza custo",
                        f"{label(neighbor['to'])} agora custa {alternative}; predecessor: {label(current)}.",
                        13,
                        visited,
                        current,
                        considered,
                        action=f"Atualizando {label(neighbor['to'])}: novo melhor caminho vem por {label(current)}.",
                        frontier_name="Abertos",
                        frontier=sorted(open_nodes),
                        dijkstra_table=make_dijkstra_table(graph, dist, previous, open_nodes, neighbor["to"]),
                    )
                )

    return finish_steps(graph, steps, previous, start, target, visited, True)


def run_search(payload: dict[str, Any]) -> dict[str, Any]:
    graph = payload["graph"]
    start = int(payload["start"])
    target = int(payload["target"])
    algorithm = payload["algorithm"]
    if algorithm == "dfs":
        steps = run_dfs(graph, start, target)
    elif algorithm == "bfs":
        steps = run_bfs(graph, start, target)
    else:
        steps = run_dijkstra(graph, start, target)
    return {"steps": steps}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        payload = json.loads(self.rfile.read(length) or b"{}")

        if self.path == "/api/graph":
            response = generate_graph(int(payload.get("node_count", 10)), int(payload.get("density", 36)))
        elif self.path == "/api/sample":
            response = get_sample_graph(str(payload.get("sample", "layers")))
        elif self.path == "/api/search":
            response = run_search(payload)
        else:
            self.send_error(404, "Endpoint nao encontrado")
            return

        body = json.dumps(response).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("localhost", PORT), Handler)
    print(f"Servidor em http://localhost:{PORT}")
    server.serve_forever()
