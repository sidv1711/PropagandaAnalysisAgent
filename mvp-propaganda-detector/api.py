from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import re

from propaganda_detector import PropagandaDetector, DetectionResult

app = FastAPI(title="MVP Propaganda Detector API")
detector = PropagandaDetector()


class AnalyzeRequest(BaseModel):
    text: str


def result_to_dict(r: DetectionResult) -> Dict[str, Any]:
    return {
        "propaganda_detected": r.propaganda_detected,
        "confidence": r.confidence,
        "matched_narratives": [
            {
                "narrative_id": m.narrative_id,
                "similarity_score": m.similarity_score,
                "matched_narrative": m.matched_narrative,
                "category": m.category,
                "key_entities": m.key_entities,
                "confidence": m.confidence,
            }
            for m in r.matched_narratives
        ],
        "explanation": r.explanation,
        "processing_time_ms": r.processing_time_ms,
        "timings": r.timings,
        "confidence_breakdown": r.confidence_breakdown,
    }


@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    res = detector.analyze(req.text)
    return result_to_dict(res)

@app.get("/ui", response_class=HTMLResponse)
def ui():
    return """
<!doctype html>
<html>
<head>
  <meta charset=\"utf-8\" />
  <title>MVP Propaganda Detector</title>
  <style>
    body { font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; margin: 2rem; }
    .card { max-width: 900px; margin: auto; padding: 1.5rem; border: 1px solid #ddd; border-radius: 8px; }
    pre { background: #f7f7f7; padding: 1rem; border-radius: 6px; overflow: auto; }
    .row { margin: 0.75rem 0; }
    button { padding: 0.6rem 1rem; }
    input[type=number] { width: 90px; }
    textarea { width: 100%; min-height: 8rem; }
    .hint { color: #666; font-size: 0.9rem; }
  </style>
  <script>
  async function submitForm(ev){
    ev.preventDefault();
    const text = document.getElementById('text').value.trim();
    const file = document.getElementById('file').files[0];
    const maxseg = document.getElementById('maxseg').value;
    if(!text && !file){ alert('Paste text or choose a .txt file'); return; }

    let res;
    if(text){
      res = await fetch('/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
      });
    } else {
      const fd = new FormData();
      fd.append('file', file);
      fd.append('max_segments', maxseg);
      res = await fetch('/analyze-file', { method: 'POST', body: fd });
    }
    const json = await res.json();
    document.getElementById('out').textContent = JSON.stringify(json, null, 2);
  }
  </script>
  </head>
<body>
  <div class=\"card\">
    <h2>MVP Propaganda Detector</h2>
    <form onsubmit=\"submitForm(event)\"> 
      <div class=\"row\"> 
        <label>Paste text:</label>
        <textarea id=\"text\" placeholder=\"Paste text here or upload a .txt file below\"></textarea>
      </div>
      <div class=\"row\"> 
        <label>Upload .txt document: <input id=\"file\" type=\"file\" accept=\".txt\" /></label> 
      </div> 
      <div class=\"row\"> 
        <label>Max segments (for file uploads): <input id=\"maxseg\" type=\"number\" min=\"1\" max=\"50\" value=\"10\" /></label> 
      </div> 
      <div class=\"row\"> 
        <button type=\"submit\">Analyze</button> 
      </div> 
    </form>
    <h3>Result</h3>
    <pre id=\"out\">{}</pre>
  </div>
</body>
</html>
"""


def _simple_segments(text: str, max_segments: int) -> List[str]:
    # Split by paragraphs first
    parts = [p.strip() for p in re.split(r"\n\n+", text) if p.strip()]
    # If too few, split by sentences
    segs: List[str] = []
    for p in parts:
        if len(segs) >= max_segments:
            break
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", p) if len(s.strip()) > 20]
        if len(sentences) <= 2:
            segs.append(p)
        else:
            segs.extend(sentences[: min(3, len(sentences))])
        if len(segs) >= max_segments:
            break
    if not segs:
        segs = [text.strip()]
    return segs[:max_segments]


@app.post("/analyze-file")
async def analyze_file(file: UploadFile = File(...), max_segments: int = Form(10)):
    if not file.filename.lower().endswith('.txt'):
        return JSONResponse(status_code=400, content={"error": "Only .txt files are supported in MVP."})
    raw = await file.read()
    if len(raw) > 2 * 1024 * 1024:  # 2MB limit
        return JSONResponse(status_code=413, content={"error": "File too large (max 2MB)."})
    try:
        text = raw.decode('utf-8', errors='ignore')
    except Exception:
        return JSONResponse(status_code=400, content={"error": "Could not decode file as UTF-8."})

    segs = _simple_segments(text, int(max_segments))
    results = [detector.analyze(s) for s in segs]
    # Choose overall by max confidence
    best = max(results, key=lambda r: r.confidence if r else 0.0)
    return {
        "filename": file.filename,
        "segments": [{"text": segs[i][:400], **result_to_dict(results[i])} for i in range(len(results))],
        "overall": {
            "propaganda_detected": best.propaganda_detected,
            "confidence": best.confidence,
            "top_narratives": [m.matched_narrative for m in best.matched_narratives],
        }
    }


