import os
import json
from functools import wraps
from flask import Flask, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import firebase_admin
from firebase_admin import credentials, firestore

app = Flask(__name__)

# Rate Limiting: máximo de 15 requisições por minuto por IP
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["15 per minute"],
    storage_uri="memory://"
)

# Lê a chave JSON da variável de ambiente
cred_dict = json.loads(os.environ.get("FIREBASE_CREDENTIALS"))
cred = credentials.Certificate(cred_dict)
firebase_admin.initialize_app(cred)

db = firestore.client()

# Decorator de autenticação por API Key
def exigir_api_key(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        chave_recebida = request.headers.get("x-api-key") or request.args.get("key")
        chave_correta = os.environ.get("API_SECRET_KEY")
        if not chave_correta or chave_recebida != chave_correta:
            return jsonify({"erro": "Acesso negado: API Key invalida ou ausente."}), 401
        return f(*args, **kwargs)
    return decorated

@app.route("/", methods=["GET"])
def health_check():
    return jsonify({"status": "Microsservico Python seguro (RateLimit + API Key) ativo!"})

@app.route("/relatorio", methods=["GET"])
@exigir_api_key
def gerar_relatorio():
    docs = db.collection("tarefas").stream()
    lista = []
    for doc in docs:
        item = doc.to_dict()
        item["id"] = doc.id
        lista.append(item)
    return jsonify({
        "total_tarefas": len(lista),
        "dados": lista
    })

@app.route("/processar", methods=["POST", "GET"])
@exigir_api_key
def processar_pendentes():
    docs = db.collection("tarefas").where("status", "==", "pendente").stream()
    processados = []

    @firestore.transactional
    def atualizar_atomico(transaction, doc_ref):
        snapshot = doc_ref.get(transaction=transaction)
        if snapshot.exists and snapshot.to_dict().get("status") == "pendente":
            transaction.update(doc_ref, {"status": "processado"})
            return True
        return False

    for doc in docs:
        transaction = db.transaction()
        if atualizar_atomico(transaction, doc.reference):
            processados.append(doc.id)

    return jsonify({
        "mensagem": "Processamento atomico seguro concluido!",
        "ids_processados": processados,
        "total": len(processados)
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
