import os
from flask import Flask, jsonify
from google.cloud import storage

app = Flask(__name__)
storage_client = storage.Client()

@app.route("/", methods=["GET"])
def health_check():
    return jsonify({"status": "Microsservico Python ativo!"})

@app.route("/arquivos", methods=["GET"])
def listar_arquivos():
    bucket_name = os.environ.get("BUCKET_NAME")
    blobs = storage_client.list_blobs(bucket_name)
    arquivos = [blob.name for blob in blobs]
    return jsonify({"arquivos_no_bucket": arquivos})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
