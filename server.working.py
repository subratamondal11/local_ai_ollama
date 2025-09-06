from flask import Flask, request, Response, stream_with_context
import requests
import json
from flask_cors import CORS


app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

OLLAMA_URL = "http://localhost:11434/api/generate"

@app.route('/ask', methods=['POST'])
def ask_ollama():
    try:
        data = request.get_json()
        if not data or "prompt" not in data:
            return Response("Invalid request: 'prompt' is required.", status=400, mimetype="text/plain")

        prompt = data["prompt"]

        response = requests.post(OLLAMA_URL, json={"model": "deepseek-r1", "prompt": prompt}, stream=True)

        if response.status_code != 200:
            return Response(f"Error from DeepSeek: {response.status_code}\n{response.text}", status=500, mimetype="text/plain")

        # Stream response to client in real-time
        def generate():
            for line in response.iter_lines():
                if line:
                    try:
                        json_data = json.loads(line.decode("utf-8"))
                        yield json_data.get("response", "") + " "  # Add space to separate words
                    except json.JSONDecodeError:
                        continue

        return Response(stream_with_context(generate()), mimetype="text/plain")

    except Exception as e:
        return Response(f"Internal Server Error: {str(e)}", status=500, mimetype="text/plain")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

# on client run below command to get response from deepseek
# curl -X POST http://192.168.1.102:5000/ask -H "Content-Type: application/json" -d '{"prompt": "how are you?"}'