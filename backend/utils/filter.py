import os

# Directories to always exclude
EXCLUDED_DIRS = {
    "node_modules", ".git", "dist", "build", ".next", 
    "assets", "images", "img", "static", "public",
    "__pycache__", ".venv", "venv", "env",
    ".github", ".vscode", ".idea",
}

# File extensions to exclude
EXCLUDED_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp",
    ".mp4", ".mp3", ".wav",
    ".woff", ".woff2", ".ttf", ".eot",
    ".lock", ".map",
    ".pyc", ".pyo",
    ".DS_Store",
}

# Important filenames (case-insensitive match)
IMPORTANT_NAMES = {"main", "app", "index", "server", "routes", "api"}

# Important directories that signal project structure
IMPORTANT_DIRS = {"routes", "controllers", "services", "src", "api", "lib", "utils", "models", "views", "pages", "components"}

# Config files to always keep
CONFIG_FILES = {
    "package.json", "requirements.txt", "setup.py", "pyproject.toml",
    "tsconfig.json", "vite.config.js", "vite.config.ts",
    "webpack.config.js", "next.config.js", "next.config.mjs",
    ".env.example", "Dockerfile", "docker-compose.yml",
    "Makefile", "Cargo.toml", "go.mod",
}


def is_excluded(path: str) -> bool:
    """Check if a file path should be excluded."""
    parts = path.split("/")
    
    # Check if any directory in the path is excluded
    for part in parts[:-1]:  # all except the filename
        if part.lower() in {d.lower() for d in EXCLUDED_DIRS}:
            return True
    
    # Check file extension
    _, ext = os.path.splitext(path)
    if ext.lower() in EXCLUDED_EXTENSIONS:
        return True
    
    return False


def is_important(path: str) -> bool:
    """Check if a file is considered important."""
    parts = path.split("/")
    filename = parts[-1]
    name_without_ext = os.path.splitext(filename)[0].lower()
    
    # Config files are always important
    if filename in CONFIG_FILES:
        return True
    
    # Files with important names
    if name_without_ext in IMPORTANT_NAMES:
        return True
    
    # Files inside important directories
    for part in parts[:-1]:
        if part.lower() in IMPORTANT_DIRS:
            return True
    
    return False


def filter_files(file_paths: list) -> list:
    """
    Filter a list of file paths to keep only relevant ones.
    Returns a sorted list of important, non-excluded file paths.
    """
    filtered = []
    
    for path in file_paths:
        if is_excluded(path):
            continue
        if is_important(path):
            filtered.append(path)
    
    return sorted(filtered)
