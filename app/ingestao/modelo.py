"""Modelo da ingestão: o Documento e a máquina de estados dele.

Cada seta do diagrama de estados (docs/modelo/estados-documento.md) vira um
método aqui. Uma seta que não existe no diagrama vira TransicaoInvalidaError.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

LIMITE_DE_TENTATIVAS = 3


class Situacao(str, Enum):
    """As 6 situações do contrato. O valor é o texto que a API devolve."""

    ENVIADO = "enviado"
    EXTRAINDO_TEXTO = "extraindo_texto"
    FRAGMENTANDO = "fragmentando"
    GERANDO_EMBEDDINGS = "gerando_embeddings"
    DISPONIVEL = "disponivel"
    FALHA = "falha"


# Caminho feliz, na ordem do diagrama: cada situação e a seguinte.
PROXIMA = {
    Situacao.EXTRAINDO_TEXTO: Situacao.FRAGMENTANDO,
    Situacao.FRAGMENTANDO: Situacao.GERANDO_EMBEDDINGS,
    Situacao.GERANDO_EMBEDDINGS: Situacao.DISPONIVEL,
}

# Etapas de processamento: de qualquer uma delas o documento pode falhar.
EM_PROCESSAMENTO = set(PROXIMA)


class TransicaoInvalidaError(Exception):
    """Pediram uma mudança de situação que o diagrama de estados não tem."""


@dataclass
class Trecho:
    ordem: int
    texto: str


@dataclass
class Tentativa:
    data_hora: datetime
    resultado: str = "em andamento"  # "em andamento", "sucesso" ou "falha"
    motivo_falha: str | None = None


@dataclass
class Documento:
    titulo: str
    tipo: str  # "pdf" ou "html"
    caminho: str = ""
    id: int | None = None
    situacao: Situacao = Situacao.ENVIADO
    trechos: list[Trecho] = field(default_factory=list)
    tentativas: list[Tentativa] = field(default_factory=list)

    @property
    def motivo_falha(self) -> str | None:
        """Motivo da última tentativa, se ela falhou."""
        return self.tentativas[-1].motivo_falha if self.tentativas else None

    # TODO 1 — iniciar e avancar: as setas do caminho feliz do diagrama de estados.
    # Por quê: a regra de "o que pode acontecer e em que ordem" fica num lugar só.
    # iniciar: só a partir de ENVIADO; registra uma Tentativa nova e vai para EXTRAINDO_TEXTO.
    # avancar(nova): só para a próxima etapa (use PROXIMA); ao chegar a DISPONIVEL,
    #   a última tentativa termina com resultado "sucesso".
    # Qualquer outra mudança: raise TransicaoInvalidaError.
    def iniciar(self) -> None:
        if self.situacao != Situacao.ENVIADO: raise TransicaoInvalidaError("só documento enviado inicia")
        self.tentativas.append(Tentativa(data_hora=datetime.now())); self.situacao = Situacao.EXTRAINDO_TEXTO

    def avancar(self, nova: Situacao) -> None:
        if PROXIMA.get(self.situacao) != nova: raise TransicaoInvalidaError(f"{self.situacao.value} não vai para {nova.value}")
        self.situacao = nova
        if nova == Situacao.DISPONIVEL: self.tentativas[-1].resultado = "sucesso"

    # TODO 2 — falhar: a seta de qualquer etapa de processamento para FALHA.
    # Por quê: o Curador precisa ver por que um documento não ficou disponível.
    # Só de uma etapa EM_PROCESSAMENTO; vai para FALHA e a última tentativa fica
    # com resultado "falha" e o motivo. Fora disso: raise TransicaoInvalidaError.
    def falhar(self, motivo: str) -> None:
        if self.situacao not in EM_PROCESSAMENTO: raise TransicaoInvalidaError("só falha durante o processamento")
        self.situacao = Situacao.FALHA
        self.tentativas[-1].resultado, self.tentativas[-1].motivo_falha = "falha", motivo

    # TODO 7 — pode_reprocessar: a guarda [tentativas com falha < 3] (regras 1 e 3).
    def pode_reprocessar(self) -> bool:
        falhas = sum(1 for tentativa in self.tentativas if tentativa.resultado == "falha")
        return self.situacao == Situacao.FALHA and falhas < LIMITE_DE_TENTATIVAS

    # TODO 8 — reenviar: a seta FALHA -> ENVIADO (regras 2 e 4).
    # As tentativas anteriores ficam guardadas; a nova é criada pelo iniciar().
    def reenviar(self) -> None:
        if not self.pode_reprocessar():
            raise TransicaoInvalidaError("só documento em falha, com menos de 3 tentativas, pode ser reprocessado")
        self.situacao = Situacao.ENVIADO
        self.trechos = []