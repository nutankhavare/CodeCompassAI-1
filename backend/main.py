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
from services.setup_service import build_deterministic_setup, build_setup_prompt
from services.architecture_service import build_deterministic_architecture, build_architecture_explain_prompt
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
        "summary": "Use simple language and no jargon. Avoid buzzwords unless supported by the README. 1-sentence one_liner, 2-3 lines max for what_it_does, exactly 3-5 mutually distinct features (no rephrasing), and 1 short user-focused line for purpose (benefit to the developer). Do not mention file names, architecture, or setup.",
        "start_points_count": 4,
        "start_points": "Provide a guided path. Use simple language and no jargon. 'why' should explain the purpose simply. 'what_to_look_for' should point out basic concepts. 'next_step' should guide them to the next file in order.",
        "depth_rule": "Do NOT mention function names, API endpoints, data flows, or design patterns. Keep everything high-level and conceptual.",
    },
    "Intermediate": {
        "focus": "Explain HOW the key components connect to each other. Mention file names and APIs.",
        "summary": "Moderate detail. Avoid buzzwords unless clearly supported by code. 1-sentence one_liner, 2-3 lines max for what_it_does, exactly 3-5 mutually distinct features (no rephrasing), and 1 short user-focused line for purpose (benefit to the developer). No architecture or setup.",
        "start_points_count": 4,
        "start_points": "Provide a guided path. Mention structure and modules. 'why' should explain its role in the system. 'what_to_look_for' should mention specific functions or routes. 'next_step' should logically connect to the next file.",
        "depth_rule": "Mention file names, framework names, and API endpoints where relevant. Avoid deep internal logic but explain component relationships clearly.",
    },
    "Advanced": {
        "focus": "Explain WHY design choices were made. Include architecture patterns, data flow, and internal logic.",
        "summary": "Technical and concise. Avoid buzzwords unless clearly supported by code. 1-sentence one_liner, 2-3 lines max for what_it_does, exactly 3-5 mutually distinct technical features (no rephrasing), and 1 short user-focused line for purpose (benefit to the developer). No architecture or setup.",
        "start_points_count": 4,
        "start_points": "Provide a guided path. Include data flow and trace paths. 'why' should detail architectural execution. 'what_to_look_for' must specify exact decorators, handlers, hooks, or logic blocks. 'next_step' should trace the exact request/data movement to the next file.",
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
  "confidence": {{
    "level": "High/Medium/Low",
    "reason": "..."
  }},
  "summary": {{
    "one_liner": "...",
    "what_it_does": "...",
    "features": ["...", "..."],
    "purpose": "..."
  }},
  "tech_stack": ["..."],
  "start_points": [
    {{
      "path": "...",
      "title": "...",
      "why": "...",
      "what_to_look_for": "...",
      "next_step": "...",
      "order": 1,
      "evidence": ["..."],
      "confidence": "High/Medium/Low"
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

HARD RULES:
- {lvl["depth_rule"]}
- START POINTS SELECTION: Pick exactly 3-4 files in this order: 1) Entry point, 2) Routing/API, 3) Service/Logic, 4) UI Entry (if it exists).
- START POINTS CONSISTENCY: The files and order MUST remain identical across all levels. Only descriptions change.
- START POINTS QUALITY: 'what_to_look_for' must be specific to the code. 'next_step' must reference another item. Lower 'confidence' if uncertain.
- SIGNAL WEIGHTING: Code = HIGH, Config = HIGH, README = LOW.
- STRICT CONFLICT RULE: If README conflicts with code/config, ignore README completely and Do NOT mention the README in your output.
- No explanation outside <JSON_START> and <JSON_END>
- Use real file names from the FILES list
- Be accurate and consistent across levels.
- Do not guess if code is provided. Use it as evidence."""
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
        "confidence": {
            "level": "Low",
            "reason": "Analysis failed. Fallback heuristics applied based on file extensions."
        },
        "summary": {
            "one_liner": f"Analysis of {repo_name} (Level: {level}).",
            "what_it_does": f"This project appears to be built using {', '.join(tech) if tech else 'various technologies'}.",
            "features": ["Dynamic Analysis", "Structure Inspection"],
            "purpose": "To understand the codebase."
        },
        "tech_stack": tech if tech else ["Source Code"],
        "architecture": [{"name": "Application Logic", "desc": "Core execution flow detected in the repository."}],
        "start_points": [
            {
                "path": e,
                "title": f"Entry File {i+1}",
                "why": "Identified as a significant entry point based on naming heuristics.",
                "what_to_look_for": "Core application execution or routing setup.",
                "next_step": "Explore imported files or modules." if i == len(entries)-1 else f"Proceed to {entries[i+1] if i+1 < len(entries) else 'next module'}",
                "order": i + 1,
                "evidence": [e],
                "confidence": "Low"
            } for i, e in enumerate(entries)
        ],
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
    setup_data = None
    try:
        # Call 1: General Analysis
        gen_prompt = build_analysis_prompt(readme, filtered, code_samples, level)
        gen_raw    = generate_ai_response(gen_prompt)
        ai_data    = parse_ai_json(gen_raw)
        
        # Call 2: Dedicated Architecture Analysis
        det_arch = build_deterministic_architecture(repo_name, filtered)
        arch_prompt = build_architecture_explain_prompt(det_arch, level)
        arch_raw = generate_ai_response(arch_prompt)
        arch_ai = parse_ai_json(arch_raw)
        
        if not arch_ai or "architecture" not in arch_ai:
            print("[AI Retry] Architecture failed parsing, retrying once...")
            arch_raw = generate_ai_response(arch_prompt)
            arch_ai = parse_ai_json(arch_raw)
            
        if arch_ai and "architecture" in arch_ai:
            arch_data = arch_ai["architecture"]
        else:
            arch_data = det_arch  # Perfect fallback directly from deterministic tree
            
        # Call 3: Setup Analysis
        det_setup = build_deterministic_setup(req.repo_url, repo_name, filtered, readme, level)
        setup_prompt = build_setup_prompt(det_setup, level)
        setup_raw = generate_ai_response(setup_prompt)
        setup_ai = parse_ai_json(setup_raw)
        setup_data = setup_ai.get("setup", det_setup) if setup_ai else det_setup
        
    except Exception as e:
        print(f"[AI Step Error] {e}")

    # Step 4: Build response — AI data is mandatory, heuristic fallback only on total failure
    if not ai_data:
        ai_data = get_dynamic_fallback(level, repo_name, filtered)
    
    if not setup_data:
        setup_data = build_deterministic_setup(req.repo_url, repo_name, filtered, readme, level)

    confidence   = ai_data.get("confidence", {"level": "Medium", "reason": "Standard code structure detected."})
    tech_stack   = ai_data.get("tech_stack", ["Source Code"])
    summary      = ai_data.get("summary", get_dynamic_fallback(level, repo_name, filtered)["summary"])
    
    # Use dedicated architecture data if available
    architecture = arch_data if arch_data else ai_data.get("architecture", [])
    if not architecture:
        fallback = get_dynamic_fallback(level, repo_name, filtered)
        architecture = fallback.get("architecture", [])
    
    # Structural Stabilizer: Ensure exact count
    start_points = ai_data.get("start_points", [])
    if len(start_points) > 4:
        start_points = start_points[:4]
    while len(start_points) < 3:
        start_points.append({
            "path": "N/A", "title": "Additional Context", "why": "No more key files identified.",
            "what_to_look_for": "N/A", "next_step": "N/A", "order": len(start_points) + 1,
            "evidence": [], "confidence": "Low"
        })
    
    learning_topics = ai_data.get("learning_topics", [])
    if len(learning_topics) > 4:
        learning_topics = learning_topics[:4]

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
        "repo_name": repo_name,
        "level": level,
        "confidence": confidence,
        "summary": summary,
        "techStack": tech_stack,
        "architecture": architecture,
        "startPoints": start_points,
        "setup": setup_data,
        "learn": learning_topics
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

