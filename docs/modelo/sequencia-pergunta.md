# Diagrama de sequência: fazer uma pergunta (aula 8)

Caso de uso: **Fazer pergunta**. Quem desenha: o dono do card Conversar pela tela, na prática 2, sem IA.

## A pergunta dando certo (vem pronto)

1. O **Usuário** digita a pergunta na tela (**:pagina.html**, app/pagina.html) e envia.
2. A tela pede `POST /sessoes/{id}/perguntas` às rotas (**:rotas**, app/pergunta/rotas.py).
3. As rotas chamam `perguntar(id, texto)` no **:ServicoPergunta** (app/pergunta/servico_pergunta.py).
4. O serviço pede `buscar_sessao(id)` ao **:RepositorioConversa** (app/pergunta/repositorio.py), que devolve a sessão.
5. O serviço pede `buscar(texto)` à **:BuscaPalavraChave** (app/pergunta/busca.py).
6. A busca pede `trechos_disponiveis()` ao repositório, que devolve os trechos; a busca devolve até 3 trechos ao serviço.
7. O serviço pede `citar(trechos)` ao módulo **citacao** (app/pergunta/citacao.py), que devolve as citações.
8. O serviço pede `registrar(...)` ao repositório: sessão, pergunta, resposta e citações.
9. O serviço devolve a resposta às rotas, as rotas devolvem 201 à tela, e a tela mostra a resposta e as fontes ao Usuário.

## A parte de vocês

1. Um participante para cada objeto em negrito: `actor` para o Usuário, `participant` para os outros.
2. Uma seta para cada frase: "pede" ou "chama" é seta cheia (`->>`); "devolve" é tracejada (`-->>`).
3. Os `alt`: leiam as regras do slide "O que o código precisa respeitar", uma a uma. A regra muda o que acontece numa pergunta? Se muda, um `alt` no ponto do texto onde ela acontece.

Ver o desenho: copie o bloco abaixo em https://mermaid.live, ou abra este arquivo no GitHub depois do push.

```mermaid

sequenceDiagram
    actor U as Usuário
    participant T as :pagina.html
    participant R as :rotas
    participant S as :ServicoPergunta
    participant Repo as :RepositorioConversa
    participant B as :BuscaPalavraChave
    participant C as :citacao
    participant DB as :Banco de Dados

    Note over U,DB: ABERTURA DA APLICAÇÃO (RF01)

    U->>T: Acessa a página
    T->>R: Solicitar abertura de sessão
    R->>S: iniciar_sessao()
    S->>Repo: criar_sessao()
    Repo->>DB: Salvar nova sessão
    DB-->>Repo: Sessão criada
    Repo-->>S: sessão
    S-->>R: sessão + saudação
    R-->>T: 201 + sessão + saudação
    T-->>U: Exibe saudação do chatbot

    Note over U,DB: ENVIO DE PERGUNTA

    U->>T: Digita pergunta e envia
    T->>R: POST /sessoes/{id}/perguntas
    R->>S: perguntar(id, texto)
    S->>Repo: buscar_sessao(id)
    Repo->>DB: Consultar sessão
    DB-->>Repo: Resultado da consulta

    alt Sessão não existe (RF06)
        Repo-->>S: null
        S-->>R: 404 - Sessão não encontrada
        R-->>T: 404
        T-->>U: Exibe erro
        Note over S,DB: Não registra pergunta nem resposta

    else Sessão existe
        Repo-->>S: sessão

        alt Sessão encerrada (mais de 30 min sem mensagem) (RF18)
            S->>Repo: criar_sessao()
            Repo->>DB: Salvar nova sessão
            DB-->>Repo: Sessão criada
            Repo-->>S: nova sessão
            Note over S,Repo: Pergunta será vinculada à nova sessão
        else Sessão ativa
            Note over S,Repo: Continua na sessão existente
        end

        Note over S,DB: REGISTRO DA PERGUNTA (RF09, RF10)

        S->>Repo: registrar_pergunta(sessão, texto)
        Repo->>DB: Salvar pergunta na sessão
        DB-->>Repo: Pergunta registrada
        Repo-->>S: confirmação

        Note over S,DB: BUSCA DE TRECHOS (RF06)

        S->>B: buscar(texto)
        B->>Repo: trechos_disponiveis()
        Repo->>DB: Consultar documentos e trechos
        DB-->>Repo: trechos disponíveis
        Repo-->>B: trechos

        B->>B: Identificar palavras correspondentes
        B->>B: Ordenar por quantidade de palavras encontradas
        B->>B: Selecionar até 3 trechos
        B-->>S: trechos encontrados

        alt Nenhum trecho encontrado
            S->>S: Definir resposta = "não encontrei"
            S->>Repo: registrar_resposta(sessão, resposta)
            Repo->>DB: Salvar resposta
            DB-->>Repo: Resposta registrada
            Repo-->>S: confirmação

            S-->>R: "não encontrei"
            R-->>T: 201 + resposta
            T-->>U: Exibe resposta sem citações

        else Trechos encontrados
            Note over S,C: GERAÇÃO DE CITAÇÕES (RF07)

            S->>C: citar(trechos)
            C->>C: Identificar documento de cada trecho
            C->>C: Identificar trecho correspondente
            C-->>S: citações

            S->>S: Montar resposta com citações

            Note over S,DB: REGISTRO DA RESPOSTA (RF09, RF10)

            S->>Repo: registrar_resposta(sessão, resposta, citações)
            Repo->>DB: Salvar resposta e citações
            DB-->>Repo: Dados registrados
            Repo-->>S: confirmação

            S-->>R: resposta + citações
            R-->>T: 201 + resposta + fontes
            T-->>U: Exibe resposta e respectivas citações
        end
    end

    Note over T,DB: HISTÓRICO E EXIBIÇÃO (RF01, RF07, RNF07)
    Note over T,DB: Cada resposta é exibida com suas próprias citações

    Note over U,DB: EVOLUÇÃO DO BANCO DE DADOS (RF09)
    U->>T: Aplicação recebe nova versão
    T->>R: Executar atualização do banco
    R->>DB: Executar migration
    DB->>DB: Criar nova tabela
    Note over DB: Preservar documentos e dados existentes
    DB-->>R: Migration concluída
    R-->>T: Atualização concluída

```
