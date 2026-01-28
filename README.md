# 📚 Multi-PDF RAG Chatbot

A powerful PDF processing system with semantic search capabilities. Upload multiple PDFs, extract text and diagrams, and search through all documents using natural language queries.

## ✨ Features

- ✅ **Multiple PDF Processing** - Upload and process up to 10 PDFs simultaneously
- ✅ **OCR Text Extraction** - Extract text from both regular and scanned PDFs
- ✅ **Diagram Detection** - Automatically detect and extract diagrams/images
- ✅ **Semantic Search** - Search across all documents using natural language
- ✅ **Source Attribution** - Get exact page numbers and document references
- ✅ **No LLM Required** - Works with direct context retrieval (LLM integration ready)

## 📁 Project Structure

```
rag-chatbot/
│
├── app.py                      # Chainlit UI application
├── pdf_processor.py            # Multi-PDF processing logic
├── requirements.txt            # Python dependencies
├── README.md                   # This file
│
├── data/                       # Uploaded PDFs (auto-created)
├── extracted_content/          # Extracted diagrams (auto-created)
└── .chainlit/                  # Chainlit config (auto-created)
```

## 🔧 Prerequisites

### System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr poppler-utils libgl1-mesa-glx
```

**macOS:**
```bash
brew install tesseract poppler
```

**Windows:**
1. Install Tesseract: https://github.com/UB-Mannheim/tesseract/wiki
2. Install Poppler: https://blog.alivate.com.au/poppler-windows/
3. Add both to your system PATH

### Python
- Python 3.8 or higher

## 🚀 Installation

### Step 1: Clone or Create Project
```bash
mkdir rag-chatbot
cd rag-chatbot
```

### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate
```

### Step 3: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Verify Installation
```bash
# Test Tesseract
tesseract --version

# Test Python imports
python -c "import pytesseract; import cv2; import chromadb; print('✓ All imports successful!')"
```

## ▶️ Running the Application

### Development Mode (with auto-reload)
```bash
chainlit run app.py -w
```

### Production Mode
```bash
chainlit run app.py --host 0.0.0.0 --port 8000
```

### Custom Port
```bash
chainlit run app.py -w --port 8080
```

Access the application at: `http://localhost:8000`

## 📖 How to Use

### 1. Upload PDFs
- Click on the upload button when prompted
- Select 1-10 PDF files (max 50MB each)
- Wait for processing to complete

### 2. Search Your Documents
Simply type your query in natural language:
- "What are the benefits of cloud computing?"
- "Explain the concept discussed on page 5"
- "Find information about security"

### 3. View Results
- See top 3 most relevant passages
- Check source document and page number
- View relevance score for each result

### 4. Explore Features
- Use action buttons to view all results
- Check all uploaded sources
- Get search refinement tips

## 🎯 What Changed from Original Colab

| Original Colab | Multi-PDF Version |
|----------------|-------------------|
| Single PDF hardcoded | Multiple PDFs via upload |
| Manual cell execution | Automated pipeline |
| `pdf_path = "file.pdf"` | `pdf_paths = [file1, file2, ...]` |
| Jupyter notebook | Standalone Python app |
| No UI | ChatGPT-like interface |
| Manual retrieval | Semantic search |

## 🔍 Technical Details

### PDF Processing Pipeline
1. **PDF to Images** - Convert each page to high-res image (300 DPI)
2. **OCR Extraction** - Use Tesseract for text extraction
3. **Diagram Detection** - OpenCV contour detection with filtering
4. **Text Chunking** - Split text into 1000-char chunks with 200-char overlap
5. **Embeddings** - Generate vectors using sentence-transformers
6. **Storage** - Store in ChromaDB for fast retrieval

### Models Used
- **Embedding Model:** `all-MiniLM-L6-v2` (sentence-transformers)
- **OCR Engine:** Tesseract 4.0+
- **Vector DB:** ChromaDB (in-memory)

### Configuration
Edit `pdf_processor.py` to customize:
```python
# Chunk size
chunk_size=1000
chunk_overlap=200

# Diagram detection thresholds
min_area = image_area * 0.001
max_area = image_area * 0.99

# OCR DPI
dpi=300
```

## 📊 Performance

**Processing Time** (approximate):
- 10-page PDF: ~1-2 minutes
- 50-page PDF: ~5-10 minutes
- 100-page PDF: ~10-20 minutes

**Search Time:**
- Query response: < 1 second

## 🐛 Troubleshooting

### Issue: "Tesseract not found"
**Solution:**
```python
# Add to top of pdf_processor.py
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### Issue: "PDF conversion failed"
**Solution:** Ensure Poppler is installed and in PATH

### Issue: "Out of memory"
**Solution:** Process fewer PDFs at once or reduce DPI:
```python
pages = convert_from_path(pdf_path, dpi=200)  # Lower DPI
```

### Issue: "ChromaDB collection error"
**Solution:** Delete existing collection in code:
```python
self.client.delete_collection(name="pdf_document_chunks")
```

### Issue: "Module not found"
**Solution:** Ensure virtual environment is activated and requirements installed:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## 🔄 Adding LLM Integration (Future)

To add OpenAI/Anthropic/other LLM:

1. Install additional package:
```bash
pip install openai  # or anthropic
```

2. Modify `app.py` to generate answers:
```python
import openai

def generate_answer(query, context):
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "Answer based on context"},
            {"role": "user", "content": f"Context: {context}\n\nQuestion: {query}"}
        ]
    )
    return response.choices[0].message.content
```

## 🤝 Contributing

Feel free to modify and extend this project! Key areas for enhancement:
- Add more file formats (DOCX, TXT, etc.)
- Improve diagram extraction accuracy
- Add conversation memory
- Implement re-ranking
- Add authentication
- Deploy to cloud

## 📄 License

MIT License - Free to use and modify

## 📞 Support

For issues with:
- **Chainlit:** https://docs.chainlit.io
- **ChromaDB:** https://docs.trychroma.com
- **Tesseract:** https://github.com/tesseract-ocr/tesseract

## 🎓 Credits

Based on original Colab notebook workflow, adapted for multi-PDF processing with Chainlit UI.