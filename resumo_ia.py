"""
Resumo com IA
-------------
Extensao do Gestor de Orcamento de Eventos: pega o relatorio numerico ja
calculado por orcamento.py e pede para o modelo da Anthropic (Claude) gerar
um resumo executivo em linguagem natural, pronto para colar num e-mail ou
apresentar ao cliente.

Requer a variavel de ambiente ANTHROPIC_API_KEY configurada com uma chave
valida (gerada em https://console.anthropic.com).

Uso:
    export ANTHROPIC_API_KEY="sua-chave-aqui"
    python resumo_ia.py --arquivo dados_exemplo.csv --receita 120000
"""

import argparse
import os

import anthropic

from orcamento import calcular_totais, carregar_itens, formatar_moeda, gerar_relatorio

MODELO = "claude-sonnet-5"


def montar_prompt(itens, totais, receita_total: float | None) -> str:
    """Monta o prompt com os dados do orcamento para o modelo resumir."""
    linhas_itens = "\n".join(
        f"- {item.categoria} ({item.fornecedor}): orcado {formatar_moeda(item.valor_orcado)}, "
        f"real {formatar_moeda(item.valor_real)}, variacao {item.variacao_percentual:.1f}%"
        for item in itens
    )

    contexto_receita = ""
    if receita_total is not None:
        lucro = receita_total - totais["total_real"]
        margem = (lucro / receita_total * 100) if receita_total else 0.0
        contexto_receita = (
            f"\nReceita do evento: {formatar_moeda(receita_total)}\n"
            f"Resultado financeiro: {formatar_moeda(lucro)} (margem de {margem:.1f}%)"
        )

    return (
        "Voce e um assistente que ajuda produtores de eventos a entender "
        "rapidamente o resultado financeiro de um evento.\n\n"
        "Dados do orcamento por categoria:\n"
        f"{linhas_itens}\n\n"
        f"Total orcado: {formatar_moeda(totais['total_orcado'])}\n"
        f"Total real: {formatar_moeda(totais['total_real'])}"
        f"{contexto_receita}\n\n"
        "Escreva um resumo executivo curto (no maximo 5 frases), em "
        "portugues, em tom profissional, destacando: (1) o resultado geral "
        "do evento, (2) as categorias que mais pesaram no estouro de "
        "orcamento, se houver, e (3) um ponto de atencao para o proximo "
        "evento. Nao repita os numeros linha por linha, va direto ao ponto."
    )


def gerar_resumo_ia(itens, receita_total: float | None = None) -> str:
    """Chama a API da Anthropic e retorna o resumo em texto."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError(
            "Variavel de ambiente ANTHROPIC_API_KEY nao encontrada. "
            "Gere uma chave em https://console.anthropic.com e rode:\n"
            '  export ANTHROPIC_API_KEY="sua-chave-aqui"'
        )

    totais = calcular_totais(itens)
    prompt = montar_prompt(itens, totais, receita_total)

    cliente = anthropic.Anthropic()
    resposta = cliente.messages.create(
        model=MODELO,
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )

    partes_texto = [bloco.text for bloco in resposta.content if bloco.type == "text"]
    return "\n".join(partes_texto).strip()


def main():
    parser = argparse.ArgumentParser(description="Resumo em linguagem natural do orcamento, gerado por IA")
    parser.add_argument("--arquivo", required=True, help="Caminho do CSV com os itens de orcamento")
    parser.add_argument("--receita", type=float, default=None, help="Receita total do evento (opcional)")
    args = parser.parse_args()

    itens = carregar_itens(args.arquivo)

    print(gerar_relatorio(itens, receita_total=args.receita))

    print("\n" + "=" * 60)
    print("RESUMO EXECUTIVO (gerado por IA)")
    print("=" * 60 + "\n")

    try:
        resumo = gerar_resumo_ia(itens, receita_total=args.receita)
        print(resumo)
    except RuntimeError as erro:
        print(str(erro))


if __name__ == "__main__":
    main()
