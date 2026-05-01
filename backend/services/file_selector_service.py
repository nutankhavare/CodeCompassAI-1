from services.classification_service import classify_project

# ──────────────────────────────────────────────────────────
# EXCLUSION RULES
# ──────────────────────────────────────────────────────────
EXCLUDE_DIRS = [
    "node_modules", "dist", "build", ".git", "__pycache__", ".vscode",
    ".idea", "coverage", ".next", "target/classes", "vendor", "venv"
]
EXCLUDE_FILES = [
    ".env", ".gitignore", "package-lock.json", "yarn.lock", ".DS_Store",
    "LICENSE", "CHANGELOG", ".prettierrc", ".eslintrc", "tsconfig.json",
    ".babelrc", "jest.config", "webpack.config", "tailwind.config",
    "README.md", "readme.md"
]
EXCLUDE_EXTENSIONS = [
    ".md", ".txt", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico",
    ".webp", ".lock", ".map", ".woff", ".woff2", ".ttf", ".eot", ".mp4", ".mp3"
]

def _is_excluded(filepath: str) -> bool:
    lower = filepath.lower()
    if any(d + "/" in lower or lower.startswith(d) for d in EXCLUDE_DIRS):
        return True
    basename = filepath.split("/")[-1].lower()
    if basename in [f.lower() for f in EXCLUDE_FILES]:
        return True
    if any(lower.endswith(ext) for ext in EXCLUDE_EXTENSIONS):
        return True
    return False


# ──────────────────────────────────────────────────────────
# PATTERN MATCHING (extension + keyword search)
# ──────────────────────────────────────────────────────────
def _find_by_pattern(files: list, ext: str, keywords: list = None, used: set = None) -> str | None:
    """Find first file matching extension AND any keyword. Skips already-used files."""
    if used is None:
        used = set()
    for f in files:
        if f in used:
            continue
        if ext and not f.endswith(ext):
            continue
        if keywords:
            lower = f.lower()
            if any(kw in lower for kw in keywords):
                return f
        elif ext:
            return f
    return None

def _find_any_by_ext(files: list, ext: str, used: set, count: int = 1) -> list:
    """Find up to `count` files by extension, skipping used ones."""
    results = []
    for f in files:
        if f in used and f not in results:
            continue
        if f.endswith(ext):
            results.append(f)
            if len(results) >= count:
                break
    return results


# ──────────────────────────────────────────────────────────
# FLOW HINTS PER PROJECT TYPE
# ──────────────────────────────────────────────────────────
FLOW_HINTS = {
    "static":        ["Browser loads index.html", "CSS styles the page", "JS adds interactivity"],
    "mern":          ["Client → React UI", "React → Express API", "Express → Mongoose → MongoDB"],
    "php_fullstack": ["Browser → index.html", "Form submits to PHP", "PHP → MySQL via connection file"],
    "ai_fullstack":  ["React UI → FastAPI backend", "Backend → AI service (Groq/OpenAI)", "AI response → Frontend render"],
    "python_backend":["Client → API endpoint", "Route handler → Service logic", "Service → Database ORM"],
    "java_maven":    ["Request → Controller", "Controller → Service", "Service → Repository → DB"],
    "devops_java":   ["Code push → CI/CD trigger", "Maven build → Docker image", "Deploy to environment"],
    "devops":        ["docker-compose orchestrates services", "Each service runs in isolated container", "Networking handled by Docker"],
    "generic":       ["Entry point initializes app", "Logic processes data", "Output returned to user"],
}


# ──────────────────────────────────────────────────────────
# PER-TYPE SELECTION STRATEGIES
# ──────────────────────────────────────────────────────────
def _select_static(files, used):
    picks = []
    def add(path, reason):
        if path and path not in used:
            picks.append({"path": path, "reason": reason})
            used.add(path)

    add(_find_by_pattern(files, ".html", ["index"]), "Frontend entry point")
    add(_find_by_pattern(files, ".css", ["style", "main", "app", "global"], used), "Primary stylesheet")
    add(_find_by_pattern(files, ".js", ["script", "main", "app", "index"], used), "Main JavaScript logic")
    # Grab any remaining CSS or JS
    add(_find_by_pattern(files, ".css", None, used), "Supporting stylesheet")
    add(_find_by_pattern(files, ".js", None, used), "Supporting script")
    return picks

def _select_mern(files, used):
    picks = []
    def add(path, reason):
        if path and path not in used:
            picks.append({"path": path, "reason": reason})
            used.add(path)

    add(_find_by_pattern(files, ".js", ["server", "app", "index"], used), "Backend entry point (Express)")
    add(_find_by_pattern(files, ".js", ["route", "router", "api"], used), "API routing layer")
    add(_find_by_pattern(files, ".js", ["model", "schema", "mongoose"], used), "Database model (Mongoose)")
    add(_find_by_pattern(files, ".jsx", ["app", "main", "index"], used) or
        _find_by_pattern(files, ".tsx", ["app", "main", "index"], used), "React frontend entry")
    add(_find_by_pattern(files, ".jsx", ["component", "page", "dashboard", "home"], used) or
        _find_by_pattern(files, ".jsx", None, used), "UI component")
    return picks

def _select_php(files, used):
    picks = []
    def add(path, reason):
        if path and path not in used:
            picks.append({"path": path, "reason": reason})
            used.add(path)

    add(_find_by_pattern(files, ".html", ["index"]), "Frontend entry point")
    add(_find_by_pattern(files, ".php", ["index", "main", "app", "home"], used), "Main PHP controller")
    add(_find_by_pattern(files, ".php", ["database", "db", "connection", "config", "connect"], used), "Database connection")
    add(_find_by_pattern(files, ".php", None, used), "Backend PHP logic")
    add(_find_by_pattern(files, ".css", ["style", "main"], used) or
        _find_by_pattern(files, ".php", None, used), "Supporting file")
    return picks

def _select_ai_fullstack(files, used):
    picks = []
    def add(path, reason):
        if path and path not in used:
            picks.append({"path": path, "reason": reason})
            used.add(path)

    add(_find_by_pattern(files, ".py", ["main", "app", "server"], used), "Backend API entry point")
    add(_find_by_pattern(files, ".py", ["ai", "client", "llm", "openai", "gemini", "groq", "gpt"], used), "AI service layer")
    add(_find_by_pattern(files, ".py", ["service", "github", "handler", "util"], used), "Business logic / services")
    add(_find_by_pattern(files, ".jsx", ["app", "main", "index"], used) or
        _find_by_pattern(files, ".tsx", ["app", "main"], used), "React frontend entry")
    add(_find_by_pattern(files, ".jsx", ["dashboard", "chat", "page", "component"], used) or
        _find_by_pattern(files, ".jsx", None, used), "Key UI component")
    return picks

def _select_python(files, used):
    picks = []
    def add(path, reason):
        if path and path not in used:
            picks.append({"path": path, "reason": reason})
            used.add(path)

    add(_find_by_pattern(files, ".py", ["main", "app", "server", "wsgi"], used), "Application entry point")
    add(_find_by_pattern(files, ".py", ["route", "view", "api", "endpoint", "url"], used), "API routing layer")
    add(_find_by_pattern(files, ".py", ["model", "schema", "database", "orm"], used), "Data models")
    add(_find_by_pattern(files, ".py", ["service", "handler", "util", "helper"], used), "Business logic")
    add(_find_by_pattern(files, ".py", None, used), "Supporting Python module")
    return picks

def _select_java(files, used):
    picks = []
    def add(path, reason):
        if path and path not in used:
            picks.append({"path": path, "reason": reason})
            used.add(path)

    add(_find_by_pattern(files, ".xml", ["pom"]), "Maven build configuration")
    add(_find_by_pattern(files, ".java", ["application", "main", "app", "starter"], used), "Application entry point")
    # Auto-select 3 important Java files by role
    add(_find_by_pattern(files, ".java", ["controller", "resource", "rest", "api"], used), "REST controller")
    add(_find_by_pattern(files, ".java", ["service", "handler", "logic"], used), "Service layer")
    add(_find_by_pattern(files, ".java", ["model", "entity", "dto", "domain", "repository"], used), "Data model / repository")
    return picks

def _select_devops_java(files, used):
    picks = []
    def add(path, reason):
        if path and path not in used:
            picks.append({"path": path, "reason": reason})
            used.add(path)

    add(_find_by_pattern(files, ".java", ["application", "main", "app"], used), "Java application entry")
    add(_find_by_pattern(files, ".xml", ["pom"]), "Maven build configuration")
    # Docker
    docker = next((f for f in files if "dockerfile" in f.lower() and f not in used), None)
    add(docker, "Container build instructions")
    compose = next((f for f in files if "docker-compose" in f.lower() and f not in used), None)
    add(compose, "Service orchestration")
    # CI/CD
    ci = next((f for f in files if (".github/workflows" in f.lower() or "gitlab-ci" in f.lower()) and f not in used), None)
    add(ci, "CI/CD pipeline configuration")
    return picks

def _select_devops(files, used):
    picks = []
    def add(path, reason):
        if path and path not in used:
            picks.append({"path": path, "reason": reason})
            used.add(path)

    compose = next((f for f in files if "docker-compose" in f.lower() and f not in used), None)
    add(compose, "Service orchestration")
    docker = next((f for f in files if "dockerfile" in f.lower() and f not in used), None)
    add(docker, "Container build instructions")
    ci = next((f for f in files if (".github/workflows" in f.lower() or "gitlab-ci" in f.lower()) and f not in used), None)
    add(ci, "CI/CD pipeline")
    add(_find_by_pattern(files, ".py", ["main", "app", "server"], used) or
        _find_by_pattern(files, ".js", ["main", "app", "server", "index"], used), "Application entry")
    add(_find_by_pattern(files, ".yml", None, used) or
        _find_by_pattern(files, ".yaml", None, used), "Configuration file")
    return picks

def _select_generic(files, used):
    picks = []
    def add(path, reason):
        if path and path not in used:
            picks.append({"path": path, "reason": reason})
            used.add(path)

    add(_find_by_pattern(files, ".py", ["main", "app"]) or
        _find_by_pattern(files, ".js", ["main", "app", "index"]) or
        _find_by_pattern(files, ".html", ["index"]), "Possible entry point")
    add(_find_by_pattern(files, ".json", ["package"], used), "Dependency manifest")
    # Fill with any code files
    code_exts = (".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".php", ".html", ".css")
    for f in files:
        if f not in used and any(f.endswith(e) for e in code_exts):
            add(f, "Project source file")
            if len(picks) >= 5:
                break
    return picks


# ──────────────────────────────────────────────────────────
# MAIN ENTRY POINT
# ──────────────────────────────────────────────────────────
SELECTORS = {
    "static": _select_static,
    "mern": _select_mern,
    "php_fullstack": _select_php,
    "ai_fullstack": _select_ai_fullstack,
    "python_backend": _select_python,
    "java_maven": _select_java,
    "devops_java": _select_devops_java,
    "devops": _select_devops,
    "generic": _select_generic,
}

def select_architecture_files(files: list) -> list:
    """Select exactly 5 architecturally important files with flow hints."""
    project_type = classify_project(files)
    clean = [f for f in files if not _is_excluded(f)]
    used = set()

    selector = SELECTORS.get(project_type, _select_generic)
    selected = selector(clean, used)

    # Backfill to guarantee 5
    if len(selected) < 5:
        code_exts = (".py", ".js", ".jsx", ".tsx", ".ts", ".java", ".php", ".html", ".css", ".xml", ".yml", ".json")
        for f in clean:
            if f not in used and any(f.endswith(ext) for ext in code_exts):
                selected.append({"path": f, "reason": "Supporting project file"})
                used.add(f)
                if len(selected) >= 5:
                    break

    result = selected[:5]

    # Attach flow hints
    flow = FLOW_HINTS.get(project_type, FLOW_HINTS["generic"])

    return {
        "project_type": project_type,
        "selected_files": result,
        "flow_hint": flow
    }
