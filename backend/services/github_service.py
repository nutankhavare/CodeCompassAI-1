import requests
import base64
import re
import os
import concurrent.futures
from dotenv import load_dotenv

load_dotenv()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
print("Using GitHub Token:", bool(GITHUB_TOKEN))

def _get_headers():
    """Return standard GitHub API headers, including auth token if available."""
    headers = {"Accept": "application/vnd.github.v3+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"
    return headers

def _check_rate_limit(resp):
    """Check if the response indicates a GitHub API rate limit error."""
    if resp.status_code == 403 and "rate limit" in resp.text.lower():
        raise ValueError("GitHub rate limit reached")

# ──────────────────────────────────────────────
# Priority order for picking code samples
# ──────────────────────────────────────────────
PRIORITY_FILES = [
    # Main Entry Files
    "main.py", "app.py", "server.py", "index.js", "index.ts", "server.js",
    "App.jsx", "App.tsx", "main.js", "main.ts",
    
    # Routes & Controllers
    "routes.py", "views.py", "controllers.js", "routes.js",
    
    # Models & Services
    "models.py", "schema.py", "services.js", "models.js",
    
    # Config & Infrastructure
    "package.json", "requirements.txt", "docker-compose.yml", "Dockerfile", "next.config.js"
]

MAX_CODE_FILES   = 5    # Task 6: max 5 files
MAX_LINES_FILE   = 250  # Task 2: max 250 lines per file


def parse_repo_url(repo_url: str):
    """Extract owner and repo name from a GitHub URL."""
    pattern = r"github\.com[/:]([^/]+)/([^/.]+)"
    match = re.search(pattern, repo_url)
    if not match:
        raise ValueError(f"Invalid GitHub URL: {repo_url}")
    return match.group(1), match.group(2)


def fetch_readme(owner: str, repo: str) -> str:
    """Fetch and decode the README from a GitHub repo."""
    url = f"https://api.github.com/repos/{owner}/{repo}/readme"
    headers = _get_headers()

    resp = requests.get(url, headers=headers, timeout=10)
    _check_rate_limit(resp)
    
    if resp.status_code == 404:
        return ""
    resp.raise_for_status()

    data     = resp.json()
    content  = data.get("content", "")
    encoding = data.get("encoding", "base64")

    if encoding == "base64" and content:
        return base64.b64decode(content).decode("utf-8", errors="replace")
    return content


def fetch_file_tree(owner: str, repo: str) -> list:
    """Fetch the full file tree (blob paths only) from main or master branch."""
    for branch in ["main", "master"]:
        url     = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
        headers = _get_headers()
        resp    = requests.get(url, headers=headers, timeout=10)
        _check_rate_limit(resp)

        if resp.status_code == 200:
            tree = resp.json().get("tree", [])
            return [item["path"] for item in tree if item.get("type") == "blob"]

    return []


# ──────────────────────────────────────────────
# TASK 1: Fetch individual file content
# ──────────────────────────────────────────────
def fetch_file_content(owner: str, repo: str, path: str) -> str:
    """
    Fetch and decode content of a single file via GitHub Contents API.
    Returns first MAX_LINES_FILE lines only.
    Returns empty string on failure.
    """
    url     = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
    headers = _get_headers()

    try:
        resp = requests.get(url, headers=headers, timeout=10)
        _check_rate_limit(resp)
        
        if resp.status_code != 200:
            return ""

        data = resp.json()

        # Skip large files (>100KB raw) to avoid token bloat
        if data.get("size", 0) > 100_000:
            return f"# [{path}] File too large to display ({data['size']} bytes)"

        encoding = data.get("encoding", "base64")
        content  = data.get("content", "")

        if encoding == "base64" and content:
            decoded = base64.b64decode(content).decode("utf-8", errors="replace")
        else:
            decoded = content

        # Task 2: Limit to MAX_LINES_FILE lines
        lines     = decoded.split("\n")
        truncated = len(lines) > MAX_LINES_FILE
        snippet   = "\n".join(lines[:MAX_LINES_FILE])

        if truncated:
            snippet += f"\n# ... [{path}] truncated at {MAX_LINES_FILE} lines"

        return snippet

    except Exception as e:
        return f"# [{path}] Could not fetch: {str(e)}"


# ──────────────────────────────────────────────
# TASK 3: Pick and fetch top N important files
# ──────────────────────────────────────────────
def fetch_code_samples(owner: str, repo: str, all_files: list) -> dict:
    """
    Pick the most important files from the file tree and fetch their content.
    Returns dict: { "path/to/file.py": "...code..." }
    Caps at MAX_CODE_FILES files and ~1500-2000 total lines.
    """
    selected = []

    # Priority 1: match PRIORITY_FILES by basename (preserve full path)
    priority_set = {p.lower() for p in PRIORITY_FILES}
    for path in all_files:
        basename = os.path.basename(path).lower()
        if basename in priority_set:
            selected.append(path)
        if len(selected) >= MAX_CODE_FILES:
            break

    # Priority 2: Architecture-critical folders (routes, models, controllers, services)
    if len(selected) < MAX_CODE_FILES:
        arch_keywords = {"routes", "controllers", "models", "services", "api", "logic"}
        for path in all_files:
            if path in selected: continue
            # Check if path contains arch keywords (e.g. src/models/user.py)
            parts = set(path.lower().replace("/", " ").replace("\\", " ").split())
            if parts & arch_keywords:
                selected.append(path)
            if len(selected) >= MAX_CODE_FILES:
                break

    # Priority 3: if we still have room, pick files with important name stems
    if len(selected) < MAX_CODE_FILES:
        important_stems = {"main", "app", "server", "index", "init"}
        for path in all_files:
            if path in selected:
                continue
            stem = os.path.splitext(os.path.basename(path))[0].lower()
            if stem in important_stems:
                selected.append(path)
            if len(selected) >= MAX_CODE_FILES:
                break

    # Fetch content for each selected file, enforce total line budget
    code_samples = {}
    total_lines  = 0
    LINE_BUDGET  = 1800  # Task 6: ~1500-2000 total

    for path in selected:
        if total_lines >= LINE_BUDGET:
            break
        content = fetch_file_content(owner, repo, path)
        if content:
            line_count          = content.count("\n")
            total_lines        += line_count
            code_samples[path]  = content

    return code_samples


def fetch_all_files_content(owner: str, repo: str, all_files: list) -> list:
    """
    Fetch content for all filtered files concurrently.
    Returns list: [{"path": "...", "content": "..."}, ...]
    Caps at 50 files to avoid rate limits and memory bloat.
    """
    # Filter out obvious non-text or generated files
    text_exts = {".py", ".js", ".jsx", ".tsx", ".ts", ".html", ".css", ".json", ".md", ".yml", ".yaml", ".java", ".php", ".sh"}
    filtered = [f for f in all_files if any(f.endswith(ext) for ext in text_exts)]
    
    # Cap at 50 to respect GitHub API limits
    filtered = filtered[:50]
    
    results = []
    def fetch_single(path):
        content = fetch_file_content(owner, repo, path)
        if content and not content.startswith("# ["):
            return {"path": path, "content": content}
        return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        future_to_path = {executor.submit(fetch_single, path): path for path in filtered}
        for future in concurrent.futures.as_completed(future_to_path):
            res = future.result()
            if res:
                results.append(res)
                
    return results


# ══════════════════════════════════════════════
# MAIN ENTRY POINT
# ══════════════════════════════════════════════
def fetch_repo_data(repo_url: str) -> dict:
    """
    Fetch README, file tree, and code samples from a GitHub repo.

    Returns:
    {
        "owner":        str,
        "repo":         str,
        "readme":       str,
        "files":        [str, ...],
        "code_samples": { "path": "content", ... }
    }
    """
    owner, repo = parse_repo_url(repo_url)

    readme       = fetch_readme(owner, repo)
    files        = fetch_file_tree(owner, repo)
    code_samples = fetch_code_samples(owner, repo, files)
    file_contents = fetch_all_files_content(owner, repo, files)

    return {
        "owner":        owner,
        "repo":         repo,
        "readme":       readme,
        "files":        files,
        "code_samples": code_samples,
        "file_contents": file_contents,
    }
