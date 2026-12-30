import os
import json
from flask import Flask, jsonify
import firebase_admin
from firebase_admin import credentials, firestore

app = Flask(__name__)

# Lê a chave JSON da variável de ambiente
cred_dict = json.loads(os.environ.get("FIREBASE_CREDENTIALS"))
cred = credentials.Certificate(cred_dict)
firebase_admin.initialize_app(cred)

db = firestore.client()

@app.route("/", methods=["GET"])
def health_check():
    return jsonify({"status": "Microsservico Python conectado ao Firestore!"})

@app.route("/relatorio", methods=["GET"])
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
def processar_pendentes():
    docs = db.collection("tarefas").where("status", "==", "pendente").stream()
    processados = []

    @firestore.transactional
    def atualizar_atomico(transaction, doc_ref):
        snapshot = doc_ref.get(transaction=transaction)
        # Só atualiza se o status ainda for 'pendente' dentro da transação
        if snapshot.exists and snapshot.to_dict().get("status") == "pendente":
            transaction.update(doc_ref, {"status": "processado"})
            return True
        return False

    for doc in docs:
        transaction = db.transaction()
        if atualizar_atomico(transaction, doc.reference):
            processados.append(doc.id)

    return jsonify({
        "mensagem": "Processamento atomico concluido!",
        "ids_processados": processados,
        "total": len(processados)
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
