import json
import re

LEVEL_SETUP_INSTRUCTIONS = {
    "Beginner": "Explain concepts simply. Avoid jargon. The 'goal' and 'why' must be extremely clear to a non-technical person.",
    "Intermediate": "Use standard developer terminology. Explain the 'goal' and 'why' clearly. Mention the technologies being used.",
    "Advanced": "Be concise and highly technical. Mention architectural reasoning, potential port conflicts, and precise dependency management."
}

def build_deterministic_setup(repo_url: str, repo_name: str, files: list, readme: str = "", level: str = "Beginner") -> list:
    """Extract facts and build deterministic steps. No AI guessing."""
    steps = [
        {
            "step": 1,
            "title": "Clone the Repository",
            "terminal": "Terminal 1",
            "working_dir": "Any location",
            "commands": [
                f"git clone {repo_url}",
                f"cd {repo_name}"
            ]
        }
    ]
    # Fact Extraction
    configs = [f for f in files if f.endswith("package.json") or f.endswith("requirements.txt")]
    has_docker = any(f.endswith("docker-compose.yml") for f in files)
    has_html = any(f.endswith(".html") for f in files)
    has_index_html = any(f.endswith("index.html") for f in files)
    has_frameworks = any(f.endswith(("vite.config.js", "vite.config.ts", "next.config.js", "nuxt.config.js", "vue.config.js")) for f in files)
    
    # Live Demo Detection
    demo_match = re.search(r'(https?://[a-zA-Z0-9-]+\.github\.io/[^\s)"]+)', readme)
    live_demo_url = demo_match.group(1) if demo_match else None
    
    is_static = has_html and has_index_html and not configs and not has_docker and not has_frameworks
    
    # Classify directories deeply
    backend_dirs = []
    frontend_dirs = []
    
    for f in configs:
        parts = f.split('/')
        dir_name = "/".join(parts[:-1]) if len(parts) > 1 else "."
        
        is_backend = False
        if "requirements.txt" in f:
            is_backend = True
        elif any(kw in dir_name.lower() for kw in ["back", "api", "server", "node"]):
            is_backend = True
            
        if is_backend:
            if not any(d == dir_name for d, _ in backend_dirs):
                backend_dirs.append((dir_name, f))
        else:
            if not any(d == dir_name for d, _ in frontend_dirs):
                frontend_dirs.append((dir_name, f))
    
    step_num = 2
    
    # Environment Variables Step
    if any(".env.example" in f for f in files):
        steps.append({
            "step": step_num,
            "title": "Setup Environment Variables",
            "terminal": "Terminal 1",
            "working_dir": f"{repo_name}/{backend_dirs[0][0]}" if backend_dirs and backend_dirs[0][0] != "." else repo_name,
            "commands": ["cp .env.example .env"]
        })
        step_num += 1

    # Docker takes precedence if requested
    if has_docker:
        steps.append({
            "step": step_num,
            "title": "Start with Docker",
            "terminal": "Terminal 1",
            "working_dir": repo_name,
            "commands": ["docker-compose up -d"]
        })
        return steps

    # Backend
    for idx, (d, f) in enumerate(backend_dirs):
        working = f"{repo_name}/{d}" if d != "." else repo_name
        commands = [f"cd {d}"] if d != "." else []
        if "requirements.txt" in f:
            commands.extend(["pip install -r requirements.txt", "uvicorn main:app --reload"])
        else:
            commands.extend(["npm install", "npm start"])
            
        steps.append({
            "step": step_num,
            "title": "Setup Backend Server" if len(backend_dirs) == 1 else f"Setup Backend {idx+1}",
            "terminal": "Terminal 1",
            "working_dir": working,
            "commands": commands
        })
        step_num += 1

    # Frontend
    for idx, (d, f) in enumerate(frontend_dirs):
        working = f"{repo_name}/{d}" if d != "." else repo_name
        commands = [f"cd {d}"] if d != "." else []
        commands.extend(["npm install", "npm start" if not has_frameworks else "npm run dev"])
        
        steps.append({
            "step": step_num,
            "title": "Setup Frontend Application" if len(frontend_dirs) == 1 else f"Setup Frontend {idx+1}",
            "terminal": "Terminal 2",
            "working_dir": working,
            "commands": commands
        })
        step_num += 1
        
    # Verify Step for Fullstack/Apps
    if backend_dirs or frontend_dirs:
        steps.append({
            "step": step_num,
            "title": "Verify Application",
            "terminal": "Browser",
            "working_dir": "Web",
            "commands": ["Open http://localhost:3000"]
        })
        step_num += 1
        
    # Static Project Fallback (Multi-Option)
    if is_static:
        steps.append({
            "step": step_num,
            "title": "Run Static Website",
            "terminal": "Terminal 1",
            "working_dir": repo_name,
            "description": "This project does not require installation.",
            "commands": ["Choose one of the options below:"],
            "run_options": [
                {
                    "name": "VS Code Live Server",
                    "commands": ["Right-click index.html -> Open with Live Server"],
                    "success_check": "Browser automatically opens to local port (e.g. :5500)",
                    "is_recommended": level == "Beginner"
                },
                {
                    "name": "Direct Open",
                    "commands": ["Open index.html in your browser (double-click or drag)"],
                    "success_check": "Browser shows the website (URL starts with file://)",
                    "is_recommended": level == "Intermediate"
                },
                {
                    "name": "Node Server",
                    "commands": ["npx serve ."],
                    "success_check": "Accepting connections at http://localhost:3000",
                    "is_recommended": level == "Advanced"
                },
                {
                    "name": "Python Server",
                    "commands": ["python -m http.server 3000"],
                    "success_check": "Serving HTTP on 0.0.0.0 port 3000",
                    "is_recommended": False
                }
            ]
        })
        step_num += 1

    # Live Demo Injection
    if live_demo_url:
        steps.append({
            "step": step_num,
            "title": "View Live Demo",
            "type": "preview",
            "demo_url": live_demo_url,
            "terminal": "Browser",
            "working_dir": "Web",
            "commands": [f"Open: {live_demo_url}"],
            "run_options": []
        })
        step_num += 1

    # Absolute Fallback (Never return only clone)
    if len(steps) == 1:
        steps.append({
            "step": step_num,
            "title": "Explore the Codebase",
            "terminal": "Terminal 1",
            "working_dir": repo_name,
            "commands": [
                "ls -la",
                "code ."
            ]
        })

    return steps


def build_setup_prompt(deterministic_steps: list, level: str) -> str:
    """Builds the AI prompt. The AI acts as an explainer only."""
    steps_json = json.dumps(deterministic_steps, indent=2)
    depth_rule = LEVEL_SETUP_INSTRUCTIONS.get(level, LEVEL_SETUP_INSTRUCTIONS["Beginner"])
    
    return f"""You are a technical documentation expert.

I have already generated the EXACT, DETERMINISTIC commands needed to setup this repository based on its files.
Your ONLY job is to explain these steps.

DETERMINISTIC STEPS (DO NOT MODIFY COMMANDS, TITLES, OR TERMINALS):
{steps_json}

YOUR TASK:
For each step in the JSON above, you must add the following fields:
- "goal": What this step achieves.
- "effort": Estimated time to complete (e.g., "1 min", "5 mins").
- "expected_output": What the user should see in the terminal.
- "why": Why this step is necessary.
- "common_errors": An array of 1-2 objects like {{"issue": "...", "fix": "..."}}. For static projects, explicitly mention "Asset path issues", "Wrong directory", or "Server vs file:// protocol issues".
- "confidence": "high", "medium", or "low"

LEVEL-BASED DEPTH ({level.upper()}):
{depth_rule}

STRICT RULES:
1. Do NOT modify the existing fields (step, title, terminal, working_dir, commands).
2. Use ONLY the provided facts. Do NOT invent new commands.
3. Ignore the README completely. It is likely outdated.
4. If uncertain about an explanation, set confidence to 'low' and give safe generic guidance.

Return ONLY JSON wrapped in <JSON_START> and <JSON_END>.

<JSON_START>
{{
  "setup": [
    {{
      "step": 1,
      "title": "...",
      "goal": "...",
      "terminal": "...",
      "working_dir": "...",
      "commands": ["..."],
      "run_options": [
         {{ "name": "...", "commands": ["..."], "success_check": "..." }}
      ],
      "expected_output": "...",
      "why": "...",
      "common_errors": [
        {{ "issue": "...", "fix": "..." }}
      ],
      "confidence": "high"
    }}
  ]
}}
<JSON_END>
"""
