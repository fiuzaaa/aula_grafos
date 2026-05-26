# Visualizador de Buscas em Grafos

Aplicacao web didatica para demonstrar, passo a passo, algoritmos classicos de busca em grafos:

- DFS, busca em profundidade
- BFS, busca em largura
- Dijkstra, caminho minimo em grafos ponderados com pesos nao negativos

O objetivo do projeto e ajudar no aprendizado visual. A aplicacao mostra o grafo, destaca os nos e arestas percorridos, exibe o codigo em execucao e explica o estado interno do algoritmo em cada etapa.

## Funcionalidades

- Escolha entre DFS, BFS e Dijkstra.
- Geracao de grafos aleatorios.
- Grafos de amostra em formatos diferentes:
  - camadas para BFS
  - ramo profundo para DFS
  - grafo com pesos para Dijkstra
  - atalho enganoso
  - grade quadrada 4x4
  - malha triangular
  - grade ponderada extensa
  - grafo escada
- Selecao de origem e destino.
- Controle de velocidade da animacao.
- Execucao automatica, pausa e modo passo a passo.
- Painel de aprendizado com explicacoes do algoritmo.
- Codigo em execucao com destaque da linha atual.
- Tabela de relaxamentos para Dijkstra.
- Tema claro e escuro.

## Como Rodar

Este projeto usa apenas Python padrao no backend e HTML, CSS e JavaScript no frontend.

No terminal, dentro da pasta do projeto:

```powershell
python server.py
```

Depois abra no navegador:

```text
http://localhost:8000
```

Para parar o servidor:

```text
Ctrl + C
```

## Como Usar

1. Escolha o algoritmo.
2. Escolha um grafo de amostra ou gere um grafo aleatorio.
3. Defina origem e destino.
4. Clique em `Executar` para animar a busca.
5. Use `Pausar` ou `Passo` para acompanhar com mais calma.

Durante a execucao, observe:

- o no atual destacado no grafo
- a aresta analisada
- a estrutura interna do algoritmo
- a linha correspondente no codigo
- o caminho final encontrado

## Algoritmos

### DFS

A busca em profundidade explora um caminho ate onde consegue antes de voltar. Nesta aplicacao, a DFS e implementada de forma recursiva, destacando a pilha de chamadas para ficar mais proxima da apresentacao classica usada em aulas.

### BFS

A busca em largura explora o grafo por camadas. Em grafos nao ponderados, encontra o caminho com menor numero de arestas. A implementacao para quando o destino e descoberto, pois nesse momento a menor quantidade de arestas ja esta garantida.

### Dijkstra

O algoritmo de Dijkstra encontra o caminho de menor custo em grafos com pesos nao negativos. A aplicacao mostra uma tabela com:

- distancia atual
- predecessor
- status do no, aberto ou fechado

## Estrutura do Projeto

```text
.
|-- app.js              # Logica da interface e animacao
|-- index.html          # Estrutura da pagina
|-- server.py           # Servidor local e algoritmos
|-- styles.css          # Estilos e temas
|-- test_algorithms.py  # Testes dos algoritmos
`-- README.md
```

## Testes

Para validar os algoritmos:

```powershell
python -m unittest -v test_algorithms.py
```

Os testes verificam:

- BFS encontra menor numero de arestas.
- BFS para quando o destino e descoberto.
- DFS aprofunda corretamente antes de voltar.
- Dijkstra encontra menor custo.
- Dijkstra rejeita pesos negativos.

## Tecnologias

- Python 3
- HTML5
- CSS3
- JavaScript puro
- SVG para visualizacao do grafo

## Repositorio

```text
https://github.com/fiuzaaa/aula_grafos
```
