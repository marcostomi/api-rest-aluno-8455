import json, os
from flask import Flask, request, jsonify

app = Flask(__name__)
ALUNO_ID = "aluno-8455"
RESUMO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resumo_8455.json")

@app.after_request
def header_aluno(resp):
    resp.headers["X-Aluno-ID"] = ALUNO_ID
    return resp

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": f"api-rest-{ALUNO_ID}", "aluno": ALUNO_ID}), 200

@app.route("/devices/<device_id>", methods=["PUT"])
def update_device(device_id):
    dados = request.get_json(silent=True) or {}
    if "nome" not in dados or not str(dados["nome"]).strip():
        return jsonify({"erro": "Campo obrigatorio 'nome' ausente ou vazio",
                        "device_id": device_id, "aluno": ALUNO_ID}), 400
    return jsonify({"mensagem": "Dispositivo atualizado com sucesso", "device_id": device_id,
                    "nome": dados["nome"], "aluno": ALUNO_ID}), 200

@app.route("/resumo", methods=["GET"])
def resumo():
    if not os.path.exists(RESUMO):
        return jsonify({"erro": "resumo ainda nao gerado", "aluno": ALUNO_ID}), 404
    with open(RESUMO) as f:
        return jsonify(json.load(f)), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
