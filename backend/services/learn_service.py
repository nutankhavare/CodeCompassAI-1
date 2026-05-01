from services.classification_service import classify_project

# ──────────────────────────────────────────────────────────
# CURATED LEARNING ROADMAPS PER PROJECT TYPE
# Each topic has: topic name, why it matters, what to learn
# ──────────────────────────────────────────────────────────
LEARN_TEMPLATES = {
    "static": [
        {
            "topic": "HTML5 & Semantic Markup",
            "why": "HTML is the skeleton of every website. Understanding semantics improves accessibility and SEO.",
            "what_to_learn": ["Document structure (head, body, section)", "Semantic tags (article, nav, footer)", "Forms and inputs"],
            "link": "https://developer.mozilla.org/en-US/docs/Learn/HTML",
            "label": "MDN Web Docs"
        },
        {
            "topic": "CSS3 & Responsive Design",
            "why": "CSS controls the entire visual layer. Responsive design makes the site work on all screen sizes.",
            "what_to_learn": ["Flexbox and Grid layouts", "Media queries for mobile-first design", "Animations and transitions"],
            "link": "https://developer.mozilla.org/en-US/docs/Learn/CSS",
            "label": "MDN Web Docs"
        },
        {
            "topic": "JavaScript Fundamentals",
            "why": "JavaScript adds interactivity and dynamic behavior to static pages.",
            "what_to_learn": ["DOM manipulation", "Event listeners", "Fetch API for external data"],
            "link": "https://javascript.info/",
            "label": "javascript.info"
        }
    ],
    "php_fullstack": [
        {
            "topic": "PHP Server-Side Scripting",
            "why": "PHP is the backend engine. Understanding request handling and sessions is critical.",
            "what_to_learn": ["PHP syntax and variables", "GET/POST request handling", "Sessions and cookies"],
            "link": "https://www.php.net/manual/en/getting-started.php",
            "label": "PHP Manual"
        },
        {
            "topic": "MySQL & Database Design",
            "why": "MySQL stores all persistent data. SQL queries are the primary way to interact with it.",
            "what_to_learn": ["CREATE, SELECT, INSERT, UPDATE, DELETE", "Joins and relationships", "phpMyAdmin workflow"],
            "link": "https://dev.mysql.com/doc/",
            "label": "MySQL Docs"
        },
        {
            "topic": "Frontend Integration (HTML + PHP)",
            "why": "PHP templates combine HTML and server-side logic to render dynamic pages.",
            "what_to_learn": ["Embedding PHP in HTML", "Form submission and validation", "Redirects and error handling"],
            "link": "https://www.w3schools.com/php/",
            "label": "W3Schools PHP"
        }
    ],
    "mern": [
        {
            "topic": "React.js (Frontend)",
            "why": "React is the UI layer of this stack. Components, state, and props drive everything the user sees.",
            "what_to_learn": ["useState and useEffect hooks", "Component composition", "React Router for navigation"],
            "link": "https://react.dev/learn",
            "label": "React Official Docs"
        },
        {
            "topic": "Node.js & Express (Backend)",
            "why": "Express powers the REST API connecting the frontend to the database.",
            "what_to_learn": ["Creating REST endpoints", "Middleware and routing", "Request validation"],
            "link": "https://expressjs.com/",
            "label": "Express Docs"
        },
        {
            "topic": "MongoDB & Mongoose (Database)",
            "why": "MongoDB stores data as flexible JSON-like documents, and Mongoose provides schema enforcement.",
            "what_to_learn": ["Schema and model definition", "CRUD operations with Mongoose", "Relationships with populate()"],
            "link": "https://mongoosejs.com/docs/",
            "label": "Mongoose Docs"
        }
    ],
    "ai_fullstack": [
        {
            "topic": "Python & FastAPI",
            "why": "FastAPI is the backbone of the AI backend, handling requests and routing them to AI services.",
            "what_to_learn": ["Async endpoint creation", "Pydantic models for validation", "Integrating external APIs"],
            "link": "https://fastapi.tiangolo.com/",
            "label": "FastAPI Docs"
        },
        {
            "topic": "LLM API Integration",
            "why": "LLMs power the AI features. Knowing how to write effective prompts and parse responses is essential.",
            "what_to_learn": ["Prompt engineering basics", "Calling OpenAI / Gemini / Groq APIs", "Parsing and validating AI responses"],
            "link": "https://platform.openai.com/docs/",
            "label": "OpenAI Docs"
        },
        {
            "topic": "React Frontend for AI Apps",
            "why": "The UI must handle streaming responses, loading states, and rich AI-generated content.",
            "what_to_learn": ["Fetch API and async state", "Rendering markdown / code output", "UX patterns for AI chat interfaces"],
            "link": "https://react.dev/learn",
            "label": "React Official Docs"
        }
    ],
    "python_backend": [
        {
            "topic": "Python Core & APIs",
            "why": "Python powers the entire backend. Mastering its standard library is essential before frameworks.",
            "what_to_learn": ["Functions, classes, and modules", "File I/O and error handling", "Working with JSON and requests"],
            "link": "https://docs.python.org/3/tutorial/",
            "label": "Python Official Docs"
        },
        {
            "topic": "FastAPI or Django REST Framework",
            "why": "These frameworks provide the structure for building production-ready APIs.",
            "what_to_learn": ["Route and endpoint creation", "Authentication with JWT", "Database ORM integration"],
            "link": "https://fastapi.tiangolo.com/",
            "label": "FastAPI Docs"
        },
        {
            "topic": "Database & ORM Usage",
            "why": "Most Python backends persist data. SQLAlchemy or Django ORM handles the database layer.",
            "what_to_learn": ["Model definition and migrations", "Querying with filters", "Relationships and joins"],
            "link": "https://docs.sqlalchemy.org/",
            "label": "SQLAlchemy Docs"
        }
    ],
    "devops": [
        {
            "topic": "Docker & Containerization",
            "why": "Docker packages the entire application so it runs identically in any environment.",
            "what_to_learn": ["Writing a Dockerfile", "docker-compose for multi-service apps", "Volume mounts and networking"],
            "link": "https://docs.docker.com/get-started/",
            "label": "Docker Docs"
        },
        {
            "topic": "CI/CD with GitHub Actions",
            "why": "CI/CD automates testing, building, and deploying code on every push.",
            "what_to_learn": ["Workflow YAML syntax", "Build and test jobs", "Deploying to cloud on merge"],
            "link": "https://docs.github.com/en/actions",
            "label": "GitHub Actions Docs"
        },
        {
            "topic": "Infrastructure & Deployment",
            "why": "Knowing where and how code runs is essential for production readiness.",
            "what_to_learn": ["Cloud providers (AWS, GCP, Azure) basics", "Environment variables and secrets", "Rolling deployments and rollbacks"],
            "link": "https://aws.amazon.com/getting-started/",
            "label": "AWS Getting Started"
        }
    ],
    "java_maven": [
        {
            "topic": "Java Fundamentals & OOP",
            "why": "Java is a strongly-typed, object-oriented language. Its patterns are the foundation of every Spring app.",
            "what_to_learn": ["Classes, interfaces, and inheritance", "Collections and generics", "Exception handling"],
            "link": "https://dev.java/learn/",
            "label": "Dev.java"
        },
        {
            "topic": "Maven Build System",
            "why": "Maven manages dependencies, builds the JAR, and runs tests. It's the backbone of this project.",
            "what_to_learn": ["pom.xml structure", "Dependency scopes", "Build lifecycle phases"],
            "link": "https://maven.apache.org/guides/",
            "label": "Maven Docs"
        },
        {
            "topic": "Spring Boot Framework",
            "why": "Spring Boot makes Java web app development fast. Most Java Maven projects use it.",
            "what_to_learn": ["@RestController and @Service annotations", "Spring Data JPA for databases", "Application properties configuration"],
            "link": "https://spring.io/guides",
            "label": "Spring Guides"
        }
    ],
    "devops_java": [
        {
            "topic": "Java & Maven Builds",
            "why": "Understanding how Maven compiles and packages Java is essential before containerizing it.",
            "what_to_learn": ["mvn clean package", "JAR vs WAR packaging", "Skipping tests in CI pipelines"],
            "link": "https://maven.apache.org/guides/",
            "label": "Maven Docs"
        },
        {
            "topic": "Docker for Java Apps",
            "why": "Packaging a Java app inside Docker ensures it runs identically everywhere.",
            "what_to_learn": ["Using official openjdk base images", "Copying JAR into container", "Multi-stage Docker builds"],
            "link": "https://docs.docker.com/language/java/",
            "label": "Docker + Java Guide"
        },
        {
            "topic": "GitHub Actions CI/CD",
            "why": "Automated pipelines build, test, and deploy Java apps on every code push.",
            "what_to_learn": ["Setting up a Java workflow", "Publishing Docker images to GHCR", "Deployment triggers on main branch"],
            "link": "https://docs.github.com/en/actions/automating-builds-and-tests/building-and-testing-java-with-maven",
            "label": "GH Actions + Java"
        }
    ],
    "generic": [
        {
            "topic": "Understanding Project Structure",
            "why": "Before touching code, map the repository. Know where configuration, logic, and UI live.",
            "what_to_learn": ["Read the README first", "Identify entry points (main, index, app)", "Trace the data flow top to bottom"],
            "link": "https://developer.mozilla.org/en-US/docs/Learn",
            "label": "MDN Web Docs"
        },
        {
            "topic": "Version Control with Git",
            "why": "Every real-world project uses Git. Understanding branches, commits, and PRs is non-negotiable.",
            "what_to_learn": ["git clone, add, commit, push", "Branch and merge workflows", "Reading git history"],
            "link": "https://git-scm.com/doc",
            "label": "Git Documentation"
        },
        {
            "topic": "Debugging & Problem Solving",
            "why": "Encountering errors is normal. Knowing how to read logs and debug systematically saves hours.",
            "what_to_learn": ["Reading stack traces", "Using print/console.log effectively", "Searching error messages strategically"],
            "link": "https://developer.chrome.com/docs/devtools/",
            "label": "Chrome DevTools"
        }
    ]
}


def build_deterministic_learn(files: list) -> list:
    """Returns a strictly deterministic, project-type-locked learning roadmap."""
    project_type = classify_project(files)
    return LEARN_TEMPLATES.get(project_type, LEARN_TEMPLATES["generic"])
