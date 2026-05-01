import json
from services.classification_service import classify_project
from services.file_selector_service import select_architecture_files

# ──────────────────────────────────────────────────────────
# CONNECTION TYPES
# ──────────────────────────────────────────────────────────
CONN_TYPES = {
    "http":     "HTTP Request",
    "render":   "Renders",
    "query":    "DB Query",
    "call":     "Function Call",
    "import":   "Imports",
    "build":    "Build Output",
    "deploy":   "Deploys",
    "trigger":  "Triggers",
    "serve":    "Serves",
}

# ──────────────────────────────────────────────────────────
# PER-TYPE ARCHITECTURE TEMPLATES
# ──────────────────────────────────────────────────────────
def _build_static(selected, flow):
    nodes = [
        {"name": "Client Browser",  "role": "entry",    "desc": "User's browser loads the page",        "evidence": _evidence(selected, "entry")},
        {"name": "HTML Structure",  "role": "frontend", "desc": "Page layout and semantic content",     "evidence": _evidence(selected, "entry")},
        {"name": "CSS Styling",     "role": "style",    "desc": "Visual design, layout, animations",    "evidence": _evidence(selected, "stylesheet")},
        {"name": "JavaScript",     "role": "logic",    "desc": "Interactivity and dynamic behavior",   "evidence": _evidence(selected, "logic", "script")},
    ]
    connections = [
        {"from": "Client Browser", "to": "HTML Structure", "type": CONN_TYPES["http"],   "label": "Loads page"},
        {"from": "HTML Structure", "to": "CSS Styling",     "type": CONN_TYPES["import"], "label": "Links stylesheet"},
        {"from": "HTML Structure", "to": "JavaScript",     "type": CONN_TYPES["import"], "label": "Loads script"},
    ]
    return nodes, connections

def _build_mern(selected, flow):
    nodes = [
        {"name": "React Frontend",  "role": "frontend", "desc": "Single Page Application handling UI",           "evidence": _evidence(selected, "React", "frontend", "jsx")},
        {"name": "Express API",     "role": "api",      "desc": "REST API handling HTTP requests",               "evidence": _evidence(selected, "Express", "route", "api")},
        {"name": "Business Logic",  "role": "service",  "desc": "Controllers and middleware processing requests", "evidence": _evidence(selected, "service", "controller")},
        {"name": "MongoDB",         "role": "database",  "desc": "NoSQL database for data persistence",           "evidence": _evidence(selected, "model", "mongoose", "schema")},
    ]
    connections = [
        {"from": "React Frontend", "to": "Express API",    "type": CONN_TYPES["http"],  "label": "API calls (fetch/axios)"},
        {"from": "Express API",    "to": "Business Logic", "type": CONN_TYPES["call"],  "label": "Route → handler"},
        {"from": "Business Logic", "to": "MongoDB",        "type": CONN_TYPES["query"], "label": "Mongoose CRUD"},
    ]
    return nodes, connections

def _build_php(selected, flow):
    nodes = [
        {"name": "HTML Frontend",   "role": "frontend", "desc": "User-facing HTML pages and forms",        "evidence": _evidence(selected, "html", "frontend", "index")},
        {"name": "PHP Backend",     "role": "api",      "desc": "Server-side request handling and logic",  "evidence": _evidence(selected, "php", "controller", "main")},
        {"name": "MySQL Database",  "role": "database",  "desc": "Relational database for structured data", "evidence": _evidence(selected, "database", "db", "connection")},
        {"name": "Apache Server",   "role": "runtime",  "desc": "Serves PHP files via XAMPP/WAMP",        "evidence": ["XAMPP/WAMP"]},
    ]
    connections = [
        {"from": "HTML Frontend",  "to": "PHP Backend",    "type": CONN_TYPES["http"],   "label": "Form submit / page request"},
        {"from": "PHP Backend",    "to": "MySQL Database", "type": CONN_TYPES["query"],  "label": "SQL queries via mysqli/PDO"},
        {"from": "Apache Server",  "to": "PHP Backend",    "type": CONN_TYPES["serve"],  "label": "Executes PHP scripts"},
    ]
    return nodes, connections

def _build_ai_fullstack(selected, flow):
    nodes = [
        {"name": "React Frontend",    "role": "frontend", "desc": "UI for interacting with AI features",       "evidence": _evidence(selected, "React", "jsx", "frontend")},
        {"name": "Python Backend",    "role": "api",      "desc": "FastAPI server orchestrating AI calls",      "evidence": _evidence(selected, "main.py", "app.py", "server")},
        {"name": "AI Service Layer",  "role": "service",  "desc": "Handles prompt building and LLM API calls",  "evidence": _evidence(selected, "ai", "client", "llm", "groq", "openai")},
        {"name": "External AI API",   "role": "external", "desc": "Groq / OpenAI / Gemini model endpoints",    "evidence": ["API Key in .env"]},
    ]
    connections = [
        {"from": "React Frontend",   "to": "Python Backend",   "type": CONN_TYPES["http"],  "label": "fetch() to /analyze, /chat"},
        {"from": "Python Backend",   "to": "AI Service Layer", "type": CONN_TYPES["call"],  "label": "Prompt → generate_ai_response()"},
        {"from": "AI Service Layer", "to": "External AI API",  "type": CONN_TYPES["http"],  "label": "REST call to LLM provider"},
    ]
    return nodes, connections

def _build_python(selected, flow):
    nodes = [
        {"name": "API Server",     "role": "entry",    "desc": "FastAPI/Django application entry point", "evidence": _evidence(selected, "main", "app", "server")},
        {"name": "Routes / Views", "role": "api",      "desc": "Endpoint definitions and request routing", "evidence": _evidence(selected, "route", "view", "api")},
        {"name": "Services",       "role": "service",  "desc": "Business logic and data processing",    "evidence": _evidence(selected, "service", "handler", "util")},
        {"name": "Database ORM",   "role": "database",  "desc": "SQLAlchemy/Django ORM models",           "evidence": _evidence(selected, "model", "schema", "database")},
    ]
    connections = [
        {"from": "API Server",     "to": "Routes / Views", "type": CONN_TYPES["call"],  "label": "Registers endpoints"},
        {"from": "Routes / Views", "to": "Services",       "type": CONN_TYPES["call"],  "label": "Handler → service function"},
        {"from": "Services",       "to": "Database ORM",   "type": CONN_TYPES["query"], "label": "ORM queries"},
    ]
    return nodes, connections

def _build_java(selected, flow):
    nodes = [
        {"name": "Spring Boot App",  "role": "entry",    "desc": "Application bootstrap via @SpringBootApplication", "evidence": _evidence(selected, "Application", "Main", "Starter")},
        {"name": "REST Controller",  "role": "api",      "desc": "Handles HTTP requests via @RestController",       "evidence": _evidence(selected, "Controller", "Resource", "Rest")},
        {"name": "Service Layer",    "role": "service",  "desc": "Business logic via @Service beans",               "evidence": _evidence(selected, "Service", "Handler")},
        {"name": "Data Repository",  "role": "database",  "desc": "JPA Repository for database operations",          "evidence": _evidence(selected, "Model", "Entity", "Repository")},
        {"name": "Maven Build",      "role": "build",    "desc": "Dependency management and build lifecycle",        "evidence": _evidence(selected, "pom.xml")},
    ]
    connections = [
        {"from": "Spring Boot App", "to": "REST Controller", "type": CONN_TYPES["call"],   "label": "Component scan"},
        {"from": "REST Controller", "to": "Service Layer",   "type": CONN_TYPES["call"],   "label": "@Autowired injection"},
        {"from": "Service Layer",   "to": "Data Repository", "type": CONN_TYPES["query"],  "label": "JPA queries"},
        {"from": "Maven Build",     "to": "Spring Boot App", "type": CONN_TYPES["build"],  "label": "mvn package → JAR"},
    ]
    return nodes, connections

def _build_devops_java(selected, flow):
    nodes = [
        {"name": "Java Application", "role": "entry",    "desc": "Core application source code",                  "evidence": _evidence(selected, "Application", "Main", "java")},
        {"name": "Maven Build",       "role": "build",    "desc": "Compiles and packages the application",          "evidence": _evidence(selected, "pom.xml")},
        {"name": "Docker Container",  "role": "runtime",  "desc": "Containerized deployment environment",          "evidence": _evidence(selected, "Dockerfile", "docker")},
        {"name": "CI/CD Pipeline",    "role": "deploy",   "desc": "Automated build, test, and deploy on push",     "evidence": _evidence(selected, "workflows", "ci", "deploy")},
    ]
    connections = [
        {"from": "Java Application", "to": "Maven Build",      "type": CONN_TYPES["build"],   "label": "mvn clean package"},
        {"from": "Maven Build",      "to": "Docker Container", "type": CONN_TYPES["build"],   "label": "JAR → Docker image"},
        {"from": "CI/CD Pipeline",   "to": "Maven Build",      "type": CONN_TYPES["trigger"], "label": "On push → build job"},
        {"from": "CI/CD Pipeline",   "to": "Docker Container", "type": CONN_TYPES["deploy"],  "label": "Push image → deploy"},
    ]
    return nodes, connections

def _build_devops(selected, flow):
    nodes = [
        {"name": "Application Code",  "role": "entry",   "desc": "Core application source",                  "evidence": _evidence(selected, "main", "app", "server")},
        {"name": "Docker Compose",     "role": "runtime", "desc": "Multi-service orchestration",              "evidence": _evidence(selected, "docker-compose")},
        {"name": "Dockerfile",         "role": "build",   "desc": "Container image build instructions",       "evidence": _evidence(selected, "Dockerfile")},
        {"name": "CI/CD Pipeline",     "role": "deploy",  "desc": "Automated build and deployment workflows", "evidence": _evidence(selected, "workflows", "ci")},
    ]
    connections = [
        {"from": "Application Code", "to": "Dockerfile",     "type": CONN_TYPES["build"],   "label": "COPY into image"},
        {"from": "Dockerfile",       "to": "Docker Compose", "type": CONN_TYPES["build"],   "label": "Image used by service"},
        {"from": "CI/CD Pipeline",   "to": "Docker Compose", "type": CONN_TYPES["trigger"], "label": "Auto deploy on push"},
    ]
    return nodes, connections

def _build_generic(selected, flow):
    nodes = [
        {"name": "Entry Point",   "role": "entry",   "desc": "Main application file",   "evidence": _evidence(selected, "main", "app", "index")},
        {"name": "Core Logic",    "role": "service", "desc": "Primary business logic",   "evidence": [s["path"] for s in selected[1:3]] if len(selected) > 2 else ["source files"]},
    ]
    connections = [
        {"from": "Entry Point", "to": "Core Logic", "type": CONN_TYPES["call"], "label": "Executes"},
    ]
    return nodes, connections


# ──────────────────────────────────────────────────────────
# HELPERS
# ──────────────────────────────────────────────────────────
def _evidence(selected: list, *keywords) -> list:
    """Find evidence files from selected list matching any keyword."""
    matches = []
    for s in selected:
        path = s["path"].lower() if isinstance(s, dict) else s.lower()
        raw = s["path"] if isinstance(s, dict) else s
        if any(kw.lower() in path for kw in keywords):
            matches.append(raw)
    return matches[:2] if matches else ["Detected via project structure"]

def _calc_confidence(nodes: list) -> dict:
    """Calculate confidence based on how many nodes have real file evidence."""
    real = sum(1 for n in nodes if n["evidence"] and n["evidence"][0] != "Detected via project structure")
    total = len(nodes)
    if real == total:
        return {"level": "High", "reason": f"All {total} architectural layers have file evidence."}
    elif real >= total * 0.6:
        return {"level": "Medium", "reason": f"{real}/{total} layers have direct file evidence."}
    else:
        return {"level": "Low", "reason": f"Only {real}/{total} layers confirmed. Some are inferred."}


# ──────────────────────────────────────────────────────────
# BUILDERS MAP
# ──────────────────────────────────────────────────────────
BUILDERS = {
    "static": _build_static,
    "mern": _build_mern,
    "php_fullstack": _build_php,
    "ai_fullstack": _build_ai_fullstack,
    "python_backend": _build_python,
    "java_maven": _build_java,
    "devops_java": _build_devops_java,
    "devops": _build_devops,
    "generic": _build_generic,
}


# ──────────────────────────────────────────────────────────
# MAIN API
# ──────────────────────────────────────────────────────────
def build_deterministic_architecture(repo_name: str, files: list) -> dict:
    """Build a complete architecture with nodes, connections, flow, and confidence."""
    file_selection = select_architecture_files(files)
    project_type = file_selection["project_type"]
    selected = file_selection["selected_files"]
    flow_hint = file_selection["flow_hint"]

    builder = BUILDERS.get(project_type, _build_generic)
    nodes, connections = builder(selected, flow_hint)

    confidence = _calc_confidence(nodes)

    return {
        "nodes": nodes,
        "connections": connections,
        "flow": flow_hint,
        "confidence": confidence
    }


def build_architecture_explain_prompt(deterministic_arch: dict, level: str) -> str:
    arch_json = json.dumps(deterministic_arch, indent=2)
    return f"""You are a Software Architect explaining a system to a {level.upper()} developer.

I have analyzed the project and built this DETERMINISTIC architecture:
{arch_json}

YOUR TASK:
Rewrite 'desc' for each node to be insightful for the {level.upper()} level.
Keep 'name', 'role', 'evidence', 'connections', and 'flow' exactly as provided.

STRICT RULES:
- DO NOT invent new nodes or connections.
- DO NOT change evidence or flow.
- DO NOT mention features not evident from file names.

STRICT JSON OUTPUT:
<JSON_START>
{{
  "architecture": {{
    "nodes": [...],
    "connections": [...],
    "flow": [...],
    "confidence": {{...}}
  }}
}}
<JSON_END>
"""
