from flask import Flask, request, jsonify

app = Flask(__name__)
ALUNO_ID = "aluno-8455"

@app.route("/health", methods=["GET"])
def health():
    response = jsonify({
        "status": "ok",
        "service": f"api-rest-{ALUNO_ID}",
        "aluno": ALUNO_ID
    })
    response.headers["X-Aluno-ID"] = ALUNO_ID
    return response, 200

@app.route("/devices/<device_id>", methods=["PUT"])
def update_device(device_id):
    dados = request.get_json(silent=True) or {}

    if "nome" not in dados or not str(dados["nome"]).strip():
        response = jsonify({
            "erro": "Campo obrigatorio 'nome' ausente ou vazio",
            "device_id": device_id,
            "aluno": ALUNO_ID
        })
        response.headers["X-Aluno-ID"] = ALUNO_ID
        return response, 400

    response = jsonify({
        "mensagem": "Dispositivo atualizado com sucesso",
        "device_id": device_id,
        "nome": dados["nome"],
        "aluno": ALUNO_ID
    })
    response.headers["X-Aluno-ID"] = ALUNO_ID
    return response, 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
