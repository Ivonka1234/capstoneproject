# core/skill_gap_detector.py

import re

# ── ALIAS MAP ─────────────────────────────────────────────
ALIASES = {
    "js": "javascript", "java script": "javascript",
    "ts": "typescript", "type script": "typescript",
    "python3": "python", "python 3": "python",
    "csharp": "c#", "c sharp": "c#",
    "cpp": "c++", "c plus plus": "c++",
    "sql": "sql",
    "structured query language": "sql",

    "postgres": "postgresql", "postgre sql": "postgresql",
    "mongo": "mongodb", "mongo db": "mongodb",

    "reactjs": "react", "react.js": "react", "react js": "react",
    "nodejs": "node.js", "node js": "node.js",
    "vuejs": "vue", "vue.js": "vue",
    "angularjs": "angular", "angular.js": "angular",

    ".net": ".net", "dotnet": ".net", "dot net": ".net",
    "aspnet": "asp.net", "asp net": "asp.net",

    "ml": "machine learning",
    "ai": "artificial intelligence",
    "dl": "deep learning",
    "nlp": "natural language processing",

    "git": "git", "github": "git", "gitlab": "git",

    "docker": "docker", "docker container": "docker",
    "k8s": "kubernetes",

    "aws": "aws",
    "gcp": "google cloud",
    "azure": "azure",

    "linux": "linux", "unix": "linux",
    "windows server": "windows",

    "rest": "rest api", "restful": "rest api",

    "html5": "html",
    "css3": "css",

    "scrum": "agile", "agile/scrum": "agile",

    "communication skills": "communication",
    "problem-solving": "problem solving",
    "team player": "teamwork",

    "ms office": "microsoft office",
    "tcp/ip": "tcp/ip",

    "ad": "active directory",
    "it support": "helpdesk",

    "sql server": "microsoft sql server",
    "mssql": "microsoft sql server",

    "vmware vsphere": "vmware",
    "information technology": "it"
}


# ── NORMALIZATION ─────────────────────────────────────────────
def normalize_skill(skill: str) -> str:
    skill = str(skill).lower().strip()
    skill = re.sub(r"[-/]", " ", skill)
    skill = re.sub(r"\s+", " ", skill)

    if skill in ALIASES:
        return ALIASES[skill]

    simplified = skill.replace(" ", "").replace(".", "")

    for alias, canonical in ALIASES.items():
        if simplified == alias.replace(" ", "").replace(".", ""):
            return canonical

    return skill


# ── FLATTEN ─────────────────────────────────────────────
def flatten_skills(skills_dict: dict) -> set:
    skills = set()

    if not isinstance(skills_dict, dict):
        return skills

    for _, items in skills_dict.items():

        if isinstance(items, str):
            items = [items]

        if not isinstance(items, list):
            continue

        for s in items:
            s = str(s).strip().lower()

            # filter garbage
            if len(s.split()) > 6:
                continue

            norm = normalize_skill(s)
            if norm and len(norm) > 1:
                skills.add(norm)

    return skills


# ── MATCHING ─────────────────────────────────────────────
def is_match(a: str, b: str) -> bool:
    a, b = a.lower(), b.lower()

    if a == b:
        return True

    if a in b or b in a:
        return True

    a_words = set(a.split())
    b_words = set(b.split())

    if len(a_words) >= 2 and len(b_words) >= 2:
        if len(a_words.intersection(b_words)) >= 2:
            return True

    return False


# ── MAIN GAP DETECTOR ─────────────────────────────────────────────
def detect_skill_gap(resume_skills: dict, jd_skills: dict) -> dict:
    resume_set = flatten_skills(resume_skills)
    jd_set = flatten_skills(jd_skills)

    matched = set()

    for jd in jd_set:
        for rs in resume_set:
            if is_match(jd, rs):
                matched.add(jd)
                break

    missing = jd_set - matched
    extra = resume_set - matched

    score = (len(matched) / len(jd_set) * 100) if jd_set else 0

    return {
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "extra_skills": sorted(extra),
        "match_score": round(score, 1),
        "match_percentage": f"{score:.1f}%",
        "stats": {
            "total_required": len(jd_set),
            "total_matched": len(matched),
            "total_missing": len(missing),
            "total_in_resume": len(resume_set)
        }
    }