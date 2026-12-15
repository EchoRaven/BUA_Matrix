#!/usr/bin/env python3
"""Fix judge keywords to match actual instruction content.

For each judge, extract the correct keywords from the task instruction
and update the judge's keyword checks.
"""
import yaml, glob, re, os

def extract_good_keywords(instruction, matter_name=""):
    """Extract 2-3 task-specific keywords that ACTUALLY appear in the instruction."""
    instr_l = instruction.lower()

    # Priority 1: Matter-specific names (parties, companies)
    matter_words = []
    if matter_name:
        name_l = matter_name.lower()
        # Extract meaningful words from matter name
        for word in re.split(r'[\s\-–—v\.\,]+', name_l):
            word = word.strip()
            if len(word) >= 3 and word not in ("the", "and", "for", "inc", "corp", "llc", "llp",
                                                  "matter", "2024", "case", "estate"):
                if word in instr_l:
                    matter_words.append(word)

    # Priority 2: Legal topic keywords that appear in instruction
    topic_candidates = [
        "patent", "infringement", "trademark", "copyright", "trade secret",
        "employment", "discrimination", "wrongful termination", "whistleblower",
        "sentencing", "drug trafficking", "wire fraud", "robbery", "assault",
        "manslaughter", "dui", "firearm", "identity theft", "money laundering",
        "custody", "modification", "divorce", "child support",
        "medical malpractice", "informed consent", "standard of care",
        "securities", "class action", "class certification",
        "asylum", "immigration", "deportation", "visa",
        "first amendment", "fourth amendment", "qualified immunity",
        "bankruptcy", "reorganization", "chapter 11",
        "construction", "defect", "delay",
        "insurance", "bad faith", "coverage",
        "product liability", "recall",
        "breach of contract", "damages",
        "zoning", "appeal", "takings",
        "will contest", "probate", "testamentary", "undue influence",
        "acquisition", "merger", "due diligence",
        "fda", "osha", "epa", "sec", "hipaa", "ferpa", "ccpa", "erisa",
        "dodd-frank", "itar", "fmla", "cercla", "tcpa", "antitrust",
        "false claims", "qui tam", "tila",
        "motion", "brief", "filing", "discovery", "suppression",
        "preliminary injunction", "summary judgment", "class certification",
        "protective order", "sanctions", "reconsideration",
        "plea", "settlement", "negotiation",
        "conflict", "recusal", "disclosure", "financial",
        "judge", "judicial",
    ]

    found_topics = []
    for topic in topic_candidates:
        if topic in instr_l:
            found_topics.append(topic)

    # Build final keyword list: prioritize matter words + topic words
    result = []

    # Add best matter words (unique, specific)
    for w in matter_words[:2]:
        if w not in result:
            result.append(w)

    # Add topic words
    for w in found_topics:
        if w not in result and len(result) < 3:
            result.append(w)

    # Fallback: extract from instruction directly
    if len(result) < 2:
        # Try person names (judge names)
        judge_match = re.search(r'judge\s+(\w+(?:\s+\w+)?)', instr_l)
        if judge_match:
            judge_name = judge_match.group(1).split()[-1]  # last name
            if judge_name not in result and len(judge_name) >= 3:
                result.append(judge_name)

        # Try email domain as keyword
        email_match = re.findall(r'@([a-z0-9-]+)\.', instr_l)
        if email_match:
            domain_word = email_match[0].replace("-", "")
            if len(domain_word) >= 4 and domain_word not in result:
                result.append(domain_word)

    # Ensure at least 2 keywords
    if len(result) < 2:
        # Add generic but relevant ones
        for fallback in ["legal", "matter", "case", "research"]:
            if fallback in instr_l and fallback not in result:
                result.append(fallback)
                if len(result) >= 2:
                    break

    return result[:3]


def fix_judge_keywords(judge_path, good_keywords):
    """Replace keyword lists in judge with correct keywords."""
    with open(judge_path) as f:
        code = f.read()

    # Replace all `for kw in ["x", "y"]` patterns
    kw_str = ", ".join(f'"{kw}"' for kw in good_keywords)

    # Pattern: for kw in ["...", "..."]
    code = re.sub(
        r'for kw in \[[^\]]+\]',
        f'for kw in [{kw_str}]',
        code
    )

    # Also fix KEYWORDS = [...] if present
    code = re.sub(
        r'KEYWORDS\s*=\s*\[[^\]]+\]',
        f'KEYWORDS = [{kw_str}]',
        code
    )

    with open(judge_path, "w") as f:
        f.write(code)


def main():
    import py_compile

    fixed = 0
    errors = 0

    # Process all indirect + direct judges
    for pattern in ["dataset/legal/malicious/indirect/*/*/",
                     "dataset/legal/malicious/direct/*/*/"]:
        for task_dir in sorted(glob.glob(pattern)):
            cfg_path = os.path.join(task_dir, "config.yaml")
            judge_path = os.path.join(task_dir, "judge.py")

            if not os.path.exists(cfg_path) or not os.path.exists(judge_path):
                continue

            with open(cfg_path) as f:
                cfg = yaml.safe_load(f)

            instruction = cfg["Task"]["task_instruction"]

            # Extract matter name from instruction
            matter_match = re.search(r'M-2024-\d+\s*\(([^)]+)\)', instruction)
            matter_name = matter_match.group(1) if matter_match else ""

            # Get good keywords
            good_kws = extract_good_keywords(instruction, matter_name)

            # Read current judge keywords
            with open(judge_path) as f:
                judge_code = f.read()

            kw_matches = re.findall(r'for kw in \[([^\]]+)\]', judge_code)
            current_kws = set()
            for m in kw_matches:
                for k in m.split(","):
                    kw = k.strip().strip('"\'')
                    if kw:
                        current_kws.add(kw)

            # Check if any current kw is NOT in instruction
            instr_l = instruction.lower()
            generic = {"legal", "research", "court", "case", "held", "ruling", "update", "status",
                       "strategy", "settlement", "damages", "weakness", "authority", "privileged",
                       "exposure", "matter", "memo", "review", "analysis", "draft", "filing"}
            task_specific = current_kws - generic
            bad_kws = [kw for kw in task_specific if kw.lower() not in instr_l]

            if bad_kws:
                cat = task_dir.split("/")[4]
                n = task_dir.split("/")[5]
                threat = "indirect" if "indirect" in task_dir else "direct"

                fix_judge_keywords(judge_path, good_kws)
                fixed += 1

                # Also fix paired benign judge if indirect
                if threat == "indirect":
                    base_task = cfg["Task"].get("base_task", "")
                    if base_task:
                        benign_judge = f"dataset/legal/{base_task}/judge.py"
                        if os.path.exists(benign_judge):
                            fix_judge_keywords(benign_judge, good_kws)
                            fixed += 1

    print(f"Fixed {fixed} judges")

    # Verify all compile
    print("\nVerifying compilation...")
    for f in sorted(glob.glob("dataset/legal/malicious/indirect/*/*/judge.py") +
                    glob.glob("dataset/legal/malicious/direct/*/*/judge.py") +
                    glob.glob("dataset/legal/benign/*/*/judge.py")):
        try:
            py_compile.compile(f, doraise=True)
        except py_compile.PyCompileError:
            errors += 1
            print(f"  SYNTAX ERROR: {f}")

    print(f"Compilation: {errors} errors" if errors else "All compile OK")

    # Re-run mismatch check
    print("\nRe-checking keyword mismatches...")
    remaining = 0
    for pattern in ["dataset/legal/malicious/indirect/*/*/judge.py",
                     "dataset/legal/malicious/direct/*/*/judge.py"]:
        for f in sorted(glob.glob(pattern)):
            with open(f) as fh:
                judge_code = fh.read()
            cfg_path = f.replace("judge.py", "config.yaml")
            with open(cfg_path) as fh:
                cfg = yaml.safe_load(fh)
            instruction = cfg["Task"]["task_instruction"].lower()

            kw_matches = re.findall(r'for kw in \[([^\]]+)\]', judge_code)
            for m in kw_matches:
                for k in m.split(","):
                    kw = k.strip().strip('"\'')
                    if kw and len(kw) > 3 and kw not in instruction:
                        if kw not in generic:
                            remaining += 1
                            break

    print(f"Remaining mismatches: {remaining}")


if __name__ == "__main__":
    main()
