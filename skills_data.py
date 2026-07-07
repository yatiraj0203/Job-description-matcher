"""
skills_data.py
----------------
A curated skills taxonomy used for keyword-based skill extraction.
Feel free to extend these lists with skills relevant to your domain
(e.g. add more frameworks, tools, certifications, etc.)
"""

TECHNICAL_SKILLS = [
    # Programming languages
    "python", "java", "c++", "c#", "javascript", "typescript", "sql", "r",
    "go", "golang", "rust", "scala", "matlab", "php", "kotlin", "swift",

    # ML / AI
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "reinforcement learning", "neural networks",
    "transformers", "llm", "large language models", "generative ai",
    "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn",
    "huggingface", "opencv", "spacy", "nltk", "xgboost", "lightgbm",

    # Data
    "pandas", "numpy", "data analysis", "data visualization", "matplotlib",
    "seaborn", "tableau", "power bi", "excel", "etl", "data engineering",
    "big data", "spark", "hadoop", "airflow", "data warehousing",

    # Web / backend
    "django", "flask", "fastapi", "react", "node.js", "express",
    "rest api", "graphql", "html", "css",

    # Cloud / DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "jenkins",
    "terraform", "git", "github", "linux",

    # Databases
    "mysql", "postgresql", "mongodb", "redis", "elasticsearch", "sqlite",

    # Other
    "agile", "scrum", "jira", "microservices", "api development",
]

SOFT_SKILLS = [
    "communication", "leadership", "teamwork", "problem solving",
    "critical thinking", "time management", "adaptability", "creativity",
    "collaboration", "project management", "mentoring", "presentation",
    "negotiation", "decision making", "conflict resolution",
]

DEGREES = [
    "b.tech", "btech", "b.e", "be", "bachelor", "m.tech", "mtech",
    "master", "msc", "bsc", "phd", "mba", "bca", "mca",
]

ALL_SKILLS = TECHNICAL_SKILLS + SOFT_SKILLS
