import re

def classify_project(files: list) -> str:
    """Strictly classifies a project based on file signals."""
    
    has_php = any(f.endswith(".php") for f in files)
    has_sql = any(f.endswith(".sql") for f in files) or any("mysql" in f.lower() for f in files)
    
    has_package = any(f.endswith("package.json") for f in files)
    has_react = any("react" in f.lower() or ".jsx" in f or ".tsx" in f for f in files)
    has_node = any("node" in f.lower() or "server.js" in f or "app.js" in f for f in files)
    has_mongo = any("mongo" in f.lower() or "mongoose" in f.lower() for f in files)
    
    has_requirements = any(f.endswith("requirements.txt") for f in files)
    has_fastapi = any("fastapi" in f.lower() or "uvicorn" in f.lower() for f in files)
    has_django = any("manage.py" in f for f in files)
    has_python = any(f.endswith(".py") for f in files)
    
    has_java = any(f.endswith(".java") for f in files)
    has_pom = any(f.endswith("pom.xml") for f in files)
    has_maven_structure = any("src/main/java" in f for f in files)
    
    has_docker = any(f.endswith("docker-compose.yml") or f.endswith("Dockerfile") for f in files)
    has_ci_cd = any(".github/workflows" in f or "gitlab-ci" in f for f in files)
    
    has_html = any(f.endswith(".html") for f in files)
    has_index_html = any(f.endswith("index.html") for f in files)
    
    # AI fullstack: React frontend + Python backend + API/model files
    has_ai_signals = any(kw in f.lower() for f in files for kw in ["openai", "langchain", "huggingface", "gemini", "gpt", "model", "inference", "embedding"])
    is_ai_fullstack = has_react and has_python and (has_requirements or has_ai_signals)
    
    # Priority 1: DevOps Java (Java + CI/CD)
    if has_java and has_ci_cd:
        return "devops_java"
    
    # Priority 2: Java Maven
    if has_java and (has_pom or has_maven_structure):
        return "java_maven"

    # Priority 3: AI Fullstack
    if is_ai_fullstack:
        return "ai_fullstack"

    # Priority 4: DevOps
    if has_docker or has_ci_cd:
        return "devops"
        
    # Priority 5: MERN
    if has_package and (has_react and (has_node or has_mongo)):
        return "mern"
        
    # Priority 6: PHP Fullstack
    if has_php:
        return "php_fullstack"
        
    # Priority 7: Python Backend
    if has_requirements or has_fastapi or has_django:
        return "python_backend"
        
    # Priority 8: Static
    if has_html and has_index_html and not has_package and not has_requirements:
        return "static"
        
    return "generic"
