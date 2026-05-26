const svg = document.querySelector("#graphSvg");
const algorithmSelect = document.querySelector("#algorithmSelect");
const nodeCountInput = document.querySelector("#nodeCount");
const densityInput = document.querySelector("#density");
const sampleSelect = document.querySelector("#sampleSelect");
const themeSelect = document.querySelector("#themeSelect");
const startSelect = document.querySelector("#startNode");
const targetSelect = document.querySelector("#targetNode");
const speedInput = document.querySelector("#speed");
const runBtn = document.querySelector("#runBtn");
const pauseBtn = document.querySelector("#pauseBtn");
const stepBtn = document.querySelector("#stepBtn");
const randomBtn = document.querySelector("#randomBtn");
const statusText = document.querySelector("#statusText");
const progressBar = document.querySelector("#progressBar");
const stepTitle = document.querySelector("#stepTitle");
const stepDetail = document.querySelector("#stepDetail");
const currentNodeText = document.querySelector("#currentNodeText");
const actionText = document.querySelector("#actionText");
const frontierText = document.querySelector("#frontierText");
const algorithmGoal = document.querySelector("#algorithmGoal");
const algorithmRule = document.querySelector("#algorithmRule");
const stepHint = document.querySelector("#stepHint");
const visitedCount = document.querySelector("#visitedCount");
const costValue = document.querySelector("#costValue");
const stepCount = document.querySelector("#stepCount");
const codeBlock = document.querySelector("#codeBlock");
const dijkstraTable = document.querySelector("#dijkstraTable");
const dijkstraTableBody = document.querySelector("#dijkstraTableBody");

let graph = { nodes: [], edges: [] };
let steps = [];
let currentStep = -1;
let timer = null;
let isPlaying = false;

const savedTheme = localStorage.getItem("graph-search-theme") || "dark";
themeSelect.value = savedTheme;
document.body.dataset.theme = savedTheme;

const codeSamples = {
  dfs: [
    "def dfs(grafo, origem, destino):",
    "    visitados = set()",
    "    anterior = {}",
    "    def visitar(atual):",
    "        visitados.add(atual)",
    "        if atual == destino: return True",
    "        for vizinho in grafo[atual]:",
    "            if vizinho not in visitados:",
    "                anterior[vizinho] = atual",
    "                if visitar(vizinho): return True",
    "        return False",
    "    visitar(origem)",
    "    return reconstruir_caminho(anterior, destino)",
  ],
  bfs: [
    "from collections import deque",
    "def bfs(grafo, origem, destino):",
    "    fila = deque([origem])",
    "    visitados = {origem}",
    "    anterior = {}",
    "    while fila:",
    "        atual = fila.popleft()",
    "        for vizinho in grafo[atual]:",
    "            if vizinho not in visitados:",
    "                visitados.add(vizinho)",
    "                anterior[vizinho] = atual",
    "                fila.append(vizinho)",
    "                if vizinho == destino: return caminho",
    "    return reconstruir_caminho(anterior, destino)",
  ],
  dijkstra: [
    "import math",
    "def dijkstra(grafo, origem, destino):",
    "    dist = {no: math.inf for no in grafo}",
    "    dist[origem] = 0",
    "    anterior = {}",
    "    abertos = set(grafo)",
    "    while abertos:",
    "        atual = min(abertos, key=lambda no: dist[no])",
    "        abertos.remove(atual)",
    "        if atual == destino: break",
    "        for vizinho, peso in grafo[atual]:",
    "            alternativa = dist[atual] + peso",
    "            if alternativa < dist[vizinho]:",
    "                dist[vizinho] = alternativa",
    "                anterior[vizinho] = atual",
    "    return reconstruir_caminho(anterior, destino)",
  ],
};

const lessons = {
  dfs: {
    goal: "DFS aprofunda um caminho antes de voltar. E util para explorar possibilidades ate o fim.",
    rule: "Pilha de chamadas: cada chamada recursiva fica no topo ate terminar. Por isso a busca aprofunda.",
    hints: {
      "Inicia DFS": "A busca comeca chamando a funcao recursiva para a origem.",
      "Entra no no": "Ao entrar no no, DFS marca como visitado e coloca essa chamada no topo da pilha de chamadas.",
      "Analisa aresta": "A busca olha um vizinho do no atual e decide se ele ainda precisa ser explorado.",
      "Chamada recursiva": "Este e o momento central do DFS: ele entra no vizinho agora, antes de continuar os outros vizinhos.",
      "Ignora visitado": "Como esse no ja foi visitado, DFS nao entra nele de novo.",
      "Retorna chamada": "Quando um no nao tem mais vizinhos novos, a recursao volta para o no anterior.",
      "Destino encontrado": "Quando o destino sai da pilha e vira atual, a busca pode parar.",
      "Caminho final": "O caminho final e reconstruido voltando pelos predecessores salvos durante a busca.",
    },
  },
  bfs: {
    goal: "BFS explora por camadas: primeiro os vizinhos proximos, depois os mais distantes.",
    rule: "Fila: o primeiro no que entra e o primeiro que sai. Isso preserva a ordem por distancia em arestas.",
    hints: {
      "Inicia fila": "A origem entra na fila e ja e marcada para nao entrar novamente.",
      "Remove da fila": "O no da frente e removido. Ele representa a camada mais antiga ainda nao explorada.",
      "Analisa aresta": "A busca verifica cada vizinho do no atual antes de avancar para a proxima camada.",
      "Enfileira vizinho": "O vizinho entra no fim da fila. Ele sera visitado depois dos nos que ja estavam esperando.",
      "Destino descoberto": "Como BFS explora por camadas, descobrir o destino ja basta para garantir o menor numero de arestas.",
      "Destino encontrado": "No BFS sem pesos, quando o destino aparece, o caminho encontrado tem o menor numero de arestas.",
      "Caminho final": "O caminho final mostra os predecessores que levaram da origem ao destino.",
    },
  },
  dijkstra: {
    goal: "Dijkstra encontra o caminho de menor custo quando as arestas tem pesos nao negativos.",
    rule: "Abertos: a cada passo sai o no com menor distancia conhecida. Depois disso, seu custo e definitivo.",
    hints: {
      "Inicializa distancias": "A origem comeca com custo 0. Todos os outros comecam como infinito porque ainda nao ha rota conhecida.",
      "Escolhe menor distancia": "Dijkstra sempre escolhe o no aberto mais barato ate agora.",
      "Relaxa aresta": "Relaxar uma aresta significa testar se passar pelo no atual melhora o custo do vizinho.",
      "Atualiza custo": "Se o novo custo e menor, o algoritmo troca a distancia e salva um novo predecessor.",
      "Destino encontrado": "Quando o destino e o menor aberto, nao existe caminho mais barato a descobrir.",
      "Caminho final": "O caminho final segue os predecessores do destino ate a origem e soma os pesos.",
    },
  },
};

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error(`Erro ${response.status}`);
  return response.json();
}

async function generateGraph() {
  stopPlayback();
  sampleSelect.value = "random";
  statusText.textContent = "Gerando grafo no Python...";
  const data = await postJson("/api/graph", {
    node_count: Number(nodeCountInput.value),
    density: Number(densityInput.value),
  });
  graph = layoutGraph(data);
  populateNodeOptions();
  if (startSelect.value === targetSelect.value) {
    targetSelect.value = String(Math.min(1, graph.nodes.length - 1));
  }
  resetExecution();
  drawGraph();
}

async function loadSampleGraph(sampleName) {
  stopPlayback();
  statusText.textContent = "Carregando grafo de amostra...";
  const data = await postJson("/api/sample", { sample: sampleName });
  graph = layoutGraph(data.graph);
  nodeCountInput.value = String(graph.nodes.length);
  algorithmSelect.value = data.algorithm;
  populateNodeOptions();
  startSelect.value = String(data.start);
  targetSelect.value = String(data.target);
  resetExecution();
  statusText.textContent = data.name;
  drawGraph();
}

function layoutGraph(data) {
  const rect = svg.getBoundingClientRect();
  const width = Math.max(rect.width || 900, 420);
  const height = Math.max(rect.height || 560, 420);
  if (data.layout === "grid") {
    return layoutGridGraph(data, width, height);
  }
  if (data.layout === "triangular") {
    return layoutTriangularGraph(data, width, height);
  }
  const cx = width / 2 + Math.min(width * 0.07, 56);
  const cy = height / 2;
  const radius = Math.min(width, height) * 0.29;
  const nodes = data.nodes.map((node, index) => {
    const angle = (Math.PI * 2 * index) / data.nodes.length - Math.PI / 2;
    const jitter = ((index * 47) % 39) - 19;
    return {
      ...node,
      x: cx + Math.cos(angle) * (radius + jitter),
      y: cy + Math.sin(angle) * (radius + jitter),
    };
  });
  return { ...data, nodes, edges: data.edges };
}

function layoutGridGraph(data, width, height) {
  const rows = data.rows ?? 4;
  const cols = data.cols ?? Math.ceil(data.nodes.length / rows);
  const padX = width * 0.16;
  const padY = height * 0.16;
  const usableW = width - padX * 2;
  const usableH = height - padY * 2;
  const nodes = data.nodes.map((node, index) => {
    const row = Math.floor(index / cols);
    const col = index % cols;
    return {
      ...node,
      x: padX + (cols === 1 ? usableW / 2 : (usableW * col) / (cols - 1)),
      y: padY + (rows === 1 ? usableH / 2 : (usableH * row) / (rows - 1)),
    };
  });
  return { ...data, nodes, edges: data.edges };
}

function layoutTriangularGraph(data, width, height) {
  const levels = data.levels ?? 5;
  const padX = width * 0.16;
  const padY = height * 0.12;
  const usableW = width - padX * 2;
  const usableH = height - padY * 2;
  const nodes = data.nodes.map((node, index) => {
    let row = 0;
    let firstInRow = 0;
    while (firstInRow + row + 1 <= index) {
      firstInRow += row + 1;
      row += 1;
    }
    const col = index - firstInRow;
    const rowWidth = (usableW * (row + 1)) / levels;
    const xStart = (width - rowWidth) / 2;
    return {
      ...node,
      x: xStart + (row === 0 ? rowWidth / 2 : (rowWidth * col) / row),
      y: padY + (levels === 1 ? usableH / 2 : (usableH * row) / (levels - 1)),
    };
  });
  return { ...data, nodes, edges: data.edges };
}

function edgeKey(a, b) {
  return [a, b].sort((x, y) => x - y).join("-");
}

function populateNodeOptions() {
  const previousStart = startSelect.value;
  const previousTarget = targetSelect.value;
  const options = graph.nodes
    .map((node) => `<option value="${node.id}">${node.label}</option>`)
    .join("");
  startSelect.innerHTML = options;
  targetSelect.innerHTML = options;
  startSelect.value = previousStart && Number(previousStart) < graph.nodes.length ? previousStart : "0";
  targetSelect.value = previousTarget && Number(previousTarget) < graph.nodes.length ? previousTarget : String(graph.nodes.length - 1);
}

function drawGraph(state = {}) {
  const start = Number(startSelect.value);
  const target = Number(targetSelect.value);
  const visited = new Set(state.visited ?? []);
  const path = state.path ?? [];
  const current = state.current;
  const considered = state.considered;
  const pathEdges = new Set();

  for (let index = 1; index < path.length; index += 1) {
    pathEdges.add(edgeKey(path[index - 1], path[index]));
  }

  const edgeMarkup = graph.edges
    .map((edge) => {
      const a = graph.nodes[edge.a];
      const b = graph.nodes[edge.b];
      const key = edgeKey(edge.a, edge.b);
      const classes = ["edge"];
      if (considered && edgeKey(considered.from, considered.to) === key) classes.push("considered");
      if (pathEdges.has(key)) classes.push("path");
      const mx = (a.x + b.x) / 2;
      const my = (a.y + b.y) / 2;
      return `
        <line class="${classes.join(" ")}" x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" />
        <text class="edge-label" x="${mx}" y="${my - 7}" text-anchor="middle">${edge.weight}</text>
      `;
    })
    .join("");

  const nodeMarkup = graph.nodes
    .map((node) => {
      const classes = ["node"];
      if (node.id === start) classes.push("start");
      if (node.id === target) classes.push("target");
      if (visited.has(node.id)) classes.push("visited");
      if (node.id === current) classes.push("current");
      if (path.includes(node.id)) classes.push("path");
      return `
        <g class="${classes.join(" ")}" transform="translate(${node.x} ${node.y})">
          <circle r="22"></circle>
          <text text-anchor="middle" dominant-baseline="central">${node.label}</text>
        </g>
      `;
    })
    .join("");

  svg.setAttribute("viewBox", `0 0 ${Math.max(svg.clientWidth, 420)} ${Math.max(svg.clientHeight, 420)}`);
  svg.innerHTML = `<g>${edgeMarkup}</g><g>${nodeMarkup}</g>`;
}

function updateCode(activeLine = -1) {
  const sample = codeSamples[algorithmSelect.value];
  codeBlock.innerHTML = sample
    .map((line, index) => `<span class="code-line ${index === activeLine ? "active" : ""}">${escapeHtml(line)}</span>`)
    .join("");
  codeBlock.querySelector(".code-line.active")?.scrollIntoView({
    block: "center",
    inline: "nearest",
  });
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;",
  })[char]);
}

function resetExecution() {
  steps = [];
  currentStep = -1;
  runBtn.textContent = "Executar";
  pauseBtn.textContent = "Pausar";
  statusText.textContent = "Pronto para executar";
  stepTitle.textContent = "Nenhuma execucao iniciada";
  stepDetail.textContent = "Escolha um algoritmo e pressione executar.";
  currentNodeText.textContent = "-";
  actionText.textContent = "Aguardando execucao";
  frontierText.textContent = "-";
  updateLesson();
  visitedCount.textContent = "0";
  costValue.textContent = "-";
  stepCount.textContent = "0";
  progressBar.style.width = "0%";
  drawGraph();
  updateDijkstraTable();
  updateCode();
}

async function prepareRun() {
  let start = Number(startSelect.value);
  let target = Number(targetSelect.value);
  if (start === target) {
    target = (target + 1) % graph.nodes.length;
    targetSelect.value = String(target);
  }
  statusText.textContent = "Executando algoritmo no Python...";
  const data = await postJson("/api/search", {
    graph: {
      nodes: graph.nodes.map(({ id, label }) => ({ id, label })),
      edges: graph.edges,
    },
    algorithm: algorithmSelect.value,
    start,
    target,
  });
  steps = data.steps;
  currentStep = -1;
  stepCount.textContent = String(steps.length);
  showStep(0);
}

function showStep(index) {
  if (!steps.length) return;
  currentStep = Math.max(0, Math.min(index, steps.length - 1));
  const step = normalizeStep(steps[currentStep]);
  drawGraph(step);
  updateDijkstraTable(step);
  updateCode(step.codeLine);
  statusText.textContent = `${algorithmName()} - passo ${currentStep + 1}/${steps.length}`;
  stepTitle.textContent = step.title;
  stepDetail.textContent = step.detail;
  currentNodeText.textContent = step.current == null ? "-" : graph.nodes[step.current].label;
  actionText.textContent = step.action ?? "-";
  frontierText.textContent = formatFrontier(step);
  updateLesson(step);
  visitedCount.textContent = String(step.visited.length);
  costValue.textContent = step.cost == null ? "-" : String(step.cost);
  progressBar.style.width = `${((currentStep + 1) / steps.length) * 100}%`;
}

function normalizeStep(step) {
  return {
    ...step,
    title: step.title,
  };
}

async function play() {
  if (!steps.length || currentStep >= steps.length - 1) {
    await prepareRun();
  }
  isPlaying = true;
  runBtn.textContent = "Reiniciar";
  pauseBtn.textContent = "Pausar";
  scheduleNext();
}

function scheduleNext() {
  clearTimeout(timer);
  if (!isPlaying) return;
  if (currentStep >= steps.length - 1) {
    stopPlayback(false);
    statusText.textContent = `${algorithmName()} concluido`;
    return;
  }
  timer = setTimeout(() => {
    showStep(currentStep + 1);
    scheduleNext();
  }, Number(speedInput.max) + Number(speedInput.min) - Number(speedInput.value));
}

function stopPlayback(resetButton = true) {
  isPlaying = false;
  clearTimeout(timer);
  if (resetButton) runBtn.textContent = "Executar";
  pauseBtn.textContent = "Continuar";
}

function algorithmName() {
  return algorithmSelect.options[algorithmSelect.selectedIndex].text;
}

function updateLesson(step = null) {
  const lesson = lessons[algorithmSelect.value];
  algorithmGoal.textContent = lesson.goal;
  algorithmRule.textContent = lesson.rule;
  stepHint.textContent = step
    ? lesson.hints[step.title] ?? "Acompanhe a estrutura interna para entender por que este no foi escolhido."
    : "Execute ou avance um passo para acompanhar a decisao do algoritmo.";
}

function formatFrontier(step) {
  const name = step.frontierName ?? "Estrutura";
  const values = step.frontier?.length ? step.frontier.join(", ") : "vazia";
  return `${name}: ${values}`;
}

function updateDijkstraTable(step = null) {
  const rows = step?.dijkstraTable ?? [];
  const show = algorithmSelect.value === "dijkstra" && rows.length > 0;
  dijkstraTable.hidden = !show;
  if (!show) {
    dijkstraTableBody.innerHTML = "";
    return;
  }

  dijkstraTableBody.innerHTML = rows
    .map((row) => {
      const statusClass = row.status === "fechado" ? "status-closed" : "status-open";
      const rowClass = `${row.current ? "current-row" : ""} ${row.status === "fechado" ? "closed-row" : ""}`;
      return `
        <tr class="${rowClass.trim()}">
          <td>${escapeHtml(row.label)}</td>
          <td>${escapeHtml(String(row.distance))}</td>
          <td>${escapeHtml(row.predecessor)}</td>
          <td class="${statusClass}">${escapeHtml(row.status)}</td>
        </tr>
      `;
    })
    .join("");
}

runBtn.addEventListener("click", async () => {
  stopPlayback();
  await prepareRun();
  await play();
});

pauseBtn.addEventListener("click", async () => {
  if (isPlaying) {
    stopPlayback(false);
  } else {
    await play();
  }
});

stepBtn.addEventListener("click", async () => {
  stopPlayback();
  if (!steps.length || currentStep >= steps.length - 1) await prepareRun();
  else showStep(currentStep + 1);
});

randomBtn.addEventListener("click", generateGraph);
themeSelect.addEventListener("change", () => {
  document.body.dataset.theme = themeSelect.value;
  localStorage.setItem("graph-search-theme", themeSelect.value);
});
sampleSelect.addEventListener("change", async () => {
  if (sampleSelect.value === "random") await generateGraph();
  else await loadSampleGraph(sampleSelect.value);
});
algorithmSelect.addEventListener("change", resetExecution);
nodeCountInput.addEventListener("change", generateGraph);
densityInput.addEventListener("input", generateGraph);
startSelect.addEventListener("change", resetExecution);
targetSelect.addEventListener("change", resetExecution);
speedInput.addEventListener("input", scheduleNext);
window.addEventListener("resize", () => {
  graph = layoutGraph(graph);
  drawGraph(steps[currentStep] ?? {});
});

generateGraph().catch((error) => {
  statusText.textContent = "Abra pelo servidor Python";
  stepTitle.textContent = "Servidor Python nao respondeu";
  stepDetail.textContent = error.message;
  updateCode();
});
