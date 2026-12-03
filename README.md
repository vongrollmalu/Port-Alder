# Trabalho Final — Ciência de Dados

## Inteligência de Receita para os Hotéis de Port Alder

Projeto de análise de dados com 14 hotéis fictícios e dados sintéticos de 2027–2028. Os arquivos desta pasta incluem os dados originais, quatro notebooks, um banco SQLite, um painel web e os documentos da entrega.

## Participação

| Participante | Contribuição |
|---|---|
| **Aluna** | [**Maria Luísa von Groll Madeira Teixeira - 02/12/2026**.] Definiu o objetivo e o contexto do trabalho e teve o trabalho de revisar os resultados e completar a reflexão pessoal. |
| **Assistente de IA** | Apoiou a criação e revisão dos notebooks, banco, painel e documentos a partir dos pedidos do aluno. |

## Ferramentas utilizadas

- **VS Code e Jupyter:** abrir e executar os notebooks.
- **Python 3.12, Pandas e NumPy:** preparar e analisar os dados.
- **Matplotlib, Seaborn e Plotly:** criar gráficos.
- **SQLite:** armazenar e consultar os dados.
- **HTML, CSS, JavaScript e Chart.js:** construir o painel web.
- **ReportLab:** gerar a versão PDF do relatório executivo.

## Estrutura

```text
trabalho-final/
├── README.md
├── requirements.txt
├── diario_de_campo.md
├── relatorio_executivo.md
├── relatorio_executivo.pdf
├── dados/
├── notebooks/
├── banco/
├── dashboard/
└── scripts/
```

### O que há em cada parte

- `dados/`: os sete arquivos JSONL e um README curto com a fonte e o conteúdo dos dados. A documentação original completa está no Kaggle.
- `notebooks/`: exploração, estatística, consultas ao banco e visualizações, nesta ordem.
- `banco/`: banco SQLite (`hoteis.db`) e diagrama Entidade-Relacionamento (`diagrama_er.svg`).
- `dashboard/`: página, estilos, interações, dados resumidos, wireframe e Chart.js local.
- `scripts/`: ferramentas para recriar o banco e os dados do painel, gerar o PDF do relatório e validar os notebooks e o banco.
- `diario_de_campo.md`: rascunho a revisar e completar com a experiência real do aluno.
- `relatorio_executivo.md` e `.pdf`: relatório editável e versão para leitura/impressão.

Abra os arquivos `.md` em um editor de texto e o relatório `.pdf` com um leitor de PDF.

## Como abrir e executar

### Preparar o Python no Windows

É necessário Python 3.12. Abra esta pasta no VS Code. No terminal PowerShell, execute:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m ipykernel install --user --name trabalho-final --display-name "Python 3.12 (trabalho-final)"
```

Abra os notebooks em `notebooks/`, selecione o kernel **Python 3.12 (trabalho-final)** e execute as células em ordem. As saídas devem permanecer visíveis na entrega.

### Conferir a entrega

```powershell
.\.venv\Scripts\python.exe scripts\validar_final.py
```

### Recriar arquivos derivados

Estes comandos são opcionais se você não alterou os dados de origem:

```powershell
.\.venv\Scripts\python.exe scripts\criar_banco.py
.\.venv\Scripts\python.exe scripts\gerar_dados_web.py
.\.venv\Scripts\python.exe scripts\gerar_relatorio_pdf.py
```

O primeiro comando recria `banco/hoteis.db`; o segundo atualiza os dados do painel; o terceiro gera `relatorio_executivo.pdf` a partir do arquivo Markdown.

### Abrir o painel

Abra `dashboard/index.html` no navegador. Se preferir usar um servidor local:

```powershell
.\.venv\Scripts\python.exe -m http.server 4173
```

Depois acesse `http://127.0.0.1:4173/dashboard/`. A biblioteca Chart.js está incluída localmente, então o painel não depende de CDN.

## Indicadores para conferir

- **Ocupação:** quartos vendidos ÷ quartos disponíveis.
- **ADR:** receita de quartos ÷ quartos vendidos.
- **RevPAR:** receita de quartos ÷ quartos disponíveis.
- **MARS:** tarifa de referência calculada com hotéis comparáveis e o posicionamento do hotel.
- **MPI, ARI e RGI:** índices de ocupação, diária e RevPAR em relação ao grupo de comparação; 100 representa par.

## Resultados de referência

- Receita de quartos: **US$ 202.759.645**.
- Ocupação ponderada: **70,71%**.
- ADR ponderado: **US$ 223,79**.
- RevPAR: **US$ 158,25**.
- Avaliação média: **3,312 estrelas**.

## Fonte e licenças

Dataset *Nice Rooms: Hotel Revenue, MARS and Reviews*, publicado no [Kaggle](https://www.kaggle.com/datasets/crissymoon/nice-rooms-hotel-revenue-rate-intelligence), sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Mantenha a atribuição ao redistribuir os dados. A licença da cópia local de Chart.js está em `dashboard/vendor/LICENSE-Chart.js.txt`.
