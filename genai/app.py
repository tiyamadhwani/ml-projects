import os
from flask import Flask, render_template, request, Response, stream_with_context
import google.generativeai as genai

app = Flask(__name__)

# Configure Gemini API
genai.configure(api_key="AIzaSyDQSdiQtiMl3pQGlPTLgAdDO1FbqvL7EPA")
model = genai.GenerativeModel("gemini-2.5-flash")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/stream", methods=["POST"])
def stream():
    prompt = request.json.get("prompt", "")
    if not prompt:
        return {"error": "No prompt provided"}, 400

    def generate():
        try:
            response = model.generate_content(prompt, stream=True)
            for chunk in response:
                if chunk.text:
                    # SSE format: data: <content>\n\n
                    yield f"data: {chunk.text}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: Error: {str(e)}\n\n"
            yield "data: [DONE]\n\n"

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


if __name__ == "__main__":
    app.run(debug=True, threaded=True)