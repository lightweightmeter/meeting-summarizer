from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse
import whisper
import os

app = FastAPI()
model = whisper.load_model("base")

@app.get("/", response_class=HTMLResponse)
async def homepage():
    return """
    <html>
        <head>
            <title>Meeting Summarizer</title>
            <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap" rel="stylesheet">
            <style>
                body { font-family: 'Roboto', sans-serif; margin: 0; padding: 0; background: #f0f2f5; display: flex; justify-content: center; align-items: center; min-height: 100vh; }
                .container { background: #fff; padding: 40px; border-radius: 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.1); max-width: 600px; width: 100%; }
                h1 { text-align: center; color: #333; margin-bottom: 30px; }
                form { text-align: center; }
                input[type=file] { margin: 20px 0; padding: 10px; border-radius: 6px; border: 1px solid #ccc; width: 100%; }
                input[type=submit] { background: #4CAF50; color: white; padding: 12px 25px; border: none; border-radius: 6px; cursor: pointer; font-weight: 500; }
                input[type=submit]:hover { background: #45a049; }
                .result { margin-top: 30px; background: #f9f9f9; padding: 20px; border-radius: 10px; }
                h3 { color: #555; margin-bottom: 10px; }
                pre { background: #e9ecef; padding: 15px; border-radius: 8px; white-space: pre-wrap; word-wrap: break-word; }
                a { display: inline-block; margin-top: 20px; text-decoration: none; color: #007BFF; font-weight: 500; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Meeting Summarizer</h1>
                <form action="/api/transcribe" enctype="multipart/form-data" method="post">
                    <input type="file" name="file" accept="audio/*" required>
                    <br>
                    <input type="submit" value="Transcribe & Summarize">
                </form>
            </div>
        </body>
    </html>
    """

@app.post("/api/transcribe", response_class=HTMLResponse)
async def transcribe(file: UploadFile = File(...)):
    audio_path = f"temp_{file.filename}"
    with open(audio_path, "wb") as f:
        f.write(await file.read())

    result = model.transcribe(audio_path)
    transcript = result["text"]
    os.remove(audio_path)

    # For now, summary is same as transcript
    summary = transcript

    return f"""
    <html>
        <head>
            <title>Meeting Summarizer - Result</title>
            <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap" rel="stylesheet">
            <style>
                body {{ font-family: 'Roboto', sans-serif; margin: 0; padding: 0; background: #f0f2f5; display: flex; justify-content: center; align-items: center; min-height: 100vh; }}
                .container {{ background: #fff; padding: 40px; border-radius: 12px; box-shadow: 0 8px 24px rgba(0,0,0,0.1); max-width: 700px; width: 100%; }}
                h1 {{ text-align: center; color: #333; margin-bottom: 30px; }}
                .result {{ background: #f9f9f9; padding: 25px; border-radius: 10px; margin-bottom: 20px; }}
                h3 {{ color: #555; margin-bottom: 10px; }}
                pre {{ background: #e9ecef; padding: 15px; border-radius: 8px; white-space: pre-wrap; word-wrap: break-word; }}
                a {{ display: inline-block; margin-top: 20px; text-decoration: none; color: #007BFF; font-weight: 500; }}
                a:hover {{ text-decoration: underline; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Transcript & Summary</h1>
                <div class="result">
                    <h3>Transcript:</h3>
                    <pre>{transcript}</pre>
                </div>
                <div class="result">
                    <h3>Summary:</h3>
                    <pre>{summary}</pre>
                </div>
                <a href="/">⬅ Upload another file</a>
            </div>
        </body>
    </html>
    """
