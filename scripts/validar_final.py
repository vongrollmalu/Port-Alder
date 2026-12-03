import sqlite3
from pathlib import Path

import nbformat


root = Path(__file__).resolve().parent.parent

print("NOTEBOOKS")
notebook_errors = []
for caminho in sorted((root / "notebooks").glob("*.ipynb")):
    livro = nbformat.read(caminho, as_version=4)
    erros = sum(
        1
        for celula in livro.cells
        if celula.cell_type == "code"
        for saida in celula.get("outputs", [])
        if saida.output_type == "error"
    )
    print(caminho.name, "erros=", erros)
    if erros:
        notebook_errors.append((caminho.name, erros))
if notebook_errors:
    raise RuntimeError(f"Notebooks com saídas de erro: {notebook_errors}")

conexao = sqlite3.connect(root / "banco" / "hoteis.db")
try:
    integridade = conexao.execute("PRAGMA integrity_check").fetchone()[0]
    erros_fk = conexao.execute("PRAGMA foreign_key_check").fetchall()
    fk_reviews_week = sorted(
        (linha[1], linha[3], linha[4])
        for linha in conexao.execute("PRAGMA foreign_key_list(reviews)")
        if linha[2] == "weekly_performance"
    )
    fk_decisions_week = sorted(
        (linha[1], linha[3], linha[4])
        for linha in conexao.execute("PRAGMA foreign_key_list(rate_decisions)")
        if linha[2] == "weekly_performance"
    )
    decision_week_unique = any(
        tuple(
            linha[2]
            for linha in conexao.execute(
                f'PRAGMA index_info("{indice[1]}")'
            )
        ) == ("hotel_id", "week_start")
        for indice in conexao.execute("PRAGMA index_list(rate_decisions)")
        if indice[2] == 1
    )
    chave_semanal_esperada = [
        (0, "hotel_id", "hotel_id"),
        (1, "week_start", "week_start"),
    ]
    print("BANCO integridade=", integridade)
    print("BANCO chaves estrangeiras=", len(erros_fk))
    print("BANCO FK reviews-semana=", fk_reviews_week)
    print("BANCO FK decisões-semana=", fk_decisions_week)
    print("BANCO decisão única por semana=", decision_week_unique)
    if integridade != "ok":
        raise sqlite3.DatabaseError(f"Falha em integrity_check: {integridade}")
    if erros_fk:
        raise sqlite3.DatabaseError(f"Registros com chaves estrangeiras inválidas: {erros_fk[:5]}")
    if fk_reviews_week != chave_semanal_esperada:
        raise sqlite3.DatabaseError(
            "A FK composta reviews (hotel_id, week_start) para "
            "weekly_performance está ausente ou incorreta."
        )
    if fk_decisions_week != chave_semanal_esperada:
        raise sqlite3.DatabaseError(
            "A FK composta rate_decisions (hotel_id, week_start) para "
            "weekly_performance está ausente ou incorreta."
        )
    if not decision_week_unique:
        raise sqlite3.DatabaseError(
            "rate_decisions não tem unicidade por hotel_id e week_start."
        )
finally:
    conexao.close()
