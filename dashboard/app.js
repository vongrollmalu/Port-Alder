"use strict";
// Controla filtros, cálculos, gráficos e a tabela com os dados pré-agregados.
// As taxas são calculadas no navegador a partir de somas e contagens.
// ---------- estado e utilidades ----------
const $ = id => document.getElementById(id);
const fmt = (n, d = 0) => n.toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
const ORDEM_TIER = ["luxury", "upscale", "boutique", "midscale", "economy"];
const COR = { azul: "#1f4e79", laranja: "#e07b00", cinza: "#8a97a6", verde: "#2e8b57" };
const tierDe = Object.fromEntries(DADOS.hoteis.map(h => [h.id, h.tier]));
const nomeDe = Object.fromEntries(DADOS.hoteis.map(h => [h.id, h.nome]));
let graficos = {};

// ---------- filtro: uma única função serve KPIs, gráficos e tabela ----------
function filtrar(linhas, f) {
  return linhas.filter(l =>
    (f.ano === "todos" || l.ym.startsWith(f.ano)) &&
    (f.tier === "todos" || tierDe[l.id] === f.tier) &&
    (f.hotel === "todos" || l.id === f.hotel));
}
const soma = (arr, campo) => arr.reduce((a, x) => a + x[campo], 0);

// Preserva o peso de cada observação usando os totais filtrados.
function indicadores(m, a) {
  const vend = soma(m, "quartos_vendidos"), disp = soma(m, "quartos_disponiveis"), rec = soma(m, "receita_quarto");
  const n = soma(a, "n");
  return {
    receita: rec,
    ocup: disp ? vend / disp : null,
    adr: vend ? rec / vend : null,
    revpar: disp ? rec / disp : null,
    nota: n ? soma(a, "soma_nota") / n : null,
    pctBaixas: n ? soma(a, "n_baixas") / n : null,
  };
}
const ou = (v, f) => (v === null ? "–" : f(v));

function atualizarKPIs(k) {
  $("k-receita").textContent = "US$ " + fmt(k.receita / 1e6, 1) + " mi";
  $("k-ocup").textContent = ou(k.ocup, v => fmt(v * 100, 1) + "%");
  $("k-adr").textContent = ou(k.adr, v => "US$ " + fmt(v, 2));
  $("k-revpar").textContent = ou(k.revpar, v => "US$ " + fmt(v, 2));
  $("k-nota").textContent = ou(k.nota, v => fmt(v, 2) + " ★");
  $("k-baixas").textContent = ou(k.pctBaixas, v => fmt(v * 100, 1) + "%");
}
function atualizarDecisoes(k, f) {
  const contexto = f.hotel !== "todos" ? nomeDe[f.hotel] : (f.tier !== "todos" ? f.tier : "todos os hotéis");
  $("d-revista").innerHTML = `<strong>Posição de preço:</strong> ${contexto} tem ADR de US$ ${k.adr === null ? "–" : fmt(k.adr, 2)} e RevPAR de US$ ${k.revpar === null ? "–" : fmt(k.revpar, 2)}.`;
  $("d-performance").innerHTML = `<strong>Performance:</strong> ocupação selecionada em ${k.ocup === null ? "–" : fmt(k.ocup * 100, 1) + "%"}.`;
  $("d-avaliacoes").innerHTML = `<strong>Avaliações:</strong> ${k.pctBaixas === null ? "–" : fmt(k.pctBaixas * 100, 1) + "%"} das avaliações têm 1 ou 2 estrelas.`;
}

// ---------- gráficos: destroy + recriar (simples e seguro p/ este tamanho) ----------
function desenhar(chave, id, config) {
  if (graficos[chave]) graficos[chave].destroy();
  graficos[chave] = new Chart($(id), config);
}
function graficoLinha(m) {
  // Os dois eixos têm unidades diferentes; cada série usa seu próprio eixo.
  const meses = [...new Set(m.map(l => l.ym))].sort();
  const porMes = ym => m.filter(l => l.ym === ym);
  const ocup = meses.map(ym => { const x = porMes(ym); return +(soma(x, "quartos_vendidos") / soma(x, "quartos_disponiveis") * 100).toFixed(1); });
  const adr = meses.map(ym => { const x = porMes(ym); return +(soma(x, "receita_quarto") / soma(x, "quartos_vendidos")).toFixed(2); });
  desenhar("linha", "g-linha", {
    type: "line",
    data: { labels: meses, datasets: [
      { label: "Ocupação (%)", data: ocup, borderColor: COR.azul, yAxisID: "y", tension: .3 },
      { label: "ADR (USD)", data: adr, borderColor: COR.laranja, yAxisID: "y1", tension: .3 }] },
    options: { responsive: true, interaction: { mode: "index", intersect: false },
      scales: { y: { title: { display: true, text: "Ocupação (%)" } },
                y1: { position: "right", grid: { drawOnChartArea: false }, title: { display: true, text: "ADR (USD)" } } } }
  });
}
function graficoBarra(m) {
  // Calcula RevPAR como receita total / quartos disponíveis por tier.
  const tiers = ORDEM_TIER.filter(t => m.some(l => tierDe[l.id] === t));
  const dados = tiers.map(t => { const x = m.filter(l => tierDe[l.id] === t); return +(soma(x, "receita_quarto") / soma(x, "quartos_disponiveis")).toFixed(2); });
  desenhar("barra", "g-barra", {
    type: "bar",
    data: { labels: tiers, datasets: [{ label: "RevPAR (USD)", data: dados, backgroundColor: COR.azul }] },
    options: { responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, title: { display: true, text: "USD por quarto disponível" } } } }
  });
}
function graficoDecisoes(d) {
  // Resultado observacional: não deve ser interpretado como efeito causal.
  const acoes = ["raise", "hold", "lower"], rot = { raise: "Aumentar", hold: "Manter", lower: "Reduzir" };
  const dados = acoes.map(a => { const x = d.filter(l => l.acao === a), n = soma(x, "n"); return n ? +(soma(x, "melhor") / n * 100).toFixed(1) : 0; });
  desenhar("dec", "g-decisoes", {
    type: "bar",
    data: { labels: acoes.map(a => rot[a]), datasets: [{ label: "% melhor", data: dados, backgroundColor: [COR.azul, COR.cinza, COR.laranja] }] },
    options: { responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, max: 100, title: { display: true, text: "% das decisões" } } } }
  });
}
function tabela(m, a) {
  const ids = [...new Set(m.map(l => l.id))];
  const linhas = ids.map(id => ({ id, ...indicadores(m.filter(l => l.id === id), a.filter(l => l.id === id)) }))
                    .sort((x, y) => y.receita - x.receita);
  $("tabela").querySelector("tbody").innerHTML = linhas.map(l =>
    `<tr><td>${nomeDe[l.id]}</td><td>${tierDe[l.id]}</td><td>${fmt(l.receita)}</td><td>${ou(l.ocup, v => fmt(v * 100, 1) + "%")}</td><td>${ou(l.adr, v => fmt(v, 2))}</td><td>${ou(l.revpar, v => fmt(v, 2))}</td><td>${ou(l.nota, v => fmt(v, 2))}</td></tr>`).join("");
}

// ---------- orquestração ----------
function atualizar() {
  // Um único conjunto de filtros controla todos os componentes da página.
  const f = { ano: $("f-ano").value, tier: $("f-tier").value, hotel: $("f-hotel").value };
  const m = filtrar(DADOS.mensal, f), a = filtrar(DADOS.avaliacoes, f), d = filtrar(DADOS.decisoes, f);
  const vazio = m.length === 0;
  $("vazio").classList.toggle("oculto", !vazio);
  $("conteudo").classList.toggle("oculto", vazio);
  if (vazio) return;
  if (typeof Chart === "undefined") {
    $("vazio").textContent = "Não foi possível carregar a biblioteca de gráficos local.";
    $("vazio").classList.remove("oculto");
    $("conteudo").classList.add("oculto");
    return;
  }
  atualizarKPIs(indicadores(m, a));
  atualizarDecisoes(indicadores(m, a), f);
  graficoLinha(m); graficoBarra(m); graficoDecisoes(d); tabela(m, a);
}
function iniciar() {
  ORDEM_TIER.forEach(t => $("f-tier").add(new Option(t, t)));
  DADOS.hoteis.forEach(h => $("f-hotel").add(new Option(h.nome, h.id)));
  ["f-ano", "f-tier", "f-hotel"].forEach(id => $(id).addEventListener("change", atualizar));
  $("limpar-filtros").addEventListener("click", () => {
    $("f-ano").value = "todos";
    $("f-tier").value = "todos";
    $("f-hotel").value = "todos";
    atualizar();
  });
  atualizar();
}
if (typeof document !== "undefined" && document.getElementById("f-ano")) iniciar();
