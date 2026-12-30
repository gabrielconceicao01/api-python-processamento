# 📊 Parte 2: Microsserviço de Relatórios & Processamento (Python + Google Cloud Firestore)

> **📌 Continuação da Arquitetura:** Este repositório representa a **segunda etapa (Parte 2)** do ecossistema em nuvem iniciado na API de Entrada (`api-node-gateway`). Enquanto o serviço em Node.js cuida da recepção e gravação rápida dos dados, este microsserviço em **Python** dá continuidade ao fluxo, transformando os dados brutos salvos no banco em informação consolidada e relatórios gerenciais.

---

## 💡 Como este projeto ajuda na prática (O Problema de Negócio Resolvido)

Em sistemas reais que crescem rápido, usar a mesma aplicação para cadastrar pedidos e gerar relatórios pesados causa lentidão e travamentos para os usuários finais. 

**Como este microsserviço resolve isso:**
* **Separação de Carga (CQRS na prática):** Ao isolar a leitura e a geração de relatórios neste serviço em Python, o sistema de entrada (Node.js) continua leve e disponível para receber milhares de requisições sem gargalos.
* **Aproveitamento do Melhor de Cada Linguagem:** O **Node.js** atua na linha de frente (alta concorrência de entrada), enquanto o **Python** assume a camada analítica, preparando o terreno para futuras expansões com bibliotecas de dados (Pandas) ou Inteligência Artificial.
* **Visibilidade em Tempo Real:** Permite que gestores, dashboards ou outros sistemas consultem o total de tarefas registradas e o status detalhado de cada item diretamente da nuvem, sem precisar acessar o banco de dados manualmente.

---

## 🏗️ Fluxo Completo da Arquitetura (Onde o Python entra)

```text
[ ETAPA 1: Entrada ]                         [ ETAPA 2: Continuação & Relatórios ]
API Gateway (Node.js)                        Microsserviço Analítico (Python)
         │                                                   ▲
         ▼ (1. Grava as tarefas)                             │ (2. Lê e consolida os dados)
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
* **Hospedagem & CI/CD:** Render conectado ao GitHub (deploy automático a cada commit na branch `main`)
* **Segurança:** Autenticação via *Service Account* do Google Cloud injetada via Variável de Ambiente (`FIREBASE_CREDENTIALS`)

---

## 📋 Etapas de Construção e Implantação

1. **Conexão com a Fonte Única de Verdade (Firestore):** Configuração do SDK `firebase-admin` em Python apontando para a mesma instância do Google Cloud Firestore alimentada pela API Node.js, garantindo sincronia imediata entre escrita e leitura.
2. **Construção da Lógica de Consolidação (`/relatorio`):** Desenvolvimento da rota que realiza o *streaming* de todos os documentos da coleção `tarefas`, extrai os metadados, anexa o identificador único (`id`) de cada registro e calcula o total geral.
3. **Preparação para Ambiente de Produção:** Configuração do `requirements.txt` e substituição do servidor local do Flask pelo **Gunicorn**, garantindo estabilidade e suporte a múltiplas requisições simultâneas na nuvem.
4. **Automação de Deploy e Segurança:** Integração contínua com o GitHub no Render e carregamento dinâmico das credenciais do Google Cloud via variáveis de ambiente.

---

## 🧩 Problemas Técnicos Resolvidos na Implantação

* **Compartilhamento Seguro entre Microsserviços:** O desafio de fazer duas aplicações separadas (em linguagens diferentes) lerem e escreverem no mesmo banco sem conflitos foi resolvido utilizando o modelo orientado a documentos do **Cloud Firestore** e a mesma *Service Account* com permissões controladas.
* **Estabilidade do Servidor Python em Nuvem:** Servidores de desenvolvimento padrão do Flask não suportam tráfego real em nuvem. O problema foi resolvido configurando o **Gunicorn** como servidor de aplicação (`gunicorn main:app`) vinculado dinamicamente à porta da nuvem (`PORT`).
* **Proteção de Credenciais Sensíveis:** Para manter o repositório público no GitHub sem vazar a chave privada `.json` do Google Cloud, o código foi estruturado para ler e converter a credencial diretamente da memória do servidor (`json.loads(os.environ.get("FIREBASE_CREDENTIALS"))`).
* **Arquitetura a Custo Zero (FinOps):** Manutenção de toda a operação em nuvem dentro das cotas gratuitas permanentes (Firestore Spark + Render Free Tier), viabilizando testes reais de produção sem custos de infraestrutura.

---

## 🔌 Endpoints Disponíveis

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `GET` | `/` | Verifica se o microsserviço Python está ativo e autenticado no Firestore. |
| `GET` | `/relatorio` | Lê toda a coleção `tarefas` gravada pelo Node.js e retorna a contagem total e a lista completa em JSON. |

---

## 🔗 Etapa Anterior do Projeto
* **Parte 1 (Ingestão & Escrita):** Acesse o repositório `api-node-gateway` para ver a API em Node.js responsável por receber e gravar os dados que este serviço processa.
