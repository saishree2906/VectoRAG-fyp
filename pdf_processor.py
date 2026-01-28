"""
Multi-PDF Processor with STRICT retrieval
NO hallucinations
PDF-first enforcement
Optimized for question-answer retrieval using multi-qa-MiniLM-L6-cos-v1
"""

import os
import re
from typing import Dict, List

# 🔴 FORCE Tesseract path FIRST
os.environ["TESSDATA_PREFIX"] = r"C:\Users\New\AppData\Local\Programs\Tesseract-OCR\tessdata"
os.environ["PATH"] += r";C:\Users\New\AppData\Local\Programs\Tesseract-OCR"

import pytesseract
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Users\New\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"
)

import fitz  # PyMuPDF
from PIL import Image

import chromadb
from chromadb.utils import embedding_functions
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter


class MultiPDFProcessor:
    """
    STRICT Multi-PDF processor
    - OCR + Diagram extraction (basic)
    - Vector DB storage
    - Hallucination-free retrieval
    - PDF-first enforcement
    """

    def __init__(self):
        print("Initializing Multi-PDF Processor (STRICT MODE, QA-Optimized)...")

        # ✅ Use multi-qa-MiniLM for better QA retrieval accuracy
        self.model = SentenceTransformer("multi-qa-MiniLM-L6-cos-v1")

        self.client = chromadb.Client()
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="multi-qa-MiniLM-L6-cos-v1"
        )

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )

        self.all_extracted_text: Dict[str, Dict[int, str]] = {}
        self.all_extracted_diagrams: Dict[str, Dict[int, List[str]]] = {}
        self.all_chunks = []
        self.collection = None

        print("✓ Initialization complete")

    # =========================================================
    # PDF PROCESSING
    # =========================================================

    def process_single_pdf(self, pdf_path: str, dpi: int = 300):
        pdf_name = os.path.basename(pdf_path)
        pdf = fitz.open(pdf_path)

        pages = []
        for page in pdf:
            mat = fitz.Matrix(dpi / 72, dpi / 72)
            pix = page.get_pixmap(matrix=mat)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            pages.append(img)

        pdf.close()

        extracted_text = {}
        extracted_diagrams = {}

        output_dir = f"extracted_content/{pdf_name.replace('.pdf','')}"
        os.makedirs(output_dir, exist_ok=True)

        for idx, img in enumerate(pages):
            page_num = idx + 1
            text = pytesseract.image_to_string(img)
            extracted_text[page_num] = text

            # Diagrams can be filled in later if needed
            extracted_diagrams[page_num] = []

        return extracted_text, extracted_diagrams

    def create_chunks_from_text(self, extracted_text_by_page: Dict, source_name: str):
        documents = []
        for page, text in extracted_text_by_page.items():
            documents.append({
                "page_content": text,
                "metadata": {"page": page, "source": source_name}
            })

        chunks = []
        for doc in documents:
            split_docs = self.text_splitter.create_documents(
                [doc["page_content"]],
                metadatas=[doc["metadata"]],
            )
            chunks.extend(split_docs)

        return chunks

    def store_in_vectordb(self):
        if not self.all_chunks:
            return False

        self.collection = self.client.get_or_create_collection(
            name="pdf_document_chunks",
            embedding_function=self.embedding_function,
        )

        ids = [f"chunk_{i}" for i in range(len(self.all_chunks))]
        texts = [c.page_content for c in self.all_chunks]
        embeddings = self.model.encode(texts)

        self.collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings.tolist(),
            metadatas=[c.metadata for c in self.all_chunks],
        )

        return True

    def process_multiple_pdfs(self, pdf_paths: List[str]) -> bool:
        for pdf_path in pdf_paths:
            pdf_name = os.path.basename(pdf_path)
            text, diagrams = self.process_single_pdf(pdf_path)

            self.all_extracted_text[pdf_name] = text
            self.all_extracted_diagrams[pdf_name] = diagrams

            chunks = self.create_chunks_from_text(text, pdf_name)
            self.all_chunks.extend(chunks)

        return self.store_in_vectordb()

    # =========================================================
    # 🔴 STRICT QUERY LOGIC (NO HALLUCINATION)
    # =========================================================

    def query_document(self, user_query: str, n_results: int = 5) -> List[Dict]:
        """
        STRICT retrieval:
        - distance threshold
        - keyword overlap required
        - returns [] if not found in PDFs
        """

        if not self.collection:
            return []

        query_embedding = self.model.encode([user_query])

        results = self.collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )

        filtered_results = []

        query_keywords = set(re.findall(r"\w+", user_query.lower()))

        for i in range(len(results["documents"][0])):
            content = results["documents"][0][i]
            metadata = results["metadatas"][0][i]
            distance = results["distances"][0][i]

            # 🔴 HARD FILTER: only relevant distances
            if distance > 0.6:
                continue

            # 🔴 HARD FILTER: keyword overlap required
            content_keywords = set(re.findall(r"\w+", content.lower()))
            overlap = query_keywords.intersection(content_keywords)
            if len(overlap) < 2:
                continue

            filtered_results.append({
                "content": content.strip(),
                "metadata": metadata,
                "distance": distance,
            })

        return filtered_results
