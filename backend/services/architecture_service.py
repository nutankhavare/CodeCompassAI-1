import json

def build_deterministic_architecture(repo_name: str, files: list) -> dict:
    """Extract structural architecture from file tree to prevent AI hallucination."""
    nodes = []
    
    # 1. Frontend Detection
    has_react = any(("package.json" in f and ("react" in f or "front" in f or "client" in f)) for f in files)
    has_vue = any("vue" in f for f in files)
    has_static = any(f.endswith(".html") for f in files) and not has_react and not has_vue
    
    if has_react or has_vue:
        nodes.append({
            "name": f"Frontend ({'React' if has_react else 'Vue'})",
            "desc": "Handles UI and user interaction",
            "evidence": [f for f in files if "front" in f.lower() or "client" in f.lower()][:2]
        })
    elif has_static:
        nodes.append({
            "name": "Frontend (Static HTML/CSS)",
            "desc": "Renders the static user interface",
            "evidence": [f for f in files if f.endswith(".html")][:2]
        })
        
    # 2. Backend Detection
    has_node_backend = any(("package.json" in f and ("back" in f or "api" in f or "server" in f)) for f in files)
    has_python_backend = any(f.endswith("requirements.txt") for f in files)
    
    if has_node_backend or has_python_backend:
        nodes.append({
            "name": f"Backend ({'Node/Express' if has_node_backend else 'Python'})",
            "desc": "Processes requests and business logic",
            "evidence": [f for f in files if "back" in f.lower() or "api" in f.lower() or "server" in f.lower() or f.endswith("requirements.txt")][:2]
        })
        
    # 3. Database Detection
    has_mongo = any("mongoose" in f or "mongo" in f for f in files)
    has_sql = any("sql" in f or "prisma" in f or "sequelize" in f for f in files)
    
    if has_mongo:
        nodes.append({
            "name": "Database (MongoDB)",
            "desc": "Stores application data",
            "evidence": [f for f in files if "mongo" in f.lower() or "mongoose" in f.lower()][:2]
        })
    elif has_sql:
        nodes.append({
            "name": "Database (SQL)",
            "desc": "Stores relational application data",
            "evidence": [f for f in files if "sql" in f.lower() or "prisma" in f.lower()][:2]
        })
        
    # Fallback for monolithic / unclassified
    if not nodes:
        has_package = any(f.endswith("package.json") for f in files)
        if has_package:
            nodes.append({
                "name": "Monolithic Application", 
                "desc": "Single codebase application", 
                "evidence": ["package.json"]
            })
            
    # Build Data Flow String
    flow_parts = ["User"]
    if has_react or has_vue or has_static: flow_parts.append(nodes[0]["name"])
    if has_node_backend or has_python_backend: flow_parts.append(next((n["name"] for n in nodes if "Backend" in n["name"]), "Backend API"))
    if has_mongo: flow_parts.append("MongoDB")
    elif has_sql: flow_parts.append("SQL Database")
    
    flow_str = " → ".join(flow_parts) if len(flow_parts) > 1 else "User → Application"
    
    return {
        "nodes": nodes,
        "flow": [flow_str]
    }


def build_architecture_explain_prompt(deterministic_arch: dict, level: str) -> str:
    """Forces the AI to act purely as an explainer of the deterministic architecture."""
    arch_json = json.dumps(deterministic_arch, indent=2)
    return f"""You are an elite Software Architect analyzing a codebase for a {level.upper()} level developer.
    
I have already extracted the DETERMINISTIC architecture components by analyzing the file tree:
{arch_json}

YOUR TASK:
Explain these nodes and the data flow.
- Keep the 'name' and 'evidence' exactly as provided. Do NOT invent new nodes.
- Rewrite the 'desc' for each node to be highly accurate and specific to the {level.upper()} level.
- Keep the 'flow' structure, but you may expand it to 2-3 lines to describe the exact sequence of events.

STRICT JSON OUTPUT:
You MUST return JSON in this EXACT format:
<JSON_START>
{{
  "architecture": {{
    "nodes": [
      {{
        "name": "...",
        "desc": "...",
        "evidence": ["..."]
      }}
    ],
    "flow": [
      "..."
    ]
  }}
}}
<JSON_END>

CRITICAL RULES:
1. DO NOT return plain text. 
2. DO NOT explain outside the JSON block.
3. If you fail to return valid JSON, the system will crash.
"""
