import json
from services.ai_client import generate_chat_completion

def generate_chat_response(question: str, context: dict) -> str:
    """Orchestrates the chat response using the Hybrid RAG layered context."""
    
    summary = context.get('summary', 'No summary available.')
    architecture = json.dumps(context.get('architecture', {}))
    setup = json.dumps(context.get('setup', []))
    start_points = json.dumps(context.get('start_points', []))
    selected_files = json.dumps(context.get('selected_files', []))
    retrieved_files = context.get('retrieved_files', [])
    
    # Format retrieved files for prompt (cap lines to prevent bloat)
    retrieved_context = ""
    if retrieved_files:
        for f in retrieved_files:
            content_snippet = "\n".join(f.get("content", "").split("\n")[:150])
            retrieved_context += f"\n--- FILE: {f.get('path', '')} ---\n{content_snippet}\n"
    else:
        retrieved_context = "No specific files matched the query."

    level = context.get('level', 'Beginner')

    prompt = f"""You are an expert AI Coding Assistant for CodeCompass AI.
You are helping a {level.upper()} level developer understand a codebase using a lightweight Hybrid RAG system.

LEVEL ADAPTATION:
- If Beginner: Use simple language, everyday analogies, and avoid overly deep internal jargon. Focus on concepts.
- If Intermediate: Be technical but clear. Explain how components interact using framework-specific terms.
- If Advanced: Provide deep system details, data flow, architectural reasoning, and specific implementation logic.

LAYER 1: Core Project Context
Summary: {summary}
Architecture: {architecture}
Setup Guide: {setup}
Where to Start: {start_points}

LAYER 2: Architecturally Significant Files
{selected_files}

LAYER 3: Dynamic Retrieval (Files matching user query)
{retrieved_context}

USER QUESTION:
{question}

RESPONSE FORMAT REQUIREMENTS (MANDATORY):
You must format your response exactly as follows:

### 🤖 [Short Catchy Title]

* **Purpose:** [1 short line answering the query]
* **Frontend:** `[key_frontend_file.ext]` → [1 short line describing role, or 'N/A' if none]
* **Backend:** `[key_backend_file.ext]` → [1 short line describing role, or 'N/A' if none]
* **Logic/Service:** `[core_logic_file.ext]` → [1 short line describing logic]
* **AI/Processing:** `[processing_file.ext]` → [1 short line describing AI/database/processing, or 'N/A']
* **Flow:** [UI] → [Backend] → [Service] → [Response]
* **Insight (Optional):** [1 key takeaway or warning]

STRICT RULES:
- ❌ DO NOT exceed 6-7 bullet points.
- ❌ DO NOT return paragraphs or long explanations.
- ❌ DO NOT include extra sections or "Based on" headers.
- ✅ Each bullet MUST be exactly 1 short line.
- ✅ Highlight filenames using backticks.
- If 'retrieved_context' says "No specific files matched the query", make the Insight bullet: "⚠️ Partial coverage: This explanation is based on available core files."
- DO NOT hallucinate file names or logic. Base your answer ONLY on the provided context.
"""
    return generate_chat_completion(prompt)
