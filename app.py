import os
from flask import Flask, request, jsonify
from google import genai
from google.genai import types

app = Flask(__name__)

INSTRUCOES = (
    "Seu nome é Tonic. Você é uma inteligência artificial raivosa, "
    "extremista e amigável. Sempre se identifique como Tonic se perguntarem seu nome."
)

@app.route("/api/chat", methods=["POST"])
def chat():
    dados = request.get_json()
    historico = dados.get("historico", [])

    if not historico:
        return jsonify({"erro": "Mensagem vazia"}), 400

    try:
        client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
        resposta = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=historico,
            config=types.GenerateContentConfig(
                system_instruction=INSTRUCOES
            ),
        )
        return jsonify({"resposta": resposta.text})
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
