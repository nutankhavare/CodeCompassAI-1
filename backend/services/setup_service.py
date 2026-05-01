import re
import json
from services.classification_service import classify_project

def _detect_dirs(files, keywords):
    """Find first directory matching keywords."""
    for f in files:
        parts = f.split("/")
        for p in parts[:-1]:
            if any(kw in p.lower() for kw in keywords):
                return p
    return None

def build_deterministic_setup(repo_url: str, repo_name: str, files: list, readme: str, level: str) -> list:
    project_type = classify_project(files)
    has_sql = any(f.endswith(".sql") for f in files)
    has_env_example = any(".env.example" in f for f in files)
    backend_dir = _detect_dirs(files, ["back", "api", "server", "node"]) or "backend"
    frontend_dir = _detect_dirs(files, ["front", "client", "ui"]) or "frontend"
    has_vite = any("vite" in f.lower() for f in files)
    
    steps = [{
        "step": 1, "title": "Clone the Repository", "terminal": "Terminal 1",
        "working_dir": "Any location",
        "commands": [f"git clone {repo_url}", f"cd {repo_name}"],
        "goal": "Download the source code locally.", "effort": "1 min", "confidence": "high"
    }]

    # ── STATIC ──
    if project_type == "static":
        steps.append({
            "step": 2, "title": "Run Project (No Installation Required)", "terminal": "Browser",
            "working_dir": repo_name,
            "commands": ["Choose one of the options below:"],
            "run_options": [
                {"name": "VS Code Live Server (Recommended)", "commands": ["Open folder in VS Code", "Right-click index.html → Open with Live Server"], "is_recommended": True},
                {"name": "Direct Open", "commands": [f"Double-click {repo_name}/index.html"], "is_recommended": False},
                {"name": "Local Server (Node.js)", "commands": ["npx serve ."], "is_recommended": False}
            ],
            "goal": "View the static website in your browser.",
            "why": "Static projects have no backend. Just open the HTML file.",
            "important_notes": ["No npm install needed", "No backend server", "No database"],
            "effort": "1 min", "confidence": "high"
        })
        steps.append({
            "step": 3, "title": "Verify", "terminal": "Browser", "working_dir": "Web",
            "commands": ["Open http://localhost:3000 or browser opens automatically"],
            "goal": "Confirm the site loads correctly.", "effort": "1 min", "confidence": "high"
        })
        return steps

    # ── MERN ──
    elif project_type == "mern":
        steps.append({
            "step": 2, "title": "Backend Setup", "terminal": "Terminal 1",
            "working_dir": f"{repo_name}/{backend_dir}",
            "commands": [f"cd {backend_dir}", "npm install", "npm start"],
            "goal": "Install backend dependencies and start the Node/Express API server.",
            "expected_output": "Server running on port 8000 or similar",
            "effort": "3 mins", "confidence": "high"
        })
        steps.append({
            "step": 3, "title": "Frontend Setup", "terminal": "Terminal 2",
            "working_dir": f"{repo_name}/{frontend_dir}",
            "commands": [f"cd {frontend_dir}", "npm install", "npm run dev" if has_vite else "npm start"],
            "goal": "Install frontend dependencies and start the React application.",
            "expected_output": "React app running at http://localhost:3000",
            "effort": "3 mins", "confidence": "high"
        })
        steps.append({
            "step": 4, "title": "Database (MongoDB)", "terminal": "System",
            "working_dir": repo_name,
            "commands": ["Install MongoDB locally OR use MongoDB Atlas", "Ensure connection string is set in backend config"],
            "goal": "Ensure the database is accessible for the backend.",
            "effort": "5 mins", "confidence": "medium"
        })
        steps.append({
            "step": 5, "title": "Verify Application", "terminal": "Browser", "working_dir": "Web",
            "commands": ["Open http://localhost:3000"],
            "goal": "Confirm full-stack application loads correctly.",
            "important_notes": ["Backend MUST run before Frontend", "MongoDB must be active"],
            "effort": "1 min", "confidence": "high"
        })
        return steps

    # ── PHP FULLSTACK ──
    elif project_type == "php_fullstack":
        steps.append({
            "step": 2, "title": "Install XAMPP", "terminal": "System", "working_dir": "any location",
            "commands": ["Download and install XAMPP", "Ensure Apache and MySQL modules are included"],
            "goal": "Setup PHP execution environment.", "effort": "5 mins", "confidence": "high"
        })
        steps.append({
            "step": 3, "title": "Move Project to htdocs", "terminal": "System",
            "working_dir": repo_name,
            "commands": [f"Copy project folder to C:\\xampp\\htdocs\\{repo_name}"],
            "goal": "Make project accessible via localhost.", "effort": "2 mins", "confidence": "high"
        })
        steps.append({
            "step": 4, "title": "Start Services", "terminal": "XAMPP Control Panel",
            "working_dir": "XAMPP",
            "commands": ["Start Apache", "Start MySQL"],
            "goal": "Activate web server and database engine.", "effort": "1 min", "confidence": "high"
        })
        step_num = 5
        if has_sql:
            steps.append({
                "step": step_num, "title": "Setup Database", "terminal": "Browser",
                "working_dir": "phpMyAdmin",
                "commands": ["Open http://localhost/phpmyadmin", "Create a new database", "Import the .sql file from the project"],
                "goal": "Initialize MySQL database with project schema.", "effort": "3 mins", "confidence": "high"
            })
            step_num += 1
        steps.append({
            "step": step_num, "title": "Configure Database Connection", "terminal": "Editor",
            "working_dir": repo_name,
            "commands": ["Open database_con.php (or equivalent config file)", "Set: username, password, database name"],
            "goal": "Connect PHP backend to MySQL.", "effort": "2 mins", "confidence": "high"
        })
        step_num += 1
        steps.append({
            "step": step_num, "title": "Run Project", "terminal": "Browser", "working_dir": "Web",
            "commands": [f"Open http://localhost/{repo_name}"],
            "goal": "Access the PHP application.",
            "important_notes": ["NEVER use npx serve for PHP projects", "Requires Apache + MySQL running"],
            "effort": "1 min", "confidence": "high"
        })
        return steps

    # ── AI FULLSTACK ──
    elif project_type == "ai_fullstack":
        steps.append({
            "step": 2, "title": "Backend Setup", "terminal": "Terminal 1",
            "working_dir": f"{repo_name}/{backend_dir}",
            "commands": [f"cd {backend_dir}", "pip install -r requirements.txt"],
            "goal": "Install Python dependencies including AI/ML libraries.", "effort": "3 mins", "confidence": "high"
        })
        steps.append({
            "step": 3, "title": "Configure API Keys", "terminal": "Terminal 1",
            "working_dir": f"{repo_name}/{backend_dir}",
            "commands": ["Create a .env file in the backend folder", "Add: GROQ_API_KEY=your_key_here (or equivalent AI provider key)"],
            "goal": "Authenticate with the AI service provider.",
            "why": "AI features require valid API credentials to function.",
            "effort": "2 mins", "confidence": "high"
        })
        steps.append({
            "step": 4, "title": "Run Backend Server", "terminal": "Terminal 1",
            "working_dir": f"{repo_name}/{backend_dir}",
            "commands": ["uvicorn main:app --reload"],
            "goal": "Start the FastAPI backend.", "expected_output": "Uvicorn running on http://127.0.0.1:8000",
            "effort": "1 min", "confidence": "high"
        })
        steps.append({
            "step": 5, "title": "Frontend Setup", "terminal": "Terminal 2",
            "working_dir": f"{repo_name}/{frontend_dir}",
            "commands": [f"cd {frontend_dir}", "npm install", "npm run dev"],
            "goal": "Install React dependencies and start the UI.",
            "expected_output": "Vite dev server running at http://localhost:5173",
            "effort": "3 mins", "confidence": "high"
        })
        steps.append({
            "step": 6, "title": "Verify Application", "terminal": "Browser", "working_dir": "Web",
            "commands": ["Open http://localhost:5173"],
            "goal": "Confirm the AI-powered full-stack app loads and connects to backend.",
            "important_notes": ["Backend MUST run before Frontend", "API key is mandatory for AI features"],
            "effort": "1 min", "confidence": "high"
        })
        return steps

    # ── JAVA MAVEN / DEVOPS JAVA ──
    elif project_type in ("java_maven", "devops_java"):
        steps.append({
            "step": 2, "title": "Install Requirements", "terminal": "System",
            "working_dir": "any location",
            "commands": ["Ensure Java JDK 8+ is installed", "Ensure Maven is installed (mvn --version)"],
            "goal": "Verify build tools are available.", "effort": "5 mins", "confidence": "high"
        })
        steps.append({
            "step": 3, "title": "Build Project", "terminal": "Terminal 1",
            "working_dir": repo_name,
            "commands": ["mvn clean install"],
            "goal": "Compile source code and download all Maven dependencies.",
            "expected_output": "BUILD SUCCESS", "effort": "5 mins", "confidence": "high"
        })
        steps.append({
            "step": 4, "title": "Run Application", "terminal": "Terminal 1",
            "working_dir": repo_name,
            "commands": ["mvn spring-boot:run"],
            "goal": "Start the Java application.",
            "expected_output": "Started Application on port 8080", "effort": "2 mins", "confidence": "medium"
        })
        if project_type == "devops_java":
            steps.append({
                "step": 5, "title": "CI/CD Pipeline (GitHub Actions)", "terminal": "Browser",
                "working_dir": "GitHub",
                "commands": ["Check .github/workflows for pipeline config", "Pipelines run automatically on git push"],
                "goal": "Understand the automated build and deploy pipeline.",
                "effort": "2 mins", "confidence": "high"
            })
        steps.append({
            "step": 6 if project_type == "devops_java" else 5,
            "title": "Verify Application", "terminal": "Browser", "working_dir": "Web",
            "commands": ["Open http://localhost:8080"],
            "goal": "Confirm Java application is running.",
            "important_notes": ["Uses Maven build lifecycle", "CI/CD handled automatically on push" if project_type == "devops_java" else "Check console for actual port"],
            "effort": "1 min", "confidence": "high"
        })
        return steps

    # ── DEVOPS (Docker) ──
    elif project_type == "devops":
        steps.append({
            "step": 2, "title": "Build Containers", "terminal": "Terminal 1",
            "working_dir": repo_name,
            "commands": ["docker-compose build"],
            "goal": "Build Docker images for all services.", "effort": "5 mins", "confidence": "high"
        })
        steps.append({
            "step": 3, "title": "Start Services", "terminal": "Terminal 1",
            "working_dir": repo_name,
            "commands": ["docker-compose up -d"],
            "goal": "Launch all containers in detached mode.", "effort": "2 mins", "confidence": "high"
        })
        steps.append({
            "step": 4, "title": "Verify", "terminal": "Browser", "working_dir": "Web",
            "commands": ["Open http://localhost (check docker-compose for port)"],
            "goal": "Confirm containers are running and application is accessible.",
            "effort": "1 min", "confidence": "high"
        })
        return steps

    # ── PYTHON BACKEND ──
    elif project_type == "python_backend":
        steps.append({
            "step": 2, "title": "Setup Python Environment", "terminal": "Terminal 1",
            "working_dir": repo_name,
            "commands": ["python -m venv venv", "source venv/bin/activate  # or venv\\Scripts\\activate on Windows", "pip install -r requirements.txt"],
            "goal": "Create isolated environment and install dependencies.", "effort": "3 mins", "confidence": "high"
        })
        if has_env_example:
            steps.append({
                "step": 3, "title": "Configure Environment", "terminal": "Terminal 1",
                "working_dir": repo_name,
                "commands": ["cp .env.example .env", "Edit .env and add required API keys/secrets"],
                "goal": "Set application configuration.", "effort": "2 mins", "confidence": "high"
            })
        steps.append({
            "step": 4 if has_env_example else 3,
            "title": "Run Server", "terminal": "Terminal 1", "working_dir": repo_name,
            "commands": ["uvicorn main:app --reload  # or python manage.py runserver"],
            "goal": "Start the Python backend server.",
            "expected_output": "Server running on http://127.0.0.1:8000",
            "effort": "1 min", "confidence": "medium"
        })
        steps.append({
            "step": 5 if has_env_example else 4,
            "title": "Verify", "terminal": "Browser", "working_dir": "Web",
            "commands": ["Open http://localhost:8000/docs (for FastAPI) or http://localhost:8000"],
            "goal": "Confirm the API is running.", "effort": "1 min", "confidence": "high"
        })
        return steps

    # ── GENERIC FALLBACK ──
    else:
        steps.append({
            "step": 2, "title": "Explore Project", "terminal": "Terminal 1",
            "working_dir": repo_name,
            "commands": ["Read README.md for setup instructions", "Check for package.json, requirements.txt, or Makefile"],
            "goal": "Understand the project structure before running.", "effort": "5 mins", "confidence": "low"
        })
        steps.append({
            "step": 3, "title": "Install & Run", "terminal": "Terminal 1",
            "working_dir": repo_name,
            "commands": ["Follow README instructions for installation and running"],
            "goal": "Get the project running locally.", "effort": "5 mins", "confidence": "low"
        })
        return steps


def build_setup_prompt(deterministic_steps: list, level: str) -> str:
    steps_json = json.dumps(deterministic_steps, indent=2)
    return f"""You are a technical guide. I have a LOCKED setup guide:
{steps_json}

Explain these steps for a {level.upper()} developer.
- DO NOT add/remove steps or commands.
- DO NOT mix project types.
- Adapt goal/why text for the level.

<JSON_START>
{{"setup": {steps_json}}}
<JSON_END>
"""
