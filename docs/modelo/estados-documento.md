```mermaid
stateDiagram-v2
    [*] --> enviado : enviar

    enviado --> extraindo_texto : iniciar_processamento
    extraindo_texto --> fragmentando : texto_extraido
    fragmentando --> gerando_embeddings : trechos_gerados
    gerando_embeddings --> disponivel : embeddings_indexados

    extraindo_texto --> falha : falhar_extracao
    fragmentando --> falha : falhar_fragmentacao
    gerando_embeddings --> falha : falhar_embeddings

    falha --> extraindo_texto : reprocessar [tentativas < 3]

    disponivel --> [*] : remover
    falha --> [*] : remover
```
