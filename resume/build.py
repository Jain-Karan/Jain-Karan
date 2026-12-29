"""Build resume.json and one PDF per project-board tag from README.md.

    python resume/build.py            # resume.json only
    python resume/build.py --pdf      # also dist/*.pdf, one page each

README.md supplies the summary, experience, skills, projects and education.
Karan_Jain_CV.yaml supplies contact details and page design.
resume/flavors.yaml maps board tags to resumes. With RESUME_TOKEN set (read:project scope),
each repo's tag is read live from the board; otherwise repo_tags in flavors.yaml is used.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import urllib.request
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def plain(text):
    """Markdown to plain text."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", unlink(text))
    text = re.sub(r"\*\*|`|(?<!\w)\*(?=\S)|(?<=\S)\*(?!\w)", "", text)
    return tidy(text)


def tidy(text):
    text = text.replace("\u2011", "-").replace("\u00a0", " ")
    text = re.sub(r"(\d%?\**) → (\**\d)", r"\1 to \2", text)     # 46 → 0
    return re.sub(r"\s*→\s*", "; ", text).strip()                # work → outcome


def unlink(text):
    """Drop parenthetical links such as ([issues](...)), which mean nothing on paper."""
    return re.sub(r" \(\[[^\]]+\]\([^)]*\)\)", "", text)


def first_sentence(text):
    return tidy(re.split(r"(?<=[.!?]) (?=[A-Z])", text)[0])


def iso(date):
    if date.lower() == "present":
        return None
    month, year = date.split()
    return f"{year}-{MONTHS.index(month[:3]) + 1:02d}"


def dates(text):
    start, end = re.split(r"\s+[–-]\s+", text.strip())
    return iso(start), iso(end)


def section(md, name):
    m = re.search(rf"^##\s+{name}\b[^\n]*\n(.*?)(?=^##\s|\Z)", md, re.M | re.S)
    if not m or not m[1].strip():
        raise SystemExit(f"README.md: section '{name}' is missing or empty")
    return re.sub(r"^---\s*$", "", m[1], flags=re.M)


def bullets(body):
    return [m.strip() for m in re.findall(r"^- (.+)$", body, re.M)]


def blocks(body, level):
    """(heading, body) for each heading of this level."""
    parts = re.split(rf"^{'#' * level}\s+(.+)$", body, flags=re.M)[1:]
    return [(h.strip(), re.sub(r"^#{1,6}\s.*$", "", b, flags=re.M)) for h, b in zip(parts[::2], parts[1::2])]


def parse(md):
    work = []
    for head, body in blocks(section(md, "Experience"), 3):
        m = re.fullmatch(r"\*\*(.+?), (.+)\*\* \((.+?) · (.+)\)", head)
        if not m:
            raise SystemExit(f"README.md: can't read experience heading: {head}")
        start, end = dates(m[4])
        work.append(dict(position=m[1], company=m[2], location=m[3], start=start, end=end, bullets=bullets(body)))

    skills = [(plain(h), [plain(x) for x in body.strip().split("·")])
              for h, body in blocks(section(md, "Technical Toolkit"), 3)]

    projects = []
    for head, body in blocks(section(md, "Projects"), 4):
        m = re.fullmatch(r"\[\*\*(.+?)\*\*\]\((\S+?)\)(?:: (.+))?", head)
        if not m:
            raise SystemExit(f"README.md: can't read project heading: {head}")
        about = " ".join(l.strip() for l in body.splitlines() if l.strip() and not l.startswith("- "))
        projects.append(dict(name=m[1], url=m[2], repo=m[2].rstrip("/").split("/")[-1].lower(),
                             subtitle=m[3] or "", about=about, bullets=bullets(body)))

    education = []
    for school, degree, when in re.findall(r"^\*\*(.+?)\*\* — (.+?) \((.+?)\)", section(md, "Education"), re.M):
        kind, area = degree.split(" ", 1)
        start, end = dates(when)
        education.append(dict(school=school, degree=kind, area=area, start=start, end=end))

    for name, found in dict(Experience=work, Toolkit=skills, Projects=projects, Education=education).items():
        if not found:
            raise SystemExit(f"README.md: nothing parsed from {name}")
    about = plain(section(md, "About Me").strip().split("\n\n")[0])
    return dict(about=about, work=work, skills=skills, projects=projects, education=education)


# --- project board ---------------------------------------------------------------------------

QUERY = """query($owner:String!,$number:Int!,$after:String){user(login:$owner){projectV2(number:$number){
items(first:100,after:$after){pageInfo{hasNextPage endCursor} nodes{
content{... on Issue{repository{name}} ... on PullRequest{repository{name}}}
fieldValues(first:30){nodes{... on ProjectV2ItemFieldSingleSelectValue{name}}}}}}}}"""


def board_tags(board, columns, token):
    """{repo: tag}, using the tag most of the repo's cards carry. columns: {column name: tag}"""
    votes, after = {}, None
    while True:
        payload = {"query": QUERY, "variables": {**board, "after": after}}
        req = urllib.request.Request("https://api.github.com/graphql", json.dumps(payload).encode(),
                                     {"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            reply = json.load(r)
        project = ((reply.get("data") or {}).get("user") or {}).get("projectV2")
        if reply.get("errors") or not project:
            raise RuntimeError(reply.get("errors") or "board not found")
        for item in project["items"]["nodes"]:
            repo = ((item.get("content") or {}).get("repository") or {}).get("name")
            for value in item["fieldValues"]["nodes"]:
                if repo and value.get("name") in columns:
                    votes.setdefault(repo.lower(), Counter())[columns[value["name"]]] += 1
        page = project["items"]["pageInfo"]
        if not page["hasNextPage"]:
            return {repo: count.most_common(1)[0][0] for repo, count in votes.items()}
        after = page["endCursor"]


def repo_tags(config):
    tags = {repo.lower(): list(t) for repo, t in config["repo_tags"].items()}
    token = os.environ.get("RESUME_TOKEN")
    if not token:
        print("::warning::RESUME_TOKEN is not set; using repo_tags from resume/flavors.yaml, not the live board")
        return tags
    try:
        columns = {name: f["tag"] for f in config["flavors"] for name in [f["tag"], *f.get("also", [])]}
        live = board_tags(config["project_board"], columns, token)
    except Exception as error:                      # the resumes should still build without the board
        print(f"::warning::Couldn't read the project board ({error}); using repo_tags from resume/flavors.yaml")
        return tags
    print("Board tags:", live)
    return {**tags, **{repo: [tag] for repo, tag in live.items()}}


# --- outputs ---------------------------------------------------------------------------------

def drop_empty(d):
    return {k: v for k, v in d.items() if v not in (None, "", [])}


def json_resume(data, cv, tags):
    profiles = {"LinkedIn": "https://www.linkedin.com/in/", "GitHub": "https://github.com/"}
    city, region = cv["location"].split(", ")
    return {
        "$schema": "https://raw.githubusercontent.com/jsonresume/resume-schema/v1.0.0/schema.json",
        "basics": {
            "name": cv["name"], "label": "AI and Data Engineer", "email": cv["email"],
            "url": "https://github.com/Jain-Karan", "summary": data["about"],
            "location": {"city": city, "region": region, "countryCode": "US"},
            "profiles": [{"network": s["network"], "username": s["username"],
                          "url": profiles[s["network"]] + s["username"]} for s in cv["social_networks"]],
        },
        "work": [drop_empty({"name": w["company"], "position": w["position"], "location": w["location"],
                             "startDate": w["start"], "endDate": w["end"],
                             "highlights": [plain(b) for b in w["bullets"]]}) for w in data["work"]],
        "education": [drop_empty({"institution": e["school"], "area": e["area"], "studyType": e["degree"],
                                  "startDate": e["start"], "endDate": e["end"]}) for e in data["education"]],
        "skills": [{"name": name, "keywords": items} for name, items in data["skills"]],
        "projects": [drop_empty({"name": p["name"], "description": plain(p["about"]), "url": p["url"],
                                 "highlights": [plain(b) for b in p["bullets"]],
                                 "keywords": tags.get(p["repo"], [])}) for p in data["projects"]],
    }


def pick(projects, tags, flavor, limit):
    """Projects with this tag first, then the flavor's `then` list, then the rest in README order."""
    then = flavor.get("then", [])

    def rank(p):
        if flavor["tag"] in tags.get(p["repo"], []):
            return -1
        return then.index(p["repo"]) if p["repo"] in then else len(then)
    return sorted(projects, key=rank)[:limit]


def cv_yaml(data, base, flavor, projects, skip):
    skills = dict(data["skills"])
    entry = lambda start, end: {"start_date": start, "end_date": end or "present"}
    return {"cv": {**base["cv"], "sections": {
        "summary": [flavor["summary"]],
        "skills": [{"label": s, "details": ", ".join(skills[s])} for s in flavor["skills"]],
        "experience": [{"company": w["company"], "position": w["position"], "location": w["location"],
                        **entry(w["start"], w["end"]), "highlights": [tidy(b) for b in w["bullets"]]}
                       for w in data["work"] if not any(x in w["position"] for x in skip)],
        "projects": [{"name": f"[{p['name']}]({p['url']})",
                      "highlights": [first_sentence(p["about"])] + [tidy(unlink(b)) for b in p["bullets"][:2]]}
                     for p in projects],
        "education": [{"institution": e["school"], "area": e["area"], "degree": e["degree"],
                       **entry(e["start"], e["end"])} for e in data["education"]],
    }}, "design": base["design"]}


def build_pdfs(data, base, config, tags):
    from pypdf import PdfReader
    dist = ROOT / "dist"
    shutil.rmtree(dist, ignore_errors=True)
    dist.mkdir()
    for flavor in config["flavors"]:
        source, pdf = dist / f"{flavor['file']}.yaml", dist / f"{flavor['file']}.pdf"
        for limit in range(config["max_projects"], 0, -1):
            chosen = pick(data["projects"], tags, flavor, limit)
            source.write_text(yaml.safe_dump(cv_yaml(data, base, flavor, chosen, config["leave_out_of_pdf"]),
                                             sort_keys=False, allow_unicode=True), encoding="utf-8")
            subprocess.run(["rendercv", "render", source.name, "--pdf-path", pdf.name,
                            "-nomd", "-nohtml", "-nopng", "-q"], cwd=dist, check=True)
            if len(PdfReader(pdf).pages) == 1:
                break
        else:
            raise SystemExit(f"{flavor['tag']}: doesn't fit one page even with one project")
        tagged = sum(flavor["tag"] in tags.get(p["repo"], []) for p in chosen)
        print(f"{pdf.name}: {[p['name'] for p in chosen]} ({tagged} tagged {flavor['tag']})")
        if flavor["tag"] == config["default"]:
            shutil.copy(pdf, dist / "resume.pdf")


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--pdf", action="store_true", help="also render the PDFs into dist/")
    args = args.parse_args()
    read = lambda path: (ROOT / path).read_text(encoding="utf-8")
    base, config = yaml.safe_load(read("Karan_Jain_CV.yaml")), yaml.safe_load(read("resume/flavors.yaml"))
    data, tags = parse(read("README.md")), repo_tags(config)
    out = json.dumps(json_resume(data, base["cv"], tags), indent=2, ensure_ascii=False) + "\n"
    (ROOT / "resume.json").write_text(out, encoding="utf-8")
    if args.pdf:
        build_pdfs(data, base, config, tags)


if __name__ == "__main__":
    main()
