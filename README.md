# 📊 Gestor de Orçamento de Eventos

Script em Python que automatiza algo que eu fazia manualmente em planilha há
anos como produtor de eventos: comparar o orçamento previsto com o gasto
real por categoria (fornecedores, buffet, decoração, estrutura etc.) e gerar
um relatório apontando onde o evento estourou o orçamento e qual o
resultado financeiro final.

Este é o primeiro projeto do meu portfólio de transição para tecnologia e
IA — a ideia é evoluir esse mesmo problema real em passos: primeiro
automação pura em Python, depois integração com IA, depois um sistema
multiagente completo.

## 🎯 Problema que resolve

Na produção de eventos, controlar orçado x realizado por categoria é
manual, repetitivo e sujeito a erro — geralmente feito em planilha, item por
item. Este script lê os dados de um CSV e devolve, em segundos, um
relatório claro: quais categorias estouraram o orçamento, por quanto, e
qual a margem final do evento.

## 🛠️ Tecnologias

- Python 3 (biblioteca padrão apenas — `csv`, `dataclasses`, `argparse`,
  `pathlib`)
- Sem dependências externas — roda em qualquer instalação Python 3.10+

## ▶️ Como rodar

```bash
git clone https://github.com/gubaralho/gestor-orcamento-eventos.git
cd gestor-orcamento-eventos
python orcamento.py --arquivo dados_exemplo.csv --receita 120000
```

Parâmetros:

| Parâmetro   | Obrigatório | Descrição                                              |
|-------------|:-----------:|----------------------------------------------------------|
| `--arquivo` | Sim         | Caminho do CSV com os itens de orçamento                 |
| `--receita` | Não         | Receita total do evento, para calcular a margem final    |
| `--saida`   | Não         | Nome do arquivo de relatório gerado (padrão: `relatorio_orcamento.txt`) |

### Formato do CSV de entrada

```csv
categoria,fornecedor,valor_orcado,valor_real
Som e Iluminacao,Lumen Producoes,15000,16200
Buffet,Sabor & Arte Catering,22000,21500
```

## 📋 Exemplo de saída

```
============================================================
RELATORIO DE ORCAMENTO DO EVENTO
============================================================

Categoria                        Orcado         Real  Var. %
------------------------------------------------------------
Decoracao                   R$ 9.500,00 R$ 11.800,00   24.2% ⚠
Som e Iluminacao           R$ 15.000,00 R$ 16.200,00    8.0%
...
------------------------------------------------------------
TOTAL                      R$ 97.500,00 R$ 99.400,00    1.9%

⚠ 1 categoria(s) estouraram mais de 10% do orcado:
   - Decoracao (Flor de Lis Eventos): R$ 2.300,00 acima do previsto (24.2%)

------------------------------------------------------------
Receita do evento:                       R$ 120.000,00
Custo total real:                         R$ 99.400,00
Resultado financeiro:                     R$ 20.600,00
Margem: 17.2%
```

## 🤖 Resumo executivo com IA

Além do relatório numérico, o projeto agora conta com `resumo_ia.py`, que
usa a API da Anthropic (Claude) para gerar um resumo executivo em
linguagem natural a partir dos mesmos dados — pronto para colar num e-mail
ou apresentar ao cliente, sem precisar interpretar a tabela manualmente.

### Configuração

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="sua-chave-aqui"   # gerada em console.anthropic.com
```

### Uso

```bash
python resumo_ia.py --arquivo dados_exemplo.csv --receita 120000
```

Isso imprime o relatório numérico normal e, em seguida, um resumo gerado
pelo modelo, algo como:

> *"O evento fechou com margem de 17,2%, dentro do saudável para o setor.
> O maior ponto de atenção foi a categoria Decoração, que estourou 24% do
> orçado — vale renegociar esse contrato ou revisar o escopo no próximo
> evento. As demais categorias ficaram controladas ou até abaixo do
> previsto, como Marketing."*

## 🚀 Próximos passos

- [x] Integrar uma API de LLM para gerar automaticamente um resumo em
      linguagem natural do relatório
- [ ] Classificar despesas não categorizadas automaticamente via IA
- [ ] Evoluir para um assistente conversacional que responde perguntas
      sobre o orçamento do evento

## 👤 Autor

**Gustavo Miani Santos** — produtor de eventos em transição para
tecnologia e IA, cursando MBA em Engenharia de IA e Sistemas Multiagentes
na FIAP.
[GitHub](https://github.com/gubaralho)
