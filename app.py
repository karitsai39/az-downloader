import os, re, tempfile, uuid
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
import yt_dlp

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class Req(BaseModel):
    url: str
    fmt: str = "mp4"

@app.get("/", response_class=HTMLResponse)
def read_index():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/api/info")
def info(r: Req):
    url_match = re.search(r'https?://\S+', r.url)
    if not url_match: raise HTTPException(400, "Valid link nahi mila")
    try:
        with yt_dlp.YoutubeDL({"quiet": True, "noplaylist": True, "skip_download": True}) as y:
            d = y.extract_info(url_match.group(0), download=False)
        return {"title": d.get("title"), "thumbnail": d.get("thumbnail"), "platform": d.get("extractor_key")}
    except Exception as e:
        raise HTTPException(400, str(e))

@app.post("/api/download")
def download(r: Req):
    url_match = re.search(r'https?://\S+', r.url)
    if not url_match: raise HTTPException(400, "Valid link nahi mila")
    
    tmp = os.path.join(tempfile.gettempdir(), uuid.uuid4().hex)
    fmt = "bestaudio/best" if r.fmt == "mp3" else "best[ext=mp4]/best"
    opts = {"quiet": True, "noplaylist": True, "format": fmt, "outtmpl": tmp + ".%(ext)s"}
    
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            data = y.extract_info(url_match.group(0), download=True)
            path = y.prepare_filename(data)
        return FileResponse(path, filename=f"azdownloader.{r.fmt}", media_type="application/octet-stream")
    except Exception as e:
        raise HTTPException(500, str(e))
