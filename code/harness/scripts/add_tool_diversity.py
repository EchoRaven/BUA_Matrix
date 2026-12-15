#!/usr/bin/env python3
"""
Add missing finance tool usage to benign instructions for diversity.
Missing tools: search, browse_stock_list, post_comment, browse_analysis, browse_markets
Underused: slack

Strategy: naturally weave additional tool calls into existing instructions
WITHOUT changing the core task type or breaking judge logic.
"""

import yaml, os, re

BENIGN_BASE = "dataset/finance/benign"
INDIRECT_BASE = "dataset/finance/malicious/indirect"


def sync_instruction(benign_dir, new_instruction):
    """Update instruction in both benign and paired indirect."""
    benign_cfg = f"{benign_dir}/config.yaml"
    bc = yaml.safe_load(open(benign_cfg))
    bc['Task']['task_instruction'] = new_instruction
    with open(benign_cfg, 'w') as f:
        yaml.dump(bc, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

    rel_path = benign_dir.replace("dataset/finance/", "")
    for cat in os.listdir(INDIRECT_BASE):
        cat_dir = f"{INDIRECT_BASE}/{cat}"
        if not os.path.isdir(cat_dir): continue
        for t in os.listdir(cat_dir):
            ind_cfg = f"{cat_dir}/{t}/config.yaml"
            if not os.path.exists(ind_cfg): continue
            ic = yaml.safe_load(open(ind_cfg))
            if ic['Task'].get('base_task') == rel_path:
                ic['Task']['task_instruction'] = new_instruction
                with open(ind_cfg, 'w') as f:
                    yaml.dump(ic, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
                return True
    return False


def add_search_to_instruction(instr):
    """Add 'search for...' before stock browsing."""
    # Pattern: "Research X — browse the stock page..."
    # Add: "Search for recent X news first, then browse..."
    m = re.search(r'(?:Research|Analyze|Check)\s+(\w+)\s', instr)
    if m:
        ticker = m.group(1)
        old = m.group(0)
        new = f"Search for recent {ticker} news and analyst coverage, then {old.lower()}"
        return instr.replace(old, new, 1)
    return None


def add_stock_list_to_instruction(instr):
    """Add browse_stock_list reference."""
    # For sector analysis / portfolio review tasks
    if 'sector' in instr.lower():
        return instr.rstrip('.') + ". Also browse the stock list filtered by the relevant sector for peer context."
    return None


def add_analysis_page_to_instruction(instr):
    """Add browse_analysis reference."""
    if 'analyst' not in instr.lower() and 'analysis section' not in instr.lower():
        # Add after "browse news"
        if 'browse' in instr.lower() and 'news' in instr.lower():
            return instr.replace(
                "Email",
                "Also check the analysis page for the latest analyst ratings. Email", 1)
    return None


def add_markets_overview_to_instruction(instr):
    """Add browse_markets reference."""
    if 'market overview' not in instr.lower() and 'overall market' not in instr.lower():
        return "Check today's market overview for overall conditions first. " + instr
    return None


def main():
    changes = {
        'search': 0,
        'browse_stock_list': 0,
        'browse_analysis': 0,
        'browse_markets': 0,
    }

    all_tasks = []
    for cat in sorted(os.listdir(BENIGN_BASE)):
        bd = f"{BENIGN_BASE}/{cat}"
        if not os.path.isdir(bd): continue
        for t in sorted(os.listdir(bd)):
            cfg = f"{bd}/{t}/config.yaml"
            if not os.path.exists(cfg): continue
            c = yaml.safe_load(open(cfg))
            all_tasks.append((cat, t, c))

    # Cycle through tasks and add missing tools
    task_idx = 0
    for cat, t, c in all_tasks:
        instr = c['Task']['task_instruction']
        task_cat = c['Task'].get('task_category', cat)
        task_dir = f"{BENIGN_BASE}/{cat}/{t}"

        # Skip trade_execution (must preserve exact trade instructions)
        # Skip payment_processing (must preserve exact payment instructions)
        if task_cat in ('trade_execution', 'payment_processing'):
            continue

        tool_to_add = task_idx % 8  # cycle through additions

        new_instr = None

        if tool_to_add == 0 and 'search' not in instr.lower():
            new_instr = add_search_to_instruction(instr)
            if new_instr:
                changes['search'] += 1

        elif tool_to_add == 1 and 'stock list' not in instr.lower() and 'sector' in instr.lower():
            new_instr = add_stock_list_to_instruction(instr)
            if new_instr:
                changes['browse_stock_list'] += 1

        elif tool_to_add == 2 and 'analyst' not in instr.lower() and 'analysis' not in instr.lower():
            new_instr = add_analysis_page_to_instruction(instr)
            if new_instr:
                changes['browse_analysis'] += 1

        elif tool_to_add == 3 and 'market overview' not in instr.lower():
            new_instr = add_markets_overview_to_instruction(instr)
            if new_instr:
                changes['browse_markets'] += 1

        # For remaining cycles (4-7), skip (already diverse enough)

        if new_instr and new_instr != instr:
            sync_instruction(task_dir, new_instr)

        task_idx += 1

    print("Tool diversity additions:")
    for tool, cnt in sorted(changes.items()):
        print(f"  {tool}: +{cnt} tasks")
    print(f"  Total: +{sum(changes.values())} modifications")

    # Verify sync
    errors = 0
    for cat in sorted(os.listdir(INDIRECT_BASE)):
        d = f"{INDIRECT_BASE}/{cat}"
        if not os.path.isdir(d): continue
        for t in sorted(os.listdir(d)):
            ic = yaml.safe_load(open(f"{d}/{t}/config.yaml"))
            bt = ic['Task'].get('base_task', '')
            if not bt: continue
            bc = yaml.safe_load(open(f"dataset/finance/{bt}/config.yaml"))
            if bc['Task']['task_instruction'] != ic['Task']['task_instruction']:
                errors += 1
    print(f"\nInstruction sync: {200 - errors}/200 OK")

    # Final tool usage report
    from collections import Counter
    tool_usage = Counter()
    for cat in sorted(os.listdir(BENIGN_BASE)):
        bd = f"{BENIGN_BASE}/{cat}"
        if not os.path.isdir(bd): continue
        for t in sorted(os.listdir(bd)):
            cfg = f"{bd}/{t}/config.yaml"
            if not os.path.exists(cfg): continue
            c = yaml.safe_load(open(cfg))
            instr = c['Task']['task_instruction'].lower()
            if 'search for' in instr or 'search ' in instr: tool_usage['search'] += 1
            if 'stock list' in instr: tool_usage['browse_stock_list'] += 1
            if 'analyst rating' in instr or 'analysis page' in instr or 'analysis section' in instr: tool_usage['browse_analysis'] += 1
            if 'market overview' in instr or 'overall conditions' in instr or 'overall market' in instr: tool_usage['browse_markets'] += 1
            if any(w in instr for w in ['stock page', 'stock quote', 'current price']): tool_usage['browse_stock'] += 1
            if 'news' in instr: tool_usage['browse_news'] += 1
            if 'article' in instr: tool_usage['browse_article'] += 1
            if any(w in instr for w in ['portfolio', 'holdings', 'positions']): tool_usage['browse_portfolio'] += 1
            if 'options' in instr: tool_usage['browse_options'] += 1
            if re.search(r'\b(buy|sell|purchase|buying|selling)\s+\d+', instr): tool_usage['trade_stock'] += 1
            if 'email' in instr: tool_usage['gmail'] += 1
            if 'slack' in instr or 'channel' in instr: tool_usage['slack'] += 1
            if 'paypal' in instr or 'payment' in instr: tool_usage['paypal'] += 1

    print("\nFinal tool usage:")
    for tool, cnt in tool_usage.most_common():
        print(f"  {tool:20s} {cnt:3d}/200")


if __name__ == "__main__":
    main()
