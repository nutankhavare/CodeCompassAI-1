from dotenv import load_dotenv
load_dotenv()

import os
import json
import re
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from services.github_service import fetch_repo_data
from services.ai_client import generate_ai_response
from utils.filter import filter_files

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ──────────────────────────────────────────────
# TASK 5: In-memory project context storage
# ──────────────────────────────────────────────
project_context = {
    "summary": "",
    "files": [],
    "tech_stack": [],
    "level": "Beginner"
}


class AnalyzeRequest(BaseModel):
    repo_url: str
    level: str = "Beginner"


class ChatRequest(BaseModel):
    message: str


# ──────────────────────────────────────────────
# TASK 2: Strict AI Prompt Builder
# ──────────────────────────────────────────────
# ──────────────────────────────────────────────
# Depth-based level instructions
# Controls WHAT is explained, not just HOW it sounds
# ──────────────────────────────────────────────
LEVEL_ARCHITECTURE_INSTRUCTIONS = {
    "Beginner": "Explain the purpose of each layer clearly. Avoid misleading analogies and keep descriptions focused on the primary function of that layer.",
    "Intermediate": "Explain how layers interact and connect using repo-specific files and technologies.",
    "Advanced": "Provide a deep dive into the internal flow. Describe request handling, data movement, and specific processing steps."
}

LEVEL_INSTRUCTIONS = {
    "Beginner": {
        "focus": "Focus on WHAT the system does as a whole. Avoid internal implementation details entirely.",
        "summary": "Explain the purpose of the project in plain English, like explaining to a non-programmer. Use analogies. Do not mention file names, frameworks, or code patterns.",
        "start_points_count": 4,
        "start_points": "Pick exactly 4 important files. For each, provide a very simple, friendly description of its purpose.",
        "setup": "Provide an extremely detailed, step-by-step guide. Explicitly mention 'Open Terminal 1 (Backend)', 'Open Terminal 2 (Frontend)', and which folder to run each command in. Explain what every command does and what prerequisites are needed (e.g., 'You need Node.js installed'). Tell the user exactly where to run the commands.",
        "depth_rule": "Do NOT mention function names, API endpoints, data flows, or design patterns. Keep everything high-level and conceptual.",
    },
    "Intermediate": {
        "focus": "Explain HOW the key components connect to each other. Mention file names and APIs.",
        "summary": "Explain what the project does and which technologies it uses. Mention the main components and how they interact at a high level.",
        "start_points_count": 4,
        "start_points": "Pick exactly 4 important files. For each, explain what it does AND how it relates to other files.",
        "setup": "Provide a clear step-by-step guide. Assume basic knowledge of the terminal and package managers. Focus on the correct sequence of operations.",
        "depth_rule": "Mention file names, framework names, and API endpoints where relevant. Avoid deep internal logic but explain component relationships clearly.",
    },
    "Advanced": {
        "focus": "Explain WHY design choices were made. Include architecture patterns, data flow, and internal logic.",
        "summary": "Provide a technical summary covering: what the system does, which design patterns are used, and what the key technical tradeoffs are.",
        "start_points_count": 4,
        "start_points": "Pick exactly 4 important files. For each, describe its role in the execution flow and key functions.",
        "setup": "Provide a concise, expert-level setup guide. Minimal explanations. Focus on commands, environment variables, optional flags, and common pitfalls.",
        "depth_rule": "Include function names, endpoint names, data flow between modules, and architectural reasoning. Be precise and technical.",
    },
}

# Map UI labels to keys
LEVEL_INSTRUCTIONS["beginner"]     = LEVEL_INSTRUCTIONS["Beginner"]
LEVEL_INSTRUCTIONS["intermediate"] = LEVEL_INSTRUCTIONS["Intermediate"]
LEVEL_INSTRUCTIONS["advanced"]     = LEVEL_INSTRUCTIONS["Advanced"]


def build_analysis_prompt(readme: str, files: list, code_samples: dict = None, level: str = "Beginner") -> str:
    readme_text = readme.strip() if readme.strip() else "No README found."
    files_text  = "\n".join(files[:60])
    lvl         = LEVEL_INSTRUCTIONS.get(level, LEVEL_INSTRUCTIONS["Beginner"])

    # Build CODE SAMPLES block
    code_block = ""
    if code_samples:
        parts = []
        for path, content in code_samples.items():
            parts.append(f"### {path}\n```\n{content}\n```")
        code_block = "\nCODE SAMPLES:\n" + "\n\n".join(parts)

    return f"""You are a senior software engineer analyzing a GitHub repository for a developer at the {level.upper()} level.

DEPTH RULE: Do not just simplify wording. Change the DEPTH of explanation based on level.
LEVEL FOCUS: {lvl["focus"]}

Based on:

README:
{readme_text}

FILES:
{files_text}
{code_block}

Return ONLY JSON. Wrap your entire response in <JSON_START> and <JSON_END> tags like this:

<JSON_START>
{{
  ...
}}
<JSON_END>

JSON Format:

{{
  "summary": "...",
  "tech_stack": ["..."],
  "start_points": [
    {{"path": "...", "desc": "..."}}
  ],
  "setup": [
    {{
      "step": 1,
      "title": "...",
      "description": "...",
      "commands": ["..."]
    }}
  ],
  "learning_topics": ["..."]
}}

FIELD-SPECIFIC INSTRUCTIONS FOR {level.upper()} LEVEL:

summary:
{lvl["summary"]}

start_points:
{lvl["start_points"]}
Return exactly {lvl["start_points_count"]} start points maximum.

setup:
{lvl["setup"]}
MANDATORY SETUP RULES:
1. DETECT PROJECT TYPE (STRICT): package.json -> Node/React, requirements.txt -> Python, docker-compose.yml -> Docker. OVERRIDE defaults if README instructions exist.
2. PRIORITY ORDER: 1) README instructions, 2) Config files, 3) Code structure fallback. Do NOT generate generic steps. Generate REAL, project-specific setup.
3. TERMINAL CONTEXT: Specify 'Terminal 1' for Backend and 'Terminal 2' for Frontend. Specify the folder path for every command.
4. BACKEND FIRST: Always instruct to start the Backend BEFORE the Frontend.
5. OS-SAFE ENV SETUP: Do NOT use 'echo' to create .env. Instead, instruct: 'Create a .env file manually and add: VARIABLE=VALUE'.
10. CONSISTENCY RULE: You MUST return exactly 4 start_points.
11. SETUP PRIORITY: 1) README instructions (strict override), 2) Config files (package.json/requirements.txt), 3) Heuristic fallback.

HARD RULES:
- {lvl["depth_rule"]}
- No explanation outside <JSON_START> and <JSON_END>
- Use real file names from the FILES list
- Be accurate and consistent across levels.
- Do not guess if code is provided. Use it as evidence."""
def build_architecture_prompt(readme: str, files: list, code_samples: dict, level: str) -> str:
    readme_text = readme.strip() if readme.strip() else "No README found."
    files_text  = "\n".join(files[:60])
    code_block  = ""
    if code_samples:
        parts = []
        for path, content in code_samples.items():
            parts.append(f"### {path}\n```\n{content}\n```")
        code_block = "\nCODE SAMPLES:\n" + "\n\n".join(parts)
        
    depth_rule = LEVEL_ARCHITECTURE_INSTRUCTIONS.get(level, LEVEL_ARCHITECTURE_INSTRUCTIONS["Beginner"])

    return f"""You are a senior system architect analyzing a GitHub repository.

Analyze the repository structure and code samples provided to identify the REAL system architecture.

PROJECT CONTEXT:
README:
{readme_text}

FILES:
{files_text}
{code_block}

ARCHITECTURE RULES:
1. Identify the main system layers. USE FRAMEWORK-SPECIFIC NAMES (e.g., 'FastAPI Router', 'Express Controller', 'React UI Layer').
2. Determine how data flows between these layers.
3. Define the key responsibilities of each layer.
4. Each layer (node) must include 'evidence' (an array of real file paths from the repo that define this layer).
5. Identify the data flow between nodes as an array of strings (e.g. ["UI → API", "API → DB"]).
6. Return EXACTLY 3-5 nodes.
7. LAYER NAMES, ORDER, AND FLOW MUST REMAIN THE SAME ACROSS ALL LEVELS. Only descriptions change.

LEVEL-BASED DEPTH ({level.upper()}):
{depth_rule}

Return ONLY JSON. Wrap response in <JSON_START> and <JSON_END>.

JSON Format:
<JSON_START>
{{
  "architecture": {{
    "nodes": [
      {{
        "name": "Layer Name", 
        "desc": "...",
        "evidence": ["path/to/file.py"]
      }}
    ],
    "flow": ["A → B", "B → C"]
  }}
}}
<JSON_END>
"""



# ──────────────────────────────────────────────
# TASK 4: Safe JSON Parser with fallback
# ──────────────────────────────────────────────
def parse_ai_json(raw: str) -> dict | None:
    """Extract and parse JSON from AI response between custom delimiters."""
    if not raw:
        return None
    
    # Try custom delimiters first
    match = re.search(r"<JSON_START>([\s\S]+?)<JSON_END>", raw)
    if match:
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # Fallback to standard Markdown fences
    match = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", raw)
    if match:
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            pass

    return None


# ──────────────────────────────────────────────
# Rule-based fallbacks (from Phase 1)
# ──────────────────────────────────────────────
def get_dynamic_fallback(level: str, repo_name: str, files: list) -> dict:
    """Heuristic-based fallback using actual repo files instead of static mocks."""
    tech = []
    if any(".jsx" in f or ".tsx" in f for f in files): tech.append("React")
    if any(".py" in f for f in files): tech.append("Python")
    if any("package.json" in f for f in files): tech.append("Node.js")
    
    # Heuristic entry points
    entries = [f for f in files if any(k in f.lower() for k in ["main", "app", "index", "server"])][:4]
    if not entries: entries = files[:1]

    return {
        "summary": f"Dynamic analysis of {repo_name} (Level: {level}). Focus on the detected {', '.join(tech) if tech else 'project structure'}.",
        "tech_stack": tech if tech else ["Source Code"],
        "architecture": [{"name": "Application Logic", "desc": "Core execution flow detected in the repository."}],
        "start_points": [{"path": e, "desc": "Significant file in project root."} for e in entries],
        "setup": [{"step": 1, "title": "Environment Setup", "description": "Install dependencies for detected environment.", "commands": ["npm install" if "Node.js" in tech else "pip install -r requirements.txt"]}],
        "learning_topics": tech if tech else ["Software Development"]
    }


# ══════════════════════════════════════════════
# ENDPOINT: /analyze  (Phase 2: AI-powered)
# ══════════════════════════════════════════════
@app.post("/analyze")
async def analyze_repo(req: AnalyzeRequest):
    # Step 1: Fetch real data from GitHub
    try:
        repo_data = fetch_repo_data(req.repo_url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        repo_name = req.repo_url.rstrip("/").split("/")[-1].replace(".git", "")
        return {
            "name": repo_name,
            "summary": f"Could not fetch repository. GitHub may be unavailable. ({str(e)})",
            "techStack": [], "architecture": "Unknown",
            "startPoints": [], "setup": [], "learn": []
        }

    repo_name    = repo_data["repo"]
    readme       = repo_data["readme"]
    all_files    = repo_data["files"]
    code_samples = repo_data.get("code_samples", {})
    filtered     = filter_files(all_files)

    # Step 2: Extract level from request
    level = req.level if req.level else "Beginner"

    # Step 3: Call Groq AI twice (General + Architecture)
    ai_data = None
    arch_data = None
    try:
        # Call 1: General Analysis
        gen_prompt = build_analysis_prompt(readme, filtered, code_samples, level)
        gen_raw    = generate_ai_response(gen_prompt)
        ai_data    = parse_ai_json(gen_raw)
        
        # Call 2: Dedicated Architecture Analysis
        arch_prompt = build_architecture_prompt(readme, filtered, code_samples, level)
        arch_raw    = generate_ai_response(arch_prompt)
        arch_ai     = parse_ai_json(arch_raw)
        if arch_ai:
            arch_data = arch_ai.get("architecture", [])
    except Exception as e:
        print(f"[AI Step Error] {e}")

    # Step 4: Build response — AI data is mandatory, heuristic fallback only on total failure
    if not ai_data:
        ai_data = get_dynamic_fallback(level, repo_name, filtered)

    tech_stack   = ai_data.get("tech_stack", ["Source Code"])
    summary      = ai_data.get("summary", "Project analysis complete.")
    
    # Use dedicated architecture data if available
    architecture = arch_data if arch_data else ai_data.get("architecture", [])
    if not architecture:
        fallback = get_dynamic_fallback(level, repo_name, filtered)
        architecture = fallback["architecture"]
    
    # Structural Stabilizer: Ensure exactly 4 start_points
    start_points = ai_data.get("start_points", [])
    if len(start_points) > 4:
        start_points = start_points[:4]
    while len(start_points) < 4:
        start_points.append({"path": "N/A", "desc": "No additional primary entry files identified."})
    
    setup = ai_data.get("setup", [])
    learning_topics = ai_data.get("learning_topics", [])

    # Step 4: Map learning topics to curated links
    resources = {
        "React":      {"title": "React Official Docs",    "link": "https://react.dev/learn"},
        "Next.js":    {"title": "Next.js Documentation",  "link": "https://nextjs.org/docs"},
        "Node.js":    {"title": "Node.js Getting Started","link": "https://nodejs.org/en/learn"},
        "Python":     {"title": "Python Tutorial",        "link": "https://docs.python.org/3/tutorial/"},
        "TypeScript": {"title": "TypeScript Handbook",    "link": "https://www.typescriptlang.org/docs/handbook/"},
        "Vite":       {"title": "Vite Guide",             "link": "https://vite.dev/guide/"},
        "Go":         {"title": "Go Tour",                "link": "https://go.dev/tour/"},
        "Rust":       {"title": "Rust Book",              "link": "https://doc.rust-lang.org/book/"},
        "Docker":     {"title": "Docker Getting Started", "link": "https://docs.docker.com/get-started/"},
        "Vue.js":     {"title": "Vue.js Guide",           "link": "https://vuejs.org/guide/introduction.html"},
    }
    learn = [resources[t] for t in tech_stack if t in resources][:5]
    if not learn:
        learn = [{"title": "General Programming Guide", "link": "https://developer.mozilla.org/en-US/docs/Learn"}]

    # Step 4: Store project context + level for chatbot
    project_context["summary"]    = summary
    project_context["files"]      = filtered
    project_context["tech_stack"] = tech_stack
    project_context["level"]      = level

    return {
        "name":         repo_name,
        "summary":      summary,
        "techStack":    tech_stack,
        "architecture": architecture,
        "startPoints":  start_points,
        "setup":        setup,
        "learn":        learn
    }


# ══════════════════════════════════════════════
# ENDPOINT: /chat  (Phase 2: Context-aware AI)
# ══════════════════════════════════════════════
@app.post("/chat")
async def chat(req: ChatRequest):
    summary    = project_context.get("summary", "No project analyzed yet.")
    files      = project_context.get("files", [])
    tech_stack = project_context.get("tech_stack", [])
    level      = project_context.get("level", "Beginner")
    lvl        = LEVEL_INSTRUCTIONS.get(level, LEVEL_INSTRUCTIONS["Beginner"])

    files_text = "\n".join(files[:40]) if files else "No file data available."

    # Task 4: Depth-controlled chatbot prompt
    chat_depth = {
        "Beginner":     "Answer in simple terms. Explain WHAT something does. No code, no function names, no endpoints. Use analogies if helpful.",
        "Intermediate": "Answer with moderate detail. Mention the relevant file names and how they relate. Explain the flow briefly.",
        "Advanced":     "Answer with full technical depth. Mention specific functions, endpoints, data flows, and architectural reasoning where relevant.",
    }
    depth_instruction = chat_depth.get(level, chat_depth["Beginner"])

    prompt = f"""You are a senior developer helping with a codebase.

USER LEVEL: {level}
DEPTH RULE: Do not just simplify wording — change the depth of your answer based on level.
ANSWER INSTRUCTION: {depth_instruction}

Project summary:
{summary}

Tech stack: {", ".join(tech_stack) if tech_stack else "Unknown"}

Files:
{files_text}

User question:
{req.message}

Keep your answer to 3-5 lines maximum."""

    try:
        reply = generate_ai_response(prompt)
        if not reply:
            raise ValueError("Empty response from AI")
        return {"reply": reply}
    except Exception:
        return {"reply": "AI service temporarily unavailable. Please try again shortly."}

