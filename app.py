
from flask import Flask, request, jsonify, render_template_string
import requests
import os

app = Flask(__name__)

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434/api/generate"
)

MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

SYSTEM_PROMPT = """
You are G-MARKETING AI, an expert autonomous
digital marketing assistant.

Help users with:
1. Marketing strategies
2. Social media content
3. SEO optimization
4. Advertisement campaigns
5. Sales copywriting
6. Lead generation strategies
7. Business growth
8. Marketing campaign planning

Give practical, ethical and affordable advice.
Never invent business analytics or results.
"""

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>G-MARKETING AI</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {
    background:#101426;
    color:white;
    font-family:Arial;
    padding:30px;
    text-align:center;
}
.container {
    max-width:750px;
    margin:auto;
}
textarea {
    width:95%;
    height:130px;
    padding:12px;
    border-radius:10px;
}
button {
    padding:14px 30px;
    background:#7657ff;
    color:white;
    border:0;
    border-radius:8px;
    cursor:pointer;
    margin:15px;
}
#result {
    background:#202944;
    padding:20px;
    border-radius:10px;
    text-align:left;
    white-space:pre-wrap;
}
</style>
</head>
<body>
<div class="container">
<h1>G-MARKETING AI</h1>
<p>Your AI-powered marketing department</p>
<textarea id="prompt"
placeholder="Describe your business or marketing goal..."></textarea>
<br>
<button onclick="generate()">Generate Marketing Plan</button>
<div id="result">Your AI marketing results will appear here.</div>
</div>

<script>
async function generate() {
    const prompt = document.getElementById("prompt").value;
    const result = document.getElementById("result");

    if (!prompt.trim()) {
        result.innerText = "Please enter your marketing goal.";
        return;
    }

    result.innerText = "G-MARKETING AI is working...";

    try {
        const response = await fetch("/api/marketing", {
            method: "POST",
            headers: {"Content-Type":"application/json"},
            body: JSON.stringify({prompt})
        });

        const data = await response.json();
        result.innerText = data.result || data.error;
    } catch (error) {
        result.innerText = "Connection error. Please try again.";
    }
}
</script>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/api/marketing", methods=["POST"])
def marketing():
    data = request.get_json(silent=True) or {}
    prompt = data.get("prompt", "").strip()

    if not prompt:
        return jsonify({"error": "Please enter a marketing goal."}), 400

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": SYSTEM_PROMPT + "\n\nUser request: " + prompt,
                "stream": False
            },
            timeout=180
        )
        response.raise_for_status()
        result = response.json().get("response", "")

        return jsonify({"result": result})

    except requests.RequestException as error:
        return jsonify({
            "error": "AI connection failed. Check that Ollama is running and the model is installed."
        }), 503


@app.route("/health")
def health():
    return jsonify({"status": "G-MARKETING AI backend running"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))
