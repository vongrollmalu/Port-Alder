"""Prepara resumos mensais para o painel web e imprime métricas de conferência.

Agrega por hotel e mês. Armazena somas e contagens para que o navegador
recalcule taxas ponderadas depois de aplicar os filtros.
"""

import json
from pathlib import Path

import pandas as pd


ARQUIVOS = {
    "hotels": "hotels.jsonl",
    "daily_market": "daily_market.jsonl",
    "reviews": "reviews.jsonl",
    "rate_decisions": "rate_decisions.jsonl",
}

ROOT = Path(__file__).resolve().parent.parent
PastaDados = next(
    (pasta for pasta in (ROOT / "dados", Path.cwd() / "dados") if pasta.is_dir()),
    None,
)
SAIDA = ROOT / "dashboard" / "dados.js"


def carregar(nome):
    """Lê uma tabela JSONL e informa explicitamente se o arquivo está ausente."""
    if PastaDados is None:
        raise FileNotFoundError(
            "Pasta 'dados' não encontrada. Execute na raiz do projeto "
            "ou coloque os arquivos JSONL em trabalho-final/dados."
        )
    arquivo = PastaDados / ARQUIVOS[nome]
    if not arquivo.is_file():
        raise FileNotFoundError(f"Arquivo obrigatório não encontrado: {arquivo}")
    return pd.read_json(arquivo, lines=True)


def main():
    """Gera os dados locais que o dashboard carrega sem fetch ou servidor."""
    h = carregar("hotels")
    d = carregar("daily_market")
    r = carregar("reviews")
    dec = carregar("rate_decisions")

    d["date"] = pd.to_datetime(d["date"], errors="raise")
    r["stay_date"] = pd.to_datetime(r["stay_date"], errors="raise")
    dec["week_start"] = pd.to_datetime(dec["week_start"], errors="raise")

    d["ym"] = d["date"].dt.strftime("%Y-%m")
    r["ym"] = r["stay_date"].dt.strftime("%Y-%m")
    dec["ym"] = dec["week_start"].dt.strftime("%Y-%m")
    d["ev"] = (d["demand_event"] != "").astype(int)

    mensal = (
        d.groupby(["hotel_id", "ym"], as_index=False)
        .agg(
            receita_quarto=("room_revenue", "sum"),
            quartos_vendidos=("rooms_sold", "sum"),
            quartos_disponiveis=("rooms_available", "sum"),
            noites_evento=("ev", "sum"),
            soma_gap=("rate_gap_pct", "sum"),
            noites=("date", "count"),
        )
    )
    avaliacoes = (
        r.assign(baixa=(r["rating"] <= 2).astype(int))
        .groupby(["hotel_id", "ym"], as_index=False)
        .agg(n=("rating", "size"), soma_nota=("rating", "sum"), n_baixas=("baixa", "sum"))
    )
    decisoes = (
        dec.assign(melhor=(dec["outcome"] == "better").astype(int))
        .groupby(["hotel_id", "ym", "action"], as_index=False)
        .agg(n=("outcome", "size"), melhor=("melhor", "sum"))
    )

    saida = {
        "hoteis": h[["hotel_id", "name", "tier"]]
        .rename(columns={"hotel_id": "id", "name": "nome"})
        .to_dict("records"),
        "mensal": mensal.round(2)
        .rename(columns={"hotel_id": "id"})
        .to_dict("records"),
        "avaliacoes": avaliacoes.rename(columns={"hotel_id": "id"}).to_dict("records"),
        "decisoes": decisoes.rename(columns={"hotel_id": "id", "action": "acao"})
        .to_dict("records"),
    }

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    conteudo = (
        "// Gerado por scripts/gerar_dados_web.py; não edite manualmente.\n"
        "// Dados agregados por hotel e mês; valores são somas e contagens para cálculo ponderado.\n"
        "const DADOS = "
        + json.dumps(saida, separators=(",", ":"))
        + ";"
    )
    SAIDA.write_text(conteudo, encoding="utf-8")

    receita = d["room_revenue"].sum()
    ocupacao = d["rooms_sold"].sum() / d["rooms_available"].sum()
    adr = receita / d["rooms_sold"].sum()
    receita_luxo_2028 = d[
        (d["year"] == 2028) & (d["tier"] == "luxury")
    ]["room_revenue"].sum()

    print(f"dados.js KB: {len(conteudo) / 1024:.1f} | linhas mensal: {len(mensal)}")
    print(f"REF receita total: {receita:.0f}")
    print(f"REF ocupacao: {ocupacao * 100:.2f}%")
    print(f"REF adr ponderado: {adr:.2f} | adr media simples (ERRADO): {d['adr'].mean():.2f}")
    print(
        f"REF nota media: {r['rating'].mean():.3f} "
        f"| 2028 luxury receita: {receita_luxo_2028:.0f}"
    )


if __name__ == "__main__":
    main()
