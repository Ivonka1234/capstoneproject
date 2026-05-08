# ── ALIAS MAP ─────────────────────────────────────────────────────────────────
# variation → canonical name
ALIASES = {
    # JavaScript
    "js": "javascript", "java script": "javascript",
    # TypeScript
    "ts": "typescript", "type script": "typescript",
    # Python
    "python3": "python", "python 3": "python",
    # C#
    "csharp": "c#", "c sharp": "c#",
    # C++
    "cpp": "c++", "c plus plus": "c++",
    # SQL
    "structured query language": "sql",
    # PostgreSQL
    "postgres": "postgresql", "postgre sql": "postgresql",
    # MongoDB
    "mongo": "mongodb", "mongo db": "mongodb",
    # React
    "reactjs": "react", "react.js": "react", "react js": "react",
    # Node.js
    "nodejs": "node.js", "node js": "node.js",
    # Vue
    "vuejs": "vue", "vue.js": "vue",
    # Angular
    "angularjs": "angular", "angular.js": "angular",
    # .NET
    "dotnet": ".net", "dot net": ".net",
    # ASP.NET
    "aspnet": "asp.net", "asp net": "asp.net",
    # Machine Learning
    "ml": "machine learning", "machinelearning": "machine learning",
    # AI
    "artificial intelligence": "ai",
    # Deep Learning
    "dl": "deep learning",
    # NLP
    "natural language processing": "nlp",
    # Git
    "github": "git", "git hub": "git", "gitlab": "git",
    # Docker
    "docker container": "docker", "containerization": "docker",
    # Kubernetes
    "k8s": "kubernetes",
    # AWS
    "amazon web services": "aws", "amazon aws": "aws",
    # Azure
    "microsoft azure": "azure", "ms azure": "azure",
    # GCP
    "google cloud platform": "google cloud", "gcp": "google cloud",
    # Linux
    "unix": "linux", "linux unix": "linux", "linux/unix": "linux",
    # REST
    "restful": "rest api", "restful api": "rest api", "rest apis": "rest api",
    # HTML
    "html5": "html",
    # CSS
    "css3": "css",
    # Agile
    "agile methodology": "agile", "scrum": "agile", "agile/scrum": "agile",
    # Communication
    "communication skills": "communication", "verbal communication": "communication",
    # Problem Solving
    "problem-solving": "problem solving", "analytical thinking": "problem solving",
    # Teamwork
    "team work": "teamwork", "team player": "teamwork", "collaboration": "teamwork",
    # Microsoft Office
    "ms office": "microsoft office", "office 365": "microsoft office",
    # Networking
    "network administration": "networking", "network management": "networking",
    # TCP/IP
    "tcp ip": "tcp/ip", "tcpip": "tcp/ip",
    # Active Directory
    "ad": "active directory", "microsoft active directory": "active directory",
    # Help Desk
    "help desk": "helpdesk", "it support": "helpdesk", "technical support": "helpdesk",
    # Windows
    "windows server": "windows",
    # Security+
    "security+": "comptia security+", "comp tia security+": "comptia security+",
    # SQL Server
    "sql server": "microsoft sql server", "mssql": "microsoft sql server",
    # Virtualization
    "vmware vsphere": "vmware",
    # IT
    "information technology": "it",
}
# ─────────────────────────────────────────────────────────────────────────────


def normalize_skill(skill: str) -> str:
    """Normalize a skill string using alias map and cleanup."""
    skill = skill.lower().strip()
    skill = skill.replace("-", " ").replace("/", " / ").strip()

    # direct alias lookup
    if skill in ALIASES:
        return ALIASES[skill]

    # try without special chars for lookup
    simplified = skill.replace("/", "").replace(".", "").replace(" ", "")
    for alias, canonical in ALIASES.items():
        if simplified == alias.replace("/", "").replace(".", "").replace(" ", ""):
            return canonical

    return skill


def flatten_skills(skills_dict: dict) -> set:
    """
    Flatten all skill categories into one normalized set.
    Handles both dict format {category: [skills]} correctly.
    """
    all_skills = set()

    if not isinstance(skills_dict, dict):
        return all_skills

    for category, skill_list in skills_dict.items():
        # skip if the value is not a list (catches the bug where keys were returned)
        if not isinstance(skill_list, list):
            continue
        for skill in skill_list:
            cleaned = str(skill).strip()
            # skip sentences (too long)
            if len(cleaned.split()) > 4:
                continue
            normalized = normalize_skill(cleaned)
            if normalized and len(normalized) > 1:
                all_skills.add(normalized)

    return all_skills


def is_match(a: str, b: str) -> bool:
    """
    Flexible matching:
    - exact match
    - one contains the other
    - all words of shorter skill appear in longer skill
    """
    if a == b:
        return True
    if a in b or b in a:
        return True
    # word-level subset match
    a_words = set(a.split())
    b_words = set(b.split())
    if len(a_words) >= 2 and a_words.issubset(b_words):
        return True
    if len(b_words) >= 2 and b_words.issubset(a_words):
        return True
    return False


def detect_skill_gap(resume_skills: dict, jd_skills: dict) -> dict:
    """
    Compare resume skills vs job description skills with normalization.
    Uses flexible matching so js==javascript, postgres==postgresql etc.
    """
    resume_set = flatten_skills(resume_skills)
    jd_set     = flatten_skills(jd_skills)

    matched = set()
    for jd_skill in jd_set:
        for res_skill in resume_set:
            if is_match(jd_skill, res_skill):
                matched.add(jd_skill)
                break

    missing = jd_set.difference(matched)
    extra   = resume_set.difference(matched)

    match_score = (len(matched) / len(jd_set) * 100) if jd_set else 0

    return {
        "matched_skills":   sorted(list(matched)),
        "missing_skills":   sorted(list(missing)),
        "extra_skills":     sorted(list(extra)),
        "match_score":      round(match_score, 1),
        "match_percentage": f"{match_score:.1f}%",
        "stats": {
            "total_required":  len(jd_set),
            "total_matched":   len(matched),
            "total_missing":   len(missing),
            "total_in_resume": len(resume_set)
        }
    }