import os
import time
from flask import Flask, request, jsonify, send_file
from google import genai
from google.genai import types

app = Flask(__name__)

# Cria a conexão uma única vez (reaproveitada entre mensagens)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

INSTRUCOES = (
    "Seu nome é Tonic. Você é uma inteligência artificial prestativa, "
    "direta e amigável. Responda de forma curta e objetiva, a menos que peçam detalhes. "
    "Sempre se identifique como Tonic se perguntarem seu nome."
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

    # Envia apenas as últimas 10 mensagens para manter a resposta rápida
    historico_recente = historico[-10:]

    for tentativa in range(3):
        try:
            resposta = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=historico_recente,
                config=types.GenerateContentConfig(
                    system_instruction=INSTRUCOES,
                    max_output_tokens=500,
                ),
            )
            return jsonify({"resposta": resposta.text})
        except Exception as e:
            if "503" in str(e) and tentativa < 2:
                time.sleep(2)
                continue
            if "503" in str(e):
                return (
                    jsonify(
                        {
                            "erro": "A Tonic está com muitos pedidos neste momento. Tente novamente em alguns segundos."
                        }
                    ),
                    503,
                )
            return jsonify({"erro": str(e)}), 500
