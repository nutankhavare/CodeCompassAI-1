from services.classification_service import classify_project

# ──────────────────────────────────────────────────────────
# HELPERS
# ──────────────────────────────────────────────────────────
def _find_file(files: list, keywords: list, extension: str = None) -> str | None:
    """Finds the FIRST real file that matches keywords and/or extension. No duplicates."""
    for f in files:
        name = f.lower()
        ext_match = not extension or f.endswith(extension)
        kw_match = not keywords or any(kw in name for kw in keywords)
        if ext_match and kw_match:
            return f
    return None

def _find_dir(files: list, keywords: list) -> str | None:
    """Finds the first directory segment matching keywords."""
    seen = set()
    for f in files:
        parts = f.split("/")
        for part in parts[:-1]:
            if part in seen:
                continue
            seen.add(part)
            if any(kw in part.lower() for kw in keywords):
                return part
    return None

def _build_point(order: int, path: str, title: str, desc: str, next_step: str) -> dict:
    return {
        "order": order,
        "path": path,
        "title": title,
        "desc": desc,
        "next_step": next_step,
        "confidence": "high"
    }

# ──────────────────────────────────────────────────────────
# TEMPLATES PER PROJECT TYPE
# ──────────────────────────────────────────────────────────
def _php_start_points(files: list) -> list:
    """Finds real PHP entry points in strict execution order."""
    points = []
    seen = set()

    def add(path, title, desc, next_step):
        if path and path not in seen:
            seen.add(path)
            points.append(_build_point(len(points) + 1, path, title, desc, next_step))

    # 1. Frontend entry
    index = _find_file(files, ["index"], ".html") or _find_file(files, ["index"], ".php")
    # 2. Backend folder hint
    backend_dir = _find_dir(files, ["backend", "back-end", "php", "server", "api"])
    backend_sample = next((f for f in files if backend_dir and f.startswith(backend_dir)), None)
    # 3. DB connection
    db_file = _find_file(files, ["database", "db", "connection", "config"], ".php") or \
              _find_file(files, ["database", "db", "connect"], ".php")
    # 4. Main PHP controller
    main_php = _find_file(files, ["index", "main", "app", "home"], ".php")
    # 5. Frontend folder
    frontend_dir = _find_dir(files, ["frontend", "front-end", "assets", "static", "public"])
    frontend_sample = next((f for f in files if frontend_dir and f.startswith(frontend_dir)), None)

    add(index, "Application Entry Point (HTML)", "The main HTML page that users see when they open the project.", backend_sample or db_file or "next file")
    if backend_dir:
        add(backend_sample or backend_dir, "Backend Folder", "Contains all server-side PHP logic.", db_file or "database file")
    add(db_file, "Database Connection File", "Establishes connection to MySQL. Configure credentials here.", main_php or "main PHP file")
    add(main_php, "Main PHP Controller", "Core PHP logic handling requests and rendering responses.", frontend_sample or "frontend assets")

    return points[:4]


def _mern_start_points(files: list) -> list:
    points = []
    seen = set()

    def add(path, title, desc, next_step):
        if path and path not in seen:
            seen.add(path)
            points.append(_build_point(len(points) + 1, path, title, desc, next_step))

    entry_jsx = _find_file(files, ["app", "main", "index"], ".jsx") or _find_file(files, ["app", "main"], ".tsx")
    router    = _find_file(files, ["route", "router", "api", "index"], ".js")
    server    = _find_file(files, ["server", "app", "index"], ".js")
    model     = _find_file(files, ["model", "schema", "mongoose"], ".js")

    add(entry_jsx, "React Application Entry", "Root React component that bootstraps the entire UI.", router or server)
    add(server, "Backend Entry Point (Node)", "Initializes the Express server and registers all routes.", router or model)
    add(router, "API Routes", "Defines the REST endpoints connecting the frontend to the backend.", model)
    add(model, "Database Model (Mongoose)", "Schema definition for MongoDB. Defines data shape and validators.", entry_jsx)

    return points[:4]


def _static_start_points(files: list) -> list:
    points = []
    seen = set()

    def add(path, title, desc, next_step):
        if path and path not in seen:
            seen.add(path)
            points.append(_build_point(len(points) + 1, path, title, desc, next_step))

    index = _find_file(files, ["index"], ".html")
    css   = _find_file(files, ["style", "main", "app"], ".css")
    js    = _find_file(files, ["script", "main", "app", "index"], ".js")
    assets_dir = _find_dir(files, ["images", "assets", "img"])
    assets_sample = next((f for f in files if assets_dir and f.startswith(assets_dir)), None)

    add(index, "HTML Entry Point", "The main page structure of the website.", css)
    add(css, "Main Stylesheet", "Controls all visual styling, layout, and animations.", js)
    add(js, "JavaScript Logic", "Handles interactivity and any dynamic content on the page.", assets_sample or index)
    if assets_sample:
        add(assets_sample, "Assets Folder", "Contains images, fonts, and other static resources.", index)

    return points[:4]


def _python_start_points(files: list) -> list:
    points = []
    seen = set()

    def add(path, title, desc, next_step):
        if path and path not in seen:
            seen.add(path)
            points.append(_build_point(len(points) + 1, path, title, desc, next_step))

    main_py  = _find_file(files, ["main", "app", "server"], ".py")
    routes   = _find_file(files, ["route", "router", "api", "views"], ".py")
    models   = _find_file(files, ["model", "schema", "database"], ".py")
    reqs     = _find_file(files, ["requirements"], ".txt")

    add(main_py, "Application Entry Point", "Initializes the FastAPI/Django/Flask server.", routes or models)
    add(routes, "Routes / Views", "Defines all API endpoints and request handlers.", models)
    add(models, "Data Models", "Defines database schemas and ORM mappings.", reqs)
    add(reqs, "Requirements File", "Lists all Python dependencies needed to run the project.", main_py)

    return points[:4]


def _devops_start_points(files: list) -> list:
    points = []
    seen = set()

    def add(path, title, desc, next_step):
        if path and path not in seen:
            seen.add(path)
            points.append(_build_point(len(points) + 1, path, title, desc, next_step))

    compose   = _find_file(files, ["docker-compose"], ".yml") or _find_file(files, ["docker-compose"], ".yaml")
    dockerfile= _find_file(files, ["dockerfile"], "")
    ci_file   = next((f for f in files if ".github/workflows" in f.lower() or "gitlab-ci" in f.lower()), None)
    entry     = _find_file(files, ["main", "app", "index", "server"], ".py") or \
                _find_file(files, ["main", "app", "index", "server"], ".js")

    add(compose, "Docker Compose File", "Defines and orchestrates all application services.", dockerfile)
    add(dockerfile, "Dockerfile", "Instructions for building the container image.", ci_file or entry)
    add(ci_file, "CI/CD Pipeline", "Automated build, test and deploy configuration.", entry)
    add(entry, "Application Entry", "The core application that runs inside the container.", compose)

    return points[:4]


def _ai_fullstack_start_points(files: list) -> list:
    points = []
    seen = set()

    def add(path, title, desc, next_step):
        if path and path not in seen:
            seen.add(path)
            points.append(_build_point(len(points) + 1, path, title, desc, next_step))

    entry_jsx = _find_file(files, ["app", "main", "index"], ".jsx") or _find_file(files, ["app", "main"], ".tsx")
    main_py   = _find_file(files, ["main", "app", "server"], ".py")
    ai_file   = _find_file(files, ["openai", "gemini", "langchain", "gpt", "model", "ai", "llm"], ".py")
    reqs      = _find_file(files, ["requirements"], ".txt")

    add(entry_jsx, "React Frontend Entry", "Main UI component that sends queries to the AI-powered backend.", main_py)
    add(main_py,   "Python Backend Entry", "API server that orchestrates calls to AI/ML services.", ai_file or reqs)
    add(ai_file,   "AI Service Layer",     "Core file handling AI API calls, prompt building, or model inference.", reqs)
    add(reqs,      "Requirements File",    "Lists all Python packages including AI libraries like langchain or openai.", entry_jsx)

    return points[:4]


def _java_maven_start_points(files: list) -> list:
    points = []
    seen = set()

    def add(path, title, desc, next_step):
        if path and path not in seen:
            seen.add(path)
            points.append(_build_point(len(points) + 1, path, title, desc, next_step))

    pom      = _find_file(files, ["pom"], ".xml")
    main_java= _find_file(files, ["main", "app", "application", "starter"], ".java")
    service  = _find_file(files, ["service", "controller", "handler", "router"], ".java")
    model    = _find_file(files, ["model", "entity", "dto", "domain"], ".java")

    add(pom,       "Maven Build File (pom.xml)", "Defines Java dependencies, build plugins, and project metadata.", main_java)
    add(main_java, "Application Entry Point",    "Main Java class that bootstraps the application (e.g., Spring Boot).", service)
    add(service,   "Service / Controller Layer", "Handles business logic and incoming HTTP request routing.", model)
    add(model,     "Data Model / Entity",        "Java class representing a database entity or data transfer object.", pom)

    return points[:4]


def _devops_java_start_points(files: list) -> list:
    points = []
    seen = set()

    def add(path, title, desc, next_step):
        if path and path not in seen:
            seen.add(path)
            points.append(_build_point(len(points) + 1, path, title, desc, next_step))

    main_java  = _find_file(files, ["main", "app", "application"], ".java")
    pom        = _find_file(files, ["pom"], ".xml")
    dockerfile = _find_file(files, ["dockerfile"], "")
    ci_file    = next((f for f in files if ".github/workflows" in f.lower() or "gitlab-ci" in f.lower()), None)

    add(main_java,  "Java Application Entry", "Core application class compiled and packaged by Maven.", pom)
    add(pom,        "Maven Configuration",    "Defines build lifecycle and dependencies; produces the deployable JAR.", dockerfile)
    add(dockerfile, "Dockerfile",             "Instructions for packaging the JAR inside a container image.", ci_file)
    add(ci_file,    "CI/CD Pipeline",         "Automated workflow: build, test, push Docker image, and deploy.", main_java)

    return points[:4]


# ──────────────────────────────────────────────────────────
# MAIN FACTORY
# ──────────────────────────────────────────────────────────
def build_deterministic_start_points(files: list) -> list:
    """Returns strictly ordered, deduplicated, real-path start points."""
    project_type = classify_project(files)
    
    if project_type == "php_fullstack":
        points = _php_start_points(files)
    elif project_type == "mern":
        points = _mern_start_points(files)
    elif project_type == "static":
        points = _static_start_points(files)
    elif project_type == "python_backend":
        points = _python_start_points(files)
    elif project_type == "devops":
        points = _devops_start_points(files)
    elif project_type == "ai_fullstack":
        points = _ai_fullstack_start_points(files)
    elif project_type == "java_maven":
        points = _java_maven_start_points(files)
    elif project_type == "devops_java":
        points = _devops_java_start_points(files)
    else:
        # Generic: grab first 4 meaningful non-config files
        meaningful = [f for f in files if not any(f.endswith(x) for x in [".md", ".gitignore", ".env", ".lock"])]
        points = [
            _build_point(i + 1, f, f"Source File {i + 1}", "Identified as a key project file.", meaningful[i + 1] if i + 1 < len(meaningful) else meaningful[0])
            for i, f in enumerate(meaningful[:4])
        ]
    
    # Final Validation: Ensure no duplicates, all paths valid (not None)
    seen = set()
    clean = []
    for p in points:
        if p["path"] and p["path"] not in seen:
            seen.add(p["path"])
            p["order"] = len(clean) + 1
            clean.append(p)

    # Pad to at least 2 if needed
    while len(clean) < 2:
        clean.append(_build_point(len(clean) + 1, "See README.md", "README Overview", "Read the project documentation.", "any file"))

    return clean


def build_start_points_explain_prompt(points: list, level: str) -> str:
    """Strictly forces AI to only adapt explanations, never change structure."""
    import json
    points_json = json.dumps(points, indent=2)
    return f"""You are a senior engineering mentor helping a {level.upper()} developer explore a codebase.

I have determined the EXACT entry points for this project:
{points_json}

YOUR TASK:
Adapt the 'desc' field for each entry point to suit the {level.upper()} level.
- BEGINNER: Explain in plain English what the file does. No code or technical jargon.
- INTERMEDIATE: Explain what the file does AND how it connects to the next file.
- ADVANCED: Describe the execution flow, key functions, and design patterns used in this file.

STRICT RULES:
- DO NOT change 'path', 'title', 'order', or 'next_step'.
- DO NOT add new entry points.
- DO NOT invent file names or features.
- DO NOT mention admin dashboards, payment systems, or any feature not evident from the file name.

STRICT JSON OUTPUT:
<JSON_START>
{{
  "start_points": [
    {{
      "order": 1,
      "path": "...",
      "title": "...",
      "desc": "...",
      "next_step": "...",
      "confidence": "high"
    }}
  ]
}}
<JSON_END>
"""
