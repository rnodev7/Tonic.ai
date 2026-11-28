import os
from flask import Flask, request, Response, stream_with_context, send_file
from google import genai
from google.genai import types

app = Flask(__name__)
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
        return Response("Erro: Mensagem vazia.", status=400, mimetype="text/plain")

    historico_recente = historico[-6:]

    def gerar():
        try:
            stream = client.models.generate_content_stream(
                model="gemini-3.8-flash",
                contents=historico_recente,
                config=types.GenerateContentConfig(
                    system_instruction=INSTRUCOES,
                    max_output_tokens=500,
                ),
            )
            for chunk in stream:
                if chunk.text:
                    yield chunk.text
        except Exception as e:
            erro_texto = str(e)
            if "503" in erro_texto:
                yield "\n\nalguem ja arrecadou todos os caracois e camaroes do tonic tente arrecadar mais tarde"
            elif "429" in erro_texto or "RESOURCE_EXHAUSTED" in erro_texto:
                yield "\n\na que pena luis ja arrecadou todos os caracois e camaroes que eu tenho disponivel tente mais tarde"
            else:
                yield f"\n\nErro: {erro_texto}"

    return Response(stream_with_context(gerar()), mimetype="text/plain")
