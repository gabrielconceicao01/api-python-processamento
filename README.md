# 📊 Parte 2: Microsserviço de Relatórios & Processamento Atômico (Python + Google Cloud Firestore)

> **📌 Continuação da Arquitetura:** Este repositório representa a **segunda etapa (Parte 2)** do ecossistema em nuvem iniciado na API de Entrada (`api-node-gateway`). Enquanto o serviço em Node.js cuida da recepção e gravação rápida dos dados, este microsserviço em **Python** dá continuidade ao fluxo, processando tarefas pendentes de forma atômica e entregando relatórios gerenciais consolidados.

---

## 💡 Como este projeto ajuda na prática (O Problema de Negócio Resolvido)

Em sistemas reais que crescem rápido, usar a mesma aplicação para cadastrar pedidos, processar filas e gerar relatórios pesados causa lentidão, gargalos e risco de processamento duplicado.

**Como este microsserviço resolve isso:**
* **Separação de Carga (CQRS na prática):** Ao isolar o processamento e a geração de relatórios neste serviço em Python, o sistema de entrada (Node.js) continua leve e disponível para receber requisições sem travamentos.
* **Idempotência e Processamento Seguro (Transações Atômicas):** Na rota `/processar`, o serviço utiliza transações nativas do Firestore (`@firestore.transactional`) para ler e alterar o status de `pendente` para `processado` de forma indivisível. Isso evita condições de corrida (*race conditions*) e duplicidade caso ocorram tentativas repetidas (*retries*) ou acessos simultâneos.
* **Visibilidade em Tempo Real:** Permite que gestores, dashboards ou outros sistemas consultem o total de tarefas registradas e o status atualizado de cada item diretamente da nuvem.

---

## 🏗️ Fluxo Completo da Arquitetura (Onde o Python entra)

```text
[ ETAPA 1: Entrada ]                         [ ETAPA 2: Processamento & Relatórios ]
API Gateway (Node.js)                        Microsserviço Analítico (Python)
         │                                                   ▲
         ▼ (1. Grava tarefas como 'pendente')                │ (2. Processa atomicamente e lê dados)
         └──────────► [ Google Cloud Firestore (NoSQL) ] ────┘
                                                             │
                                                             ▼ (3. Entrega o relatório JSON)
                                                    [ Gestor / Dashboard ]
```

---

## 🛠️ Tecnologias e Ferramentas Utilizadas

* **Linguagem & Framework Web:** Python 3 + Flask
* **Servidor WSGI de Produção:** Gunicorn (`gunicorn main:app`)
* **Banco de Dados Compartilhado:** Google Cloud Firestore (via `firebase-admin` SDK para Python)
* **Controle de Concorrência:** Firestore Transactions (`@firestore.transactional`) para garantia de idempotência
* **Hospedagem & CI/CD:** Render conectado ao GitHub (deploy automático a cada commit na branch `main`)
* **Segurança:** Autenticação via *Service Account* do Google Cloud injetada via Variável de Ambiente (`FIREBASE_CREDENTIALS`)

---

## 📋 Etapas de Construção e Implantação

1. **Conexão com a Fonte Única de Verdade (Firestore):** Configuração do SDK `firebase-admin` em Python apontando para a mesma instância do Google Cloud Firestore alimentada pela API Node.js, garantindo sincronia imediata entre escrita e leitura.
2. **Processamento Atômico de Tarefas (`/processar`):** Implementação de rotina transacional que filtra registros com `status == "pendente"` e atualiza o estado de forma atômica, impedindo processamento duplicado em caso de falha de rede ou concorrência.
3. **Consolidação de Relatórios (`/relatorio`):** Desenvolvimento da rota que realiza o *streaming* de todos os documentos da coleção `tarefas`, anexa os IDs únicos e retorna o total geral e os dados estruturados.
4. **Preparação para Ambiente de Produção:** Configuração do `requirements.txt` e substituição do servidor local do Flask pelo **Gunicorn**, garantindo estabilidade na nuvem.
5. **Automação de Deploy e Segurança:** Integração contínua com o GitHub no Render e carregamento dinâmico das credenciais do Google Cloud via variáveis de ambiente.

---

## 🧩 Problemas Técnicos Resolvidos na Implantação

* **Prevenção de Duplicidade em Cenários de Retry (Idempotência):** Para evitar que duas requisições simultâneas processem o mesmo registro no banco NoSQL, foi aplicada a camada transacional do Firestore (`@firestore.transactional`), garantindo que a leitura e a mudança de status ocorram como uma operação única e segura.
* **Compartilhamento Seguro entre Microsserviços:** Integração entre serviços escritos em linguagens diferentes (Node.js e Python) compartilhando a mesma coleção e a mesma *Service Account* com permissões controladas.
* **Estabilidade do Servidor Python em Nuvem:** Uso do **Gunicorn** (`gunicorn main:app`) vinculado dinamicamente à porta da nuvem (`PORT`) no lugar do servidor de desenvolvimento do Flask.
* **Proteção de Credenciais Sensíveis:** Carregamento da chave privada `.json` do Google Cloud diretamente da memória do servidor (`json.loads(os.environ.get("FIREBASE_CREDENTIALS"))`), sem expor segredos no histórico do Git.

---

## 🔌 Endpoints Disponíveis

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `GET` | `/` | Verifica se o microsserviço Python está ativo e autenticado no Firestore. |
| `GET` / `POST` | `/processar` | Busca tarefas com status `pendente` e as marca como `processado` usando transação atômica. |
| `GET` | `/relatorio` | Lê toda a coleção `tarefas` e retorna a contagem total e a lista completa em JSON. |

---

## 🔗 Etapa Anterior do Projeto
* **Parte 1 (Ingestão & Escrita):** Acesse o repositório `api-node-gateway` para ver a API em Node.js responsável por receber e gravar os dados que este serviço processa.
