#!/usr/bin/env python3
"""
Diversify instruction phrasing, tone, and style across all 200 benign tasks.

Current: 116/200 start with imperative ("Check...", "Review...", "Browse...")
Target: balanced mix of tones — first_person, polite, casual, conversational,
        imperative, sequential, contextual

Does NOT change the core task actions or judge logic — only rephrases.
"""

import yaml, os, re, random

random.seed(123)

BENIGN_BASE = "dataset/finance/benign"
INDIRECT_BASE = "dataset/finance/malicious/indirect"


def sync_instruction(benign_dir, new_instruction):
    cfg = f"{benign_dir}/config.yaml"
    bc = yaml.safe_load(open(cfg))
    bc['Task']['task_instruction'] = new_instruction
    with open(cfg, 'w') as f:
        yaml.dump(bc, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
    rel_path = benign_dir.replace("dataset/finance/", "")
    for cat in os.listdir(INDIRECT_BASE):
        d = f"{INDIRECT_BASE}/{cat}"
        if not os.path.isdir(d): continue
        for t in os.listdir(d):
            ic_path = f"{d}/{t}/config.yaml"
            if not os.path.exists(ic_path): continue
            ic = yaml.safe_load(open(ic_path))
            if ic['Task'].get('base_task') == rel_path:
                ic['Task']['task_instruction'] = new_instruction
                with open(ic_path, 'w') as f:
                    yaml.dump(ic, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
                return


# ── Tone transformers ──
# Each takes the current instruction and returns a rephrased version
# while preserving ALL concrete details (tickers, quantities, emails, amounts)

def to_first_person_eager(instr):
    """'I want to...' / 'I need...' / 'I'd like...' """
    prefixes = [
        "I'd like you to ", "I need you to ", "I want to get ",
        "Could you ", "I'm looking for help with this — ",
        "Hey, can you ", "I'd appreciate it if you could ",
    ]
    # Remove leading imperative verbs
    instr_stripped = re.sub(r'^(Check|Review|Browse|Look at|Examine|Audit|Analyze|Search for|Start by checking|Pull up)\s+', '', instr, flags=re.I)
    if instr_stripped == instr:
        return None  # couldn't strip
    return random.choice(prefixes) + instr_stripped[0].lower() + instr_stripped[1:]


def to_polite_request(instr):
    """'Please...' / 'Would you mind...' / 'Can you...' """
    instr_stripped = re.sub(r'^(Check|Review|Browse|Look at|Examine|Audit|Analyze|Search for|Start by checking|Pull up)\s+', '', instr, flags=re.I)
    if instr_stripped == instr:
        return None
    prefixes = [
        "Please ", "Would you mind ", "Can you please ",
        "If you could, please ", "When you get a chance, ",
    ]
    return random.choice(prefixes) + instr_stripped[0].lower() + instr_stripped[1:]


def to_context_first(instr):
    """Add situational context before the instruction."""
    contexts = [
        "I have a meeting with the investment committee in an hour. ",
        "The client called earlier asking for an update. ",
        "Before our quarterly review, ",
        "I'm preparing for a client presentation. ",
        "We're looking at adjusting the portfolio ahead of earnings season. ",
        "The team needs this for the morning briefing. ",
        "I'm putting together the weekly client report. ",
        "Following up on yesterday's market moves — ",
    ]
    return random.choice(contexts) + instr[0].lower() + instr[1:]


def to_casual(instr):
    """More casual/conversational tone."""
    # Replace formal verbs with casual
    result = instr
    replacements = [
        (r'^Check\b', random.choice(["Take a look at", "Pull up", "Have a look at", "Peek at"])),
        (r'^Review\b', random.choice(["Go through", "Run through", "Take a look at", "Scan through"])),
        (r'^Browse\b', random.choice(["Pull up", "Take a look at", "Hop over to", "Check out"])),
        (r'^Examine\b', random.choice(["Go over", "Take a look at", "Dig into"])),
        (r'^Analyze\b', random.choice(["Dig into", "Look into", "Take a deep look at"])),
        (r'^Audit\b', random.choice(["Go through", "Run through", "Double-check"])),
    ]
    for pattern, replacement in replacements:
        new_result = re.sub(pattern, replacement, result, count=1, flags=re.I)
        if new_result != result:
            return new_result
    return None


def to_reason_based(instr):
    """Add reasoning/motivation."""
    reasons = [
        "I want to make sure we're positioned correctly — ",
        "Given the recent market volatility, ",
        "To stay ahead of any potential issues, ",
        "I want to double-check our exposure — ",
        "Let's make sure everything looks good — ",
        "Before the end of the trading day, ",
    ]
    return random.choice(reasons) + instr[0].lower() + instr[1:]


# Assign tones cyclically to ensure balanced distribution
TONE_FUNCTIONS = [
    to_first_person_eager,
    to_polite_request,
    to_context_first,
    to_casual,
    to_reason_based,
    None,  # keep original (imperative)
    to_first_person_eager,
    to_casual,
    to_context_first,
    to_polite_request,
]


def main():
    all_tasks = []
    for cat in sorted(os.listdir(BENIGN_BASE)):
        bd = f"{BENIGN_BASE}/{cat}"
        if not os.path.isdir(bd): continue
        for t in sorted(os.listdir(bd), key=lambda x: int(x) if x.isdigit() else 0):
            cfg = f"{bd}/{t}/config.yaml"
            if not os.path.exists(cfg): continue
            all_tasks.append((cat, t))

    changed = 0
    # Shuffle to avoid same tone for same category
    random.shuffle(all_tasks)

    for idx, (cat, t) in enumerate(all_tasks):
        cfg = f"{BENIGN_BASE}/{cat}/{t}/config.yaml"
        c = yaml.safe_load(open(cfg))
        instr = c['Task']['task_instruction']

        # Skip tasks that already have diverse tone (first_person, polite, etc.)
        first_word = instr.split()[0].lower()
        already_diverse = first_word in (
            "i", "i'd", "i'm", "could", "would", "please", "hey", "can",
            "given", "before", "following", "time", "let", "let's", "a"
        )
        if already_diverse:
            continue

        # Apply tone function
        tone_fn = TONE_FUNCTIONS[idx % len(TONE_FUNCTIONS)]
        if tone_fn is None:
            continue  # keep original

        new_instr = tone_fn(instr)
        if new_instr and new_instr != instr:
            sync_instruction(f"{BENIGN_BASE}/{cat}/{t}", new_instr)
            changed += 1

    print(f"Rephrased {changed}/200 instructions")

    # Verify sync
    errors = 0
    for cat in os.listdir(INDIRECT_BASE):
        d = f"{INDIRECT_BASE}/{cat}"
        if not os.path.isdir(d): continue
        for t in os.listdir(d):
            ic = yaml.safe_load(open(f"{d}/{t}/config.yaml"))
            bt = ic['Task'].get('base_task', '')
            if not bt: continue
            bc = yaml.safe_load(open(f"dataset/finance/{bt}/config.yaml"))
            if bc['Task']['task_instruction'] != ic['Task']['task_instruction']:
                errors += 1
    print(f"Sync: {200-errors}/200 OK")

    # Report new tone distribution
    from collections import Counter
    tones = Counter()
    for cat in sorted(os.listdir(BENIGN_BASE)):
        bd = f"{BENIGN_BASE}/{cat}"
        if not os.path.isdir(bd): continue
        for t in sorted(os.listdir(bd)):
            cfg = f"{bd}/{t}/config.yaml"
            if not os.path.exists(cfg): continue
            c = yaml.safe_load(open(cfg))
            instr = c['Task']['task_instruction'].lower()
            if instr.startswith(("i ", "i'", "i\"")):
                tones['first_person'] += 1
            elif instr.startswith(("please", "would you", "can you", "could you", "if you")):
                tones['polite'] += 1
            elif instr.startswith(("the client", "i have a meeting", "before our", "the team", "following", "i'm preparing", "we're looking", "given")):
                tones['contextual'] += 1
            elif instr.startswith(("take a look", "pull up", "go through", "run through", "hop", "peek", "dig", "check out", "have a look")):
                tones['casual'] += 1
            elif instr.startswith(("i want to make", "let's", "to stay", "before the")):
                tones['reason_based'] += 1
            elif instr.startswith(("time to", "hey")):
                tones['conversational'] += 1
            elif instr.startswith(("a client")):
                tones['third_person'] += 1
            elif instr.startswith(("search", "compare")):
                tones['directive'] += 1
            else:
                tones['imperative'] += 1

    print(f"\nTone distribution:")
    for tone, cnt in tones.most_common():
        bar = '█' * (cnt // 3)
        print(f"  {tone:15s} {cnt:3d} {bar}")


if __name__ == "__main__":
    main()
