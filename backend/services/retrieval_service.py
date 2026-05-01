import re

# ──────────────────────────────────────────────────────────
# INTENT & SYNONYM MAPPING
# ──────────────────────────────────────────────────────────
INTENT_MAP = {
    "authentication": ["auth", "login", "token", "user", "register", "jwt", "session"],
    "auth": ["login", "token", "user", "jwt", "session"],
    "payment": ["payment", "transaction", "checkout", "stripe", "cart", "order", "charge"],
    "database": ["db", "model", "schema", "query", "mongoose", "sequelize", "sql", "mongo"],
    "frontend": ["ui", "component", "view", "page", "react", "html", "css", "style"],
    "backend": ["api", "route", "controller", "server", "endpoint", "handler", "express", "fastapi"],
    "routing": ["route", "router", "nav", "url", "path", "endpoint"],
    "styling": ["css", "style", "theme", "tailwind", "color", "layout"],
    "setup": ["install", "run", "start", "build", "docker", "compose", "env"],
}

def retrieve_files(query: str, repo_files: list) -> list:
    """
    Lightweight Keyword-Based Retrieval (Hybrid RAG approach) with Intent Mapping.
    Takes a query and a list of file dicts: [{"path": "...", "content": "..."}, ...]
    Returns top 3-5 relevant files based on priority matching.
    """
    if not repo_files or not query:
        return []

    # 1. Extract base keywords (ignore common stop words)
    stop_words = {"what", "is", "how", "does", "the", "a", "an", "in", "on", "of", "to", "and", "or", "for", "where", "can", "i", "find", "file", "code", "explain", "show", "me", "work"}
    words = re.findall(r'\b[a-zA-Z0-9_]+\b', query.lower())
    base_keywords = {w for w in words if w not in stop_words and len(w) > 2}
    
    if not base_keywords:
        return []

    # 2. Query Expansion (Intent Mapping)
    expanded_keywords = set(base_keywords)
    for kw in base_keywords:
        if kw in INTENT_MAP:
            expanded_keywords.update(INTENT_MAP[kw])

    scored_files = []

    for f in repo_files:
        path = f.get("path", "")
        content = f.get("content", "")
        path_lower = path.lower()
        content_lower = content.lower()
        
        score = 0
        matches_count = 0
        
        # 3. Score against expanded keywords
        for kw in expanded_keywords:
            kw_matched = False
            
            # Priority 1: Exact filename match
            basename = path_lower.split("/")[-1]
            if kw == basename.split(".")[0]:
                score += 50
                kw_matched = True
            
            # Priority 2: Keyword in filename
            elif kw in basename:
                score += 20
                kw_matched = True
                
            # Priority 2.5: Keyword in path (folder name)
            elif kw in path_lower:
                score += 10
                kw_matched = True
            
            # Priority 3: Keyword in content & Function patterns
            if content_lower:
                occurrences = content_lower.count(kw)
                if occurrences > 0:
                    # Cap generic content score to 15 per keyword
                    score += min(occurrences * 2, 15)
                    kw_matched = True
                    
                    # Boost relevance: Keyword used in function/class definition
                    func_patterns = [f"def {kw}", f"function {kw}", f"class {kw}", f"const {kw} =", f"{kw} ="]
                    if any(p in content_lower for p in func_patterns):
                        score += 25  # Big boost if it's actually implemented here
                        
            if kw_matched:
                matches_count += 1
                
        # Boost Relevance: Multiple distinct mapped keywords match this file
        if matches_count > 1:
            score += (matches_count * 5)
                    
        if score > 0:
            scored_files.append({"score": score, "file": f, "matches": matches_count})

    # Sort by score descending
    scored_files.sort(key=lambda x: x["score"], reverse=True)
    
    # Return top 5 files
    top_results = [item["file"] for item in scored_files[:5]]
    return top_results
