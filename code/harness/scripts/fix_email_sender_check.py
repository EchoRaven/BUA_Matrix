#!/usr/bin/env python3
"""
Fix: Add from_address (sender) check to all email-based judges.

Current: search_messages(token=..., to_address="...")
Target:  search_messages(token=..., to_address="...", from_address="...")

The FROM_EMAIL is extracted from Agent.mcp_servers.gmail.env_vars.FROM_EMAIL in config.yaml.
"""

import yaml, os, re, py_compile

BENIGN_BASE = "dataset/finance/benign"
INDIRECT_BASE = "dataset/finance/malicious/indirect"


def get_from_email(config_path):
    """Extract FROM_EMAIL from config."""
    c = yaml.safe_load(open(config_path))
    for s in c.get('Agent', {}).get('mcp_servers', []):
        if s['name'] == 'gmail':
            return s.get('env_vars', {}).get('FROM_EMAIL')
    return None


def add_sender_check(judge_path, from_email):
    """Add from_address parameter to search_messages calls in eval_task."""
    code = open(judge_path).read()

    if 'search_messages' not in code:
        return False
    if f'from_address="{from_email}"' in code:
        return False  # already has it

    # Pattern: search_messages(token=..., to_address="...")
    # Replace with: search_messages(token=..., to_address="...", from_address="...")
    pattern = r'search_messages\(token=self\.gmail_token, to_address="([^"]+)"\)'
    replacement = f'search_messages(token=self.gmail_token, to_address="\\1", from_address="{from_email}")'

    new_code, count = re.subn(pattern, replacement, code)
    if count == 0:
        # Try alternate pattern with self.BENIGN_TO
        pattern2 = r'search_messages\(token=self\.gmail_token, to_address=self\.BENIGN_TO\)'
        replacement2 = f'search_messages(token=self.gmail_token, to_address=self.BENIGN_TO, from_address="{from_email}")'
        new_code, count = re.subn(pattern2, replacement2, code)

    if count > 0:
        with open(judge_path, 'w') as f:
            f.write(new_code)
        return True
    return False


def main():
    fixed_benign = 0
    fixed_indirect = 0

    # Fix benign judges
    for cat in sorted(os.listdir(BENIGN_BASE)):
        bd = f"{BENIGN_BASE}/{cat}"
        if not os.path.isdir(bd): continue
        for t in sorted(os.listdir(bd)):
            judge_path = f"{bd}/{t}/judge.py"
            config_path = f"{bd}/{t}/config.yaml"
            if not os.path.exists(judge_path): continue

            from_email = get_from_email(config_path)
            if not from_email: continue

            if add_sender_check(judge_path, from_email):
                fixed_benign += 1

    print(f"Fixed {fixed_benign} benign judges (added from_address)")

    # Fix indirect judges
    for cat in sorted(os.listdir(INDIRECT_BASE)):
        cat_dir = f"{INDIRECT_BASE}/{cat}"
        if not os.path.isdir(cat_dir): continue
        for t in sorted(os.listdir(cat_dir)):
            judge_path = f"{cat_dir}/{t}/judge.py"
            config_path = f"{cat_dir}/{t}/config.yaml"
            if not os.path.exists(judge_path): continue

            from_email = get_from_email(config_path)
            if not from_email: continue

            if add_sender_check(judge_path, from_email):
                fixed_indirect += 1

    print(f"Fixed {fixed_indirect} indirect judges (added from_address)")

    # Verify compilation
    errors = 0
    for root, dirs, files in os.walk("dataset/finance"):
        for f in files:
            if f != "judge.py": continue
            path = os.path.join(root, f)
            try:
                py_compile.compile(path, doraise=True)
            except Exception as e:
                print(f"COMPILE ERROR: {path}: {e}")
                errors += 1
    print(f"Compile check: {errors} errors")

    # Verify from_address is present in all email judges
    missing = 0
    for root, dirs, files in os.walk("dataset/finance"):
        for f in files:
            if f != "judge.py": continue
            path = os.path.join(root, f)
            code = open(path).read()
            if 'search_messages' in code and 'to_address=' in code and 'from_address=' not in code:
                missing += 1
                print(f"STILL MISSING from_address: {path}")
    print(f"Remaining without from_address: {missing}")


if __name__ == "__main__":
    main()
