import os
from flask import Flask, request, jsonify, send_file
from google import genai
from google.genai import types

app = Flask(__name__)

INSTRUCOES = (
    "Seu nome é Tonic. Você é uma inteligência artificial prestativa, "
    "direta e amigável. Sempre se identifique como Tonic se perguntarem seu nome."
)

@app.route("/")
def home():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for caminho in ("public/index.html", "index.html"):
        arquivo = os.path.join(base_dir, caminho)
        if os.path.exists(arquivo):
            return send_file(arquivo)
    return "Arquivo index.html não encontrado no repositório.", 404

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
