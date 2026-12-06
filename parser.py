import pdfplumber
import re

def extract_text(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

def parse_branches(text):
    lines = text.split("\n")
    branches = {}
    current_branch = None

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Detect branch header
        branch_match = re.match(r"^(.*?)\[Full Time\]", line)
        if branch_match:
            current_branch = branch_match.group(1).strip()
            branches[current_branch] = []
            continue

        # Detect a student row (starts with a register number pattern)
        reg_match = re.match(r"^([A-Z]{2,6}\d{2}[A-Z]{2}\d{3})\s+(.*)", line)
        if reg_match and current_branch:
            reg_no = reg_match.group(1)
            rest = reg_match.group(2)
            branches[current_branch].append({"reg_no": reg_no, "raw": rest})
        elif current_branch and branches[current_branch]:
            # Continuation line (wrapped text) — append to last student's raw text
            branches[current_branch][-1]["raw"] += " " + line

    return branches

def parse_grades(raw):
    # Matches things like CST302(P), HUT300(Absent), EET306(C+)
    pairs = re.findall(r"([A-Z]{2,6}\d{3})\(([\w+]+)\)", raw)
    return pairs

def count_fails(grades):
    fail_count = 0
    for code, grade in grades:
        if grade == "F" or grade == "Absent":
            fail_count += 1
    return fail_count

if __name__ == "__main__":
    text = extract_text("result.pdf")
    branches = parse_branches(text)

    for branch, students in branches.items():
        print(f"\n=== {branch} === ({len(students)} students)")

        buckets = {}  # fail_count -> list of reg_nos
        for s in students:
            grades = parse_grades(s["raw"])
            fails = count_fails(grades)
            buckets.setdefault(fails, []).append(s["reg_no"])

        for fail_count in sorted(buckets.keys()):
            label = "Full Pass" if fail_count == 0 else f"{fail_count} Fail(s)"
            students_list = buckets[fail_count]
            print(f"  {label}: {len(students_list)} students")
            for reg_no in students_list:
                print(f"    - {reg_no}")