from flask import Flask, request, Response, stream_with_context
import requests
import json
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# models (need to install ollama with the model to use a model)
# "deepseek-r1"
# "gpt-oss"

# need to run ollama server to use the models
# command: ollama serve

OLLAMA_URL = "http://localhost:11434/api/generate"
@app.route("/chat", methods=["GET", "POST"])
def chat():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        prompt = data.get("q", "Hello!")
    else:  # GET
        prompt = request.args.get("q", "Hello!")

    print(prompt)

    def generate():
        url = "http://localhost:11434/api/generate"
        # payload = {"model": "gpt-oss", "prompt": prompt}
        payload = {"model": "deepseek-r1", "prompt": prompt}

        with requests.post(url, json=payload, stream=True) as r:
            for line in r.iter_lines():
                # if line:
                #     output = line.decode('utf-8')
                #     output_json = json.loads(output)
                #     yield f"data: {output_json['response']}\n\n"

                if line:
                    output = json.loads(line.decode("utf-8"))
                    if "response" in output:
                        # Escape multi-line properly
                        message = output["response"]
                        # Prefix each line with 'data: ' and end with \n\n
                        sse_message = "data: " + message.replace("\n", "\ndata: ") + "\n\n"
                        yield sse_message

    return Response(stream_with_context(generate()), mimetype="text/event-stream")


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

# on client run below command to get response from deepseek
# curl -X POST http://192.168.1.102:5000/ask -H "Content-Type: application/json" -d '{"prompt": "how are you?"}'
# or open app.html to access the model via web portal
