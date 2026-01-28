"""
VectoRAG System

"""

import chainlit as cl
from pdf_processor import MultiPDFProcessor
import os
from typing import List

# ===============================
# Chat start - PDF upload + processing
# ===============================
@cl.on_chat_start
async def start():
    welcome_msg = """# 📚 Multi-PDF RAG System

Welcome! Upload your PDFs and get precise results. 
Diagrams will also appear as thumbnails for each relevant result!
"""
    await cl.Message(content=welcome_msg).send()

    processor = MultiPDFProcessor()
    cl.user_session.set("processor", processor)

    files = None
    while files is None:
        files = await cl.AskFileMessage(
            content="📄 Upload 1-10 PDFs (max 50MB each):",
            accept=["application/pdf"],
            max_size_mb=50,
            max_files=10,
        ).send()

    file_names = [f.name for f in files]
    pdf_paths = [f.path for f in files]

    processing_msg = await cl.Message(
        content=f"🔄 Processing {len(files)} PDFs..."
    ).send()

    try:
        success = await cl.make_async(processor.process_multiple_pdfs)(pdf_paths)
        if success:
            cl.user_session.set("uploaded_files", file_names)
            processing_msg.content = f"✅ Successfully processed {len(files)} PDFs!\nYou can now search."
            await processing_msg.update()
        else:
            processing_msg.content = "❌ Error processing PDFs."
            await processing_msg.update()
    except Exception as e:
        processing_msg.content = f"❌ Error: {str(e)}"
        await processing_msg.update()

# ===============================
# Main chat message - PDF retrieval
# ===============================
@cl.on_message
async def main(message: cl.Message):
    processor = cl.user_session.get("processor")
    if processor is None or processor.collection is None:
        await cl.Message(content="⚠️ Upload PDFs first!").send()
        return

    response_msg = cl.Message(content="🔍 Searching PDFs...").send()
    await response_msg

    try:
        results = processor.query_document(message.content, n_results=5)
        if not results:
            await cl.Message(content="❌ No relevant content found in PDFs.").send()
            return

        response_content = f"# 🔍 Results for: \"{message.content}\"\n\n"
        for idx, res in enumerate(results, 1):
            content = res['content']
            metadata = res['metadata']
            page = metadata.get('page', 'Unknown')
            source = metadata.get('source', 'Unknown')
            response_content += f"## Result {idx}\n"
            response_content += f"**📄 Source:** {source}\n**📖 Page:** {page}\n"
            response_content += f"**Content:**\n{content}\n\n"

            # ✅ Show diagram thumbnails if available
            diagrams = processor.all_extracted_diagrams.get(source, {}).get(page, [])
            for diagram_path in diagrams:
                if os.path.exists(diagram_path):
                    response_content += f"![diagram]({diagram_path})\n"

            response_content += "---\n\n"

        await cl.Message(content=response_content).send()

    except Exception as e:
        await cl.Message(content=f"❌ Error during search: {str(e)}").send()

# ===============================
# Optional: Show all sources
# ===============================
@cl.action_callback("show_sources")
async def show_sources(action: cl.Action):
    processor = cl.user_session.get("processor")
    uploaded_files = cl.user_session.get("uploaded_files", [])
    if not uploaded_files:
        await cl.Message(content="No PDFs uploaded.").send()
        return

    sources_content = "# 📚 Uploaded Documents\n\n"
    for idx, pdf_name in enumerate(uploaded_files, 1):
        pages = processor.all_extracted_text.get(pdf_name, {})
        diagrams = processor.all_extracted_diagrams.get(pdf_name, {})
        sources_content += f"## {idx}. {pdf_name}\n- Pages: {len(pages)}\n- Diagrams: {sum(len(d) for d in diagrams.values())}\n"
    await cl.Message(content=sources_content).send()
