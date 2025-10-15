import os
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse
import whisper
from pathlib import Path

app = FastAPI()
model = whisper.load_model("base")

# Optional: define a folder to temporarily save uploaded audio
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/", response_class=HTMLResponse)
async def homepage():
    return """
    <html>
        <head>
            <title>Meeting Summarizer</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    background: linear-gradient(135deg, #89f7fe, #66a6ff);
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: center;
                    height: 100vh;
                    margin: 0;
                }
                h2 { color: #fff; }
                form { 
                    background: rgba(255, 255, 255, 0.2); 
                    padding: 20px; 
                    border-radius: 10px; 
                    display: flex;
                    flex-direction: column;
                    gap: 10px;
                }
                input[type="file"] {
                    padding: 5px;
                }
                input[type="submit"] {
                    padding: 8px;
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-weight: bold;
                }
                .result {
                    margin-top: 20px;
                    background: rgba(255, 255, 255, 0.3);
                    padding: 15px;
                    border-radius: 10px;
                    max-width: 600px;
                    color: #000;
                }
            </style>
        </head>
        <body>
            <h2>Upload an audio file to get transcript & summary</h2>
            <form id="uploadForm" action="/api/transcribe" enctype="multipart/form-data" method="post">
                <input type="file" name="file" accept="audio/*" required>
                <input type="submit" value="Transcribe">
            </form>
            <div class="result" id="result"></div>

            <script>
                const form = document.getElementById("uploadForm");
                const resultDiv = document.getElementById("result");

                form.addEventListener("submit", async (e) => {
                    e.preventDefault();
                    const formData = new FormData(form);
                    resultDiv.innerHTML = "Processing... ⏳";
                    const response = await fetch("/api/transcribe", { method: "POST", body: formData });
                    const data = await response.json();
                    resultDiv.innerHTML = `
                        <h3>Filename:</h3> <p>${data.filename}</p>
                        <h3>Transcript:</h3> <p>${data.transcript}</p>
                        <h3>Summary:</h3> <p>${data.summary}</p>
                    `;
                });
            </script>
        </body>
    </html>
    """

@app.post("/api/transcribe")
async def transcribe(file: UploadFile = File(...)):
    audio_path = UPLOAD_DIR / file.filename
    with open(audio_path, "wb") as f:
        f.write(await file.read())

    # Transcribe audio
    result = model.transcribe(str(audio_path))
    transcript = result["text"]

    # Clean up uploaded file
    os.remove(audio_path)

    # For simplicity, use the transcript as summary too
    summary = transcript if transcript.strip() else "No transcript available."

    return {"filename": file.filename, "transcript": transcript, "summary": summary}

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port, reload=True)
