"""
Gestor de Orcamento de Eventos
------------------------------
Le uma planilha (CSV) com os itens de custo de um evento -- categoria,
fornecedor, valor orcado e valor real -- e gera um relatorio automatico
mostrando onde o orcamento estourou, onde sobrou, e qual o resultado
financeiro final do evento.

Uso:
    python orcamento.py --arquivo dados_exemplo.csv
    python orcamento.py --arquivo dados_exemplo.csv --receita 120000
"""

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path

# Acima desse percentual de estouro, o item entra em alerta no relatorio.
LIMITE_ALERTA_PERCENTUAL = 10.0


@dataclass
class ItemOrcamento:
    categoria: str
    fornecedor: str
    valor_orcado: float
    valor_real: float

    @property
    def variacao(self) -> float:
        """Diferenca em R$ entre o real e o orcado. Positivo = estourou."""
        return self.valor_real - self.valor_orcado

    @property
    def variacao_percentual(self) -> float:
        """Diferenca em % sobre o valor orcado."""
        if self.valor_orcado == 0:
            return 0.0
        return (self.variacao / self.valor_orcado) * 100

    @property
    def estourou(self) -> bool:
        return self.variacao_percentual > LIMITE_ALERTA_PERCENTUAL


def carregar_itens(caminho_csv: str) -> list[ItemOrcamento]:
    """Le o CSV de orcamento e retorna a lista de itens."""
    caminho = Path(caminho_csv)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {caminho_csv}")

    itens = []
    with caminho.open(encoding="utf-8") as f:
        leitor = csv.DictReader(f)
        for linha in leitor:
            itens.append(
                ItemOrcamento(
                    categoria=linha["categoria"].strip(),
                    fornecedor=linha["fornecedor"].strip(),
                    valor_orcado=float(linha["valor_orcado"]),
                    valor_real=float(linha["valor_real"]),
                )
            )
    return itens


def calcular_totais(itens: list[ItemOrcamento]) -> dict:
    """Soma os totais gerais e separa os itens que estouraram o orcamento."""
    total_orcado = sum(item.valor_orcado for item in itens)
    total_real = sum(item.valor_real for item in itens)
    itens_estourados = [item for item in itens if item.estourou]

    return {
        "total_orcado": total_orcado,
        "total_real": total_real,
        "variacao_total": total_real - total_orcado,
        "variacao_total_percentual": (
            (total_real - total_orcado) / total_orcado * 100 if total_orcado else 0.0
        ),
        "itens_estourados": itens_estourados,
    }


def formatar_moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_relatorio(itens: list[ItemOrcamento], receita_total: float | None = None) -> str:
    """Monta o relatorio final em texto, pronto para imprimir ou salvar."""
    totais = calcular_totais(itens)
    linhas = []

    linhas.append("=" * 60)
    linhas.append("RELATORIO DE ORCAMENTO DO EVENTO")
    linhas.append("=" * 60)
    linhas.append("")
    linhas.append(f"{'Categoria':<26}{'Orcado':>13}{'Real':>13}{'Var. %':>8}")
    linhas.append("-" * 60)

    for item in sorted(itens, key=lambda i: i.variacao_percentual, reverse=True):
        alerta = " ⚠" if item.estourou else ""
        linhas.append(
            f"{item.categoria:<26}"
            f"{formatar_moeda(item.valor_orcado):>13}"
            f"{formatar_moeda(item.valor_real):>13}"
            f"{item.variacao_percentual:>7.1f}%{alerta}"
        )

    linhas.append("-" * 60)
    linhas.append(
        f"{'TOTAL':<26}"
        f"{formatar_moeda(totais['total_orcado']):>13}"
        f"{formatar_moeda(totais['total_real']):>13}"
        f"{totais['variacao_total_percentual']:>7.1f}%"
    )
    linhas.append("")

    if totais["itens_estourados"]:
        linhas.append(f"⚠ {len(totais['itens_estourados'])} categoria(s) estouraram mais de {LIMITE_ALERTA_PERCENTUAL:.0f}% do orcado:")
        for item in totais["itens_estourados"]:
            linhas.append(
                f"   - {item.categoria} ({item.fornecedor}): "
                f"{formatar_moeda(item.variacao)} acima do previsto "
                f"({item.variacao_percentual:.1f}%)"
            )
        linhas.append("")
    else:
        linhas.append("✅ Nenhuma categoria estourou o orcamento acima do limite de alerta.")
        linhas.append("")

    if receita_total is not None:
        lucro = receita_total - totais["total_real"]
        margem = (lucro / receita_total * 100) if receita_total else 0.0
        linhas.append("-" * 60)
        linhas.append(f"Receita do evento:{formatar_moeda(receita_total):>36}")
        linhas.append(f"Custo total real:{formatar_moeda(totais['total_real']):>37}")
        linhas.append(f"Resultado financeiro:{formatar_moeda(lucro):>33}")
        linhas.append(f"Margem: {margem:.1f}%")
        linhas.append("")

    return "\n".join(linhas)


def main():
    parser = argparse.ArgumentParser(description="Gestor de Orcamento de Eventos")
    parser.add_argument("--arquivo", required=True, help="Caminho do CSV com os itens de orcamento")
    parser.add_argument("--receita", type=float, default=None, help="Receita total do evento (opcional)")
    parser.add_argument("--saida", default="relatorio_orcamento.txt", help="Arquivo de saida do relatorio")
    args = parser.parse_args()

    itens = carregar_itens(args.arquivo)
    relatorio = gerar_relatorio(itens, receita_total=args.receita)

    print(relatorio)

    Path(args.saida).write_text(relatorio, encoding="utf-8")
    print(f"\nRelatorio tambem salvo em: {args.saida}")


if __name__ == "__main__":
    main()
