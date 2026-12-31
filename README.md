# 📊 Parte 2: Microsserviço de Processamento Atômico & Relatórios (Python + Google Cloud Firestore)

> **📌 Continuação da Arquitetura:** Este repositório representa a **segunda etapa (Parte 2)** do ecossistema iniciado na API Gateway em Node.js (`api-node-gateway`). Enquanto o Node.js atua na linha de frente gravando os registros, este microsserviço em **Python** processa as tarefas pendentes de forma atômica, impede duplicidade e entrega relatórios consolidados em JSON.

---

## 💡 Como este projeto ajuda na prática
Em sistemas distribuídos, misturar cadastro rápido com rotinas de processamento e relatórios pesados gera lentidão e risco de falhas. Separando essa responsabilidade neste serviço em Python, o sistema ganha escalabilidade, tolerância a falhas e segurança contra processamento duplicado.

---

## 🏗️ Arquitetura Atual em Produção

```text
[ ETAPA 1: Entrada ]                         [ ETAPA 2: Processamento & Relatórios ]
API Gateway (Node.js)                        Microsserviço Analítico (Python + Gunicorn)
         │                                                   ▲
         ▼ (1. Grava tarefas como 'pendente')                │ (2. Valida x-api-key + Rate Limit)
         └──────────► [ Google Cloud Firestore (NoSQL) ] ────┤ (3. Processa com Transação Atômica)
                                                             │
                                                             ▼ (4. Entrega relatório consolidado)
                                                    [ Gestor / Dashboard ]
```

---

## 📈 Evolução do Projeto: As 3 Etapas (Do Problema ao Resultado)

Este microsserviço passou por **3 evoluções técnicas** desde a sua concepção inicial até a versão blindada em produção:

### Etapa 1: Arquitetura Poliglota e Servidor WSGI de Produção
* **O Problema / Defeito:** Era necessário ler e consolidar os dados gravados pela API Node.js sem criar conflitos no banco e sem depender do servidor embutido do Flask (que não é seguro nem suporta múltiplas conexões simultâneas em nuvem). Além disso, as credenciais do Google Cloud precisavam ficar fora do repositório público.
* **A Solução:** Conectei o Python ao mesmo **Google Cloud Firestore** via `firebase-admin` SDK, carregando a chave da *Service Account* em memória através da variável de ambiente `FIREBASE_CREDENTIALS`. Para suportar tráfego real no Render, configurei o servidor WSGI **Gunicorn** (`gunicorn main:app`) com deploy contínuo pelo GitHub.
* **O Resultado:** Interoperabilidade completa entre Node.js (escrita) e Python (leitura) sobre a mesma fonte de dados na nuvem, rodando a custo zero.

### Etapa 2: Idempotência e Transações Atômicas (Prevenção de Duplicidade)
* **O Problema / Defeito:** Inicialmente, o serviço apenas listava documentos (`/relatorio`). Ao evoluir para processar tarefas pendentes, surgiu um risco crítico de sistemas distribuídos: se duas requisições chegassem ao mesmo tempo ou ocorresse uma nova tentativa automática (*retry*) por falha de rede, o mesmo registro poderia ser processado **duas vezes**.
* **A Solução:** Implementei a rota `/processar` utilizando transações nativas do Firestore (`@firestore.transactional`). Dentro da transação, o sistema lê o documento, verifica se `status == "pendente"` e atualiza para `"processado"` em uma operação única e indivisível.
* **O Resultado:** Garantia real de **idempotência** e controle de concorrência — em testes sucessivos (*retries*), registros já processados são ignorados automaticamente, eliminando duplicações.

### Etapa 3: Blindagem de Segurança (API Key + Rate Limiting)
* **O Problema / Defeito:** As rotas `/relatorio` e `/processar` estavam abertas publicamente na web, permitindo que qualquer pessoa disparasse o processamento em lote ou consumisse toda a cota gratuita de leituras do Firestore.
* **A Solução:** Adicionei duas camadas de proteção direta na aplicação:
  1. **Decorator de Autenticação (`@exigir_api_key`):** Valida a chave secreta enviada no cabeçalho `x-api-key` (ou query string `key`) contra a variável de ambiente `API_SECRET_KEY`, rejeitando acessos sem credencial com HTTP `401 Unauthorized`.
  2. **Rate Limiting (`Flask-Limiter`):** Restringe o tráfego a **15 requisições por minuto por IP**, mitigando ataques de força bruta, robôs e loops acidentais.
* **O Resultado:** Microsserviço protegido contra acessos não autorizados e abuso de requisições, pronto para operar com segurança em ambiente de produção.

---

## 🛠️ Stack e Ferramentas Utilizadas

* **Linguagem & Framework Web:** Python 3 + Flask
* **Servidor de Produção:** Gunicorn (`gunicorn main:app`)
* **Banco de Dados & Concorrência:** Google Cloud Firestore + `@firestore.transactional` (Idempotência)
* **Segurança:** Decorator customizado de `API Key` + `Flask-Limiter` (Rate Limiting)
* **Hospedagem & CI/CD:** Render + GitHub (deploy automático a cada commit na branch `main`)

---

## 🔌 Endpoints Disponíveis

| Método | Rota | Autenticação | Descrição |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Pública | Health check confirmando que o serviço Python blindado está ativo. |
| `GET` / `POST` | `/processar` | Exige `API Key` | Busca tarefas `pendente` e as atualiza para `processado` via transação atômica. |
| `GET` | `/relatorio` | Exige `API Key` | Lê toda a coleção `tarefas` e retorna o total e a lista completa em JSON. |

---

## 🔗 Etapa Anterior do Projeto
* **Parte 1 (Ingestão & Escrita):** Acesse `api-node-gateway` para visualizar a API em Node.js responsável pela entrada e gravação dos dados.
