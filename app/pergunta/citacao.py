"""Citação da fonte (RF07): de onde veio cada parte da resposta."""

from app.pergunta.modelo import Citacao, TrechoEncontrado

# Quantos caracteres do trecho aparecem na citação.
LIMITE_RESUMO = 80


# AULA 8 — TODO 17 (Citar a fonte): a regra 5.
# Uma Citacao para cada trecho, na mesma ordem, com documento, título, ordem e texto.
# O mesmo trecho (mesmo documento e mesma ordem) aparece uma vez só.
# Nenhum trecho: lista vazia.
def citar(trechos: list[TrechoEncontrado]) -> list[Citacao]:
    vistos = set()
    resultado = []
    for t in trechos:
        chave = (t.documento_id, t.ordem)
        if chave not in vistos:
            vistos.add(chave)
            resultado.append(Citacao(t.documento_id, t.titulo, t.ordem, t.texto))
    return resultado


# AULA 8 — TODO 18 (Citar a fonte): como a citação aparece para o Usuário.
# Formato:  receitas.pdf, trecho 3: "começo do texto…"
# O começo do texto tem no máximo LIMITE_RESUMO caracteres e não corta palavra;
# se o texto foi cortado, termina com "…". Texto curto aparece inteiro, sem "…".
def formatar(citacao: Citacao) -> str:
    texto = citacao.texto
    if len(texto) > LIMITE_RESUMO:
        texto = texto[:LIMITE_RESUMO].rsplit(" ", 1)[0] + "…"
    return f'{citacao.titulo}, trecho {citacao.ordem}: "{texto}"'
