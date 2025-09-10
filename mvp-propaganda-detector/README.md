# Propaganda Detection System - MVP Demo

**Minimum Viable Product demonstrating automated propaganda detection with AI-powered explanations**

This MVP validates the core concepts from our production architecture plan, proving that semantic propaganda detection works at scale with real accuracy metrics.

## Start-Up Guide

### Prerequisites
- Python 3.8+
- 8GB+ RAM recommended
- **Optional**: Ollama for AI explanations

### Installation & Setup
```bash
# 1. Install dependencies
pip install sentence-transformers gradio numpy sqlite3 pandas requests

# 2. Optional: Install Ollama for LLM explanations
# macOS: Download from https://ollama.ai or use homebrew
brew install ollama
ollama pull llama3.11

# 3. Run the system
python3 propaganda_detector.py
```

### Basic Usage
```bash
# Run demo with built-in test cases
python3 propaganda_detector.py

# Analyze specific text
python3 propaganda_detector.py --text "COVID vaccines contain microchips for tracking"

# Get JSON output for integration
python3 propaganda_detector.py --text "Climate change is a hoax" --json
```

## MVP Performance Results

**Validation Results (4/4 test cases correct):**
- **Dominion voting machines**: DETECTED (79.7% confidence)
- **COVID vaccine microchips**: DETECTED (85.7% confidence)  
- **Climate change hoax**: DETECTED (86.5% confidence)
- **Neutral weather comment**: CORRECTLY IGNORED (0.0% confidence)

**⚡ Performance Metrics:**
- **Accuracy**: 100% on test cases
- **Processing Speed**: 3-6 seconds per analysis
- **Database**: 43 curated propaganda narratives
- **LLM Integration**: Working with Llama 3.1

## Current MVP Functionality

### What the MVP Demonstrates

**✅ Core Detection Pipeline:**
- Semantic embedding generation (all-mpnet-base-v2)
- Cross-encoder reranking for precision
- Multi-layer confidence scoring
- Real-time narrative matching

**✅ Advanced Features Already Implemented:**
- **Dual-encoder + cross-encoder architecture** (production-grade)
- **LRU caching** for performance optimization
- **LLM integration** with Ollama (Llama 3.1)
- **Template fallback** when LLM unavailable
- **Confidence thresholding** with detailed metrics
- **JSON API** for programmatic access

**✅ Database & Storage:**
- SQLite with pre-computed embeddings
- 43 real propaganda narratives across categories
- Automatic embedding caching and storage
- Performance timing and confidence breakdowns

### What's Working Right Now

```python
# Example API usage
from propaganda_detector import PropagandaDetector

detector = PropagandaDetector(use_llm=True)
result = detector.analyze("Dominion machines flipped votes")

print(f"Propaganda: {result.propaganda_detected}")      # True
print(f"Confidence: {result.confidence:.1%}")           # 79.7%
print(f"Category: {result.matched_narratives[0].category}")  # election_fraud
print(f"Processing: {result.processing_time_ms:.1f}ms") # 5849.5ms
print(f"Explanation: {result.explanation}")             # LLM-generated analysis
```


### Architecture Maturity Levels

**MVP Demonstrates (Proof of Concept)**
- Core semantic matching works
- LLM explanations are high quality
- Cross-encoder reranking improves accuracy
- Template fallback ensures reliability
- JSON API enables integration

**Production Adds (Scale & Reliability):**
- 230x more propaganda narratives
- Multi-language detection and translation
- Live evidence updates from fact-checkers
- Graph database for narrative relationships
- <300ms response times with optimization
- Human-in-the-loop active learning
- Enterprise monitoring and alerting

### Technical Architecture Comparison

**MVP Tech Stack:**
```python
mvp_stack = {
    "models": "SentenceTransformer + CrossEncoder + Ollama",
    "database": "SQLite (single file)",
    "embedding": "all-mpnet-base-v2 (768-dim)",
    "narratives": "43 static entries",
    "languages": "English only",
    "deployment": "Local Python script"
}
```

**Production Tech Stack:**
```python
production_stack = {
    "models": "Llama 3.1 (8B/70B) + Qwen2.5 + DeBERTa + bge-m3",
    "database": "PostgreSQL + Neo4j + FAISS + Redis",
    "embedding": "Multilingual with cross-encoder reranking",
    "narratives": "10,000+ with real-time ETL updates",
    "languages": "50+ with translation pipeline",
    "deployment": "Microservices + vLLM + monitoring"
}
```


This MVP validates:

- **Technical feasibility** of semantic propaganda detection
- **Accuracy potential** with proper training data
- **LLM integration** for contextual explanations  
- **Performance scalability** with optimization
- **User experience** quality for explanations

## Demo

![MVP Demo Screenshot](screenshots/mvp_demo_1.png)

*Live demo showing the Gradio web interface detecting election fraud propaganda with 79.7% confidence, including detailed JSON output with matched narratives, confidence breakdown, and processing timings.*

