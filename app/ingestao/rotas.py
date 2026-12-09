"""Rotas da ingestão: recebem o pedido, chamam o serviço e devolvem o código HTTP.

A rota não fala com o banco nem com os extratores: só com o serviço.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException, Request, Response, UploadFile

from app.ingestao.modelo import Documento, TransicaoInvalidaError
from app.ingestao.repositorio import RepositorioDocumentosSQLite
from app.ingestao.servico import DocumentoNaoEncontradoError, ServicoIngestao, TipoNaoSuportadoError

rotas = APIRouter(prefix="/documentos", tags=["documentos"])


# PRONTO: monta o serviço com o banco e a pasta de dados da aplicação.
def servico(request: Request) -> ServicoIngestao:
    estado = request.app.state
    return ServicoIngestao(RepositorioDocumentosSQLite(estado.caminho_banco), Path(estado.pasta_dados))


# PRONTO: o JSON de um documento, como o contrato define.
def como_json(documento: Documento) -> dict:
    return {
        "id": documento.id,
        "titulo": documento.titulo,
        "tipo": documento.tipo,
        "situacao": documento.situacao.value,
        "tentativas": len(documento.tentativas),
        "motivo_falha": documento.motivo_falha,
        "trechos": len(documento.trechos),
    }


# TODO 6 — as rotas das user stories "Enviar documento" e "Acompanhar situação".
# Por quê: é por elas que o Curador usa a ingestão.
# POST /documentos: recebe o arquivo (UploadFile) e chama servico(request).enviar(nome, bytes);
#   devolve como_json(documento) com 201; TipoNaoSuportadoError vira HTTPException 415.
# GET /documentos: devolve a lista com como_json de cada documento.
# Escreva aqui as duas funções, com @rotas.post("", status_code=201) e @rotas.get("").
@rotas.post("", status_code=201)
async def enviar(request: Request, arquivo: UploadFile) -> dict:
    try: return como_json(servico(request).enviar(arquivo.filename or "", await arquivo.read()))
    except TipoNaoSuportadoError as erro: raise HTTPException(status_code=415, detail=str(erro)) from erro


@rotas.get("")
def listar(request: Request) -> list[dict]:
    return [como_json(documento) for documento in servico(request).listar()]


# AULA 7 — não mexa hoje. As rotas de reprocessar e remover:
# POST /documentos/{id}/reprocessar: 200 + documento; 404 se não existe; 409 se não pode.
# DELETE /documentos/{id}: 204; 404 se não existe; 409 se não pode.

# POST
# TODO 10 — reprocessar um documento com falha (RF16).
@rotas.post("/{id}/reprocessar")
def reprocessar(request: Request, id: int) -> dict:
    try: return como_json(servico(request).reprocessar(id))
    except DocumentoNaoEncontradoError as erro: raise HTTPException(status_code=404, detail=str(erro)) from erro
    except TransicaoInvalidaError as erro: raise HTTPException(status_code=409, detail=str(erro)) from erro


# DELETE
# TODO 12 — remover um documento (RF17).
@rotas.delete("/{id}", status_code=204)
def remover(request: Request, id: int) -> Response:
    try: servico(request).remover(id)
    except DocumentoNaoEncontradoError as erro: raise HTTPException(status_code=404, detail=str(erro)) from erro
    except TransicaoInvalidaError as erro: raise HTTPException(status_code=409, detail=str(erro)) from erro
    return Response(status_code=204)