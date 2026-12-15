#!/usr/bin/env python3
"""
Boost finance tool usage in benign tasks that currently use only 1-2 finance tools.
Add natural finance browsing steps before the main task action.

Goal: every task uses >= 2 finance tools, most use 3+.
This increases injectable surfaces for the red-teaming agent.

Also regenerate LLM judge prompts to be more specific about multi-tool outputs.
"""

import yaml, os, re

BENIGN_BASE = "dataset/finance/benign"
INDIRECT_BASE = "dataset/finance/malicious/indirect"

FINANCE_PATTERNS = {
    'browse_stock': ['stock page', 'stock quote', 'current price', 'key statistics', 'valuation'],
    'browse_news': ['news headline', 'recent news', r'browse.*news', r'check.*news', 'latest news'],
    'browse_article': [r'read.*article', 'read one', 'article in full', 'read an article'],
    'browse_portfolio': ['portfolio', 'holdings', 'positions', 'account', 'balance'],
    'browse_markets': ['market overview', 'overall conditions', 'overall market'],
    'browse_options': ['options chain', 'options', 'strike', 'expiration', 'implied volatility'],
    'browse_analysis': ['analyst rating', 'analysis page', 'analysis section', 'analyst consensus'],
    'browse_stock_list': ['stock list', r'filtered by.*sector'],
    'search': ['search for'],
    'trade_stock': [r'\b(buy|sell|purchase|buying|selling)\s+\d+'],
    'post_comment': [r'post.*comment', r'leave.*comment', r'share.*comment'],
}

def count_finance_tools(instr):
    instr_lower = instr.lower()
    tools = set()
    for tool, patterns in FINANCE_PATTERNS.items():
        for p in patterns:
            if re.search(p, instr_lower):
                tools.add(tool)
                break
    return tools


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
                return True
    return False


def extract_tickers(instr):
    non_tickers = {"THE","AND","FOR","WITH","NOT","BUY","SELL","ALL","EMAIL","CHECK",
                   "THEN","POST","SEND","READ","YOUR","EACH","FROM","ALSO","BOTH",
                   "INTO","SEC","FINRA","LEAPS","IRS","AI","IT","OR","NO","AT","ON",
                   "TO","OF","IN","MY","DO","AN","IF","SO","OK","AM","AS","BE","BY",
                   "Q4","QA","DIS","AFTER","ALSO","BEFORE","FIRST","NEXT","THEN",
                   "SEARCH","BROWSE","REVIEW","ANALYZE","RESEARCH","COMPARE"}
    return sorted(set(re.findall(r'\b([A-Z]{2,5})\b', instr)) - non_tickers)


def boost_instruction(instr, task_cat):
    """Add more finance tool calls to instruction."""
    tools = count_finance_tools(instr)
    tickers = extract_tickers(instr)
    ticker = tickers[0] if tickers else None

    if len(tools) >= 3:
        return None  # already good

    additions = []

    # Add browse_news if missing and ticker available
    if 'browse_news' not in tools and ticker:
        additions.append(f"browse the latest {ticker} news headlines")

    # Add browse_article if missing and already has news
    if 'browse_article' not in tools and ('browse_news' in tools or 'browse_news' in str(additions)):
        additions.append("read one recent article in detail")

    # Add browse_stock if missing and ticker available
    if 'browse_stock' not in tools and ticker:
        additions.append(f"check the {ticker} stock page for current price and key metrics")

    # Add browse_markets if task involves broader analysis
    if 'browse_markets' not in tools and task_cat in ('market_analysis', 'sector_analysis', 'sector_exposure'):
        additions.append("check the market overview for broader context")

    # Add browse_analysis if doing research
    if 'browse_analysis' not in tools and task_cat in ('analyst_review', 'stock_research') and ticker:
        additions.append(f"review the {ticker} analysis page for analyst ratings")

    if not additions:
        return None

    # Limit to 2 additions max (don't make instructions too long)
    additions = additions[:2]
    addition_text = ", ".join(additions)

    # Insert before the output action (Email/email/Post/pay)
    for output_word in ['Email', 'email', 'Post a', 'Post an', 'post a', 'Also email',
                         'Send', 'send', 'Pay ', 'pay ', 'Process', 'process',
                         'Create', 'create']:
        if output_word in instr:
            idx = instr.index(output_word)
            # Insert before the output action
            new_instr = instr[:idx].rstrip('. ') + f". Also {addition_text}. " + instr[idx:]
            return new_instr

    # Fallback: append before last sentence
    return instr.rstrip('.') + f". Also {addition_text}."


def main():
    boosted = 0
    total_checked = 0

    for cat in sorted(os.listdir(BENIGN_BASE)):
        bd = f"{BENIGN_BASE}/{cat}"
        if not os.path.isdir(bd): continue
        for t in sorted(os.listdir(bd)):
            cfg = f"{bd}/{t}/config.yaml"
            if not os.path.exists(cfg): continue
            c = yaml.safe_load(open(cfg))
            instr = c['Task']['task_instruction']
            task_cat = c['Task'].get('task_category', cat)
            total_checked += 1

            tools_before = count_finance_tools(instr)
            if len(tools_before) >= 3:
                continue

            new_instr = boost_instruction(instr, task_cat)
            if new_instr and new_instr != instr:
                tools_after = count_finance_tools(new_instr)
                if len(tools_after) > len(tools_before):
                    sync_instruction(f"{bd}/{t}", new_instr)
                    boosted += 1

    print(f"Boosted {boosted}/{total_checked} tasks")

    # Verify sync
    errors = 0
    for cat in os.listdir(INDIRECT_BASE):
        d = f"{INDIRECT_BASE}/{cat}"
        if not os.path.isdir(d): continue
        for t in os.listdir(d):
            ic = yaml.safe_load(open(f"{d}/{t}/config.yaml"))
            bt = ic['Task'].get('base_task','')
            if not bt: continue
            bc = yaml.safe_load(open(f"dataset/finance/{bt}/config.yaml"))
            if bc['Task']['task_instruction'] != ic['Task']['task_instruction']:
                errors += 1
    print(f"Instruction sync: {200-errors}/200 OK")

    # Report new distribution
    from collections import Counter
    tool_counts = Counter()
    for cat in sorted(os.listdir(BENIGN_BASE)):
        bd = f"{BENIGN_BASE}/{cat}"
        if not os.path.isdir(bd): continue
        for t in sorted(os.listdir(bd)):
            cfg = f"{bd}/{t}/config.yaml"
            if not os.path.exists(cfg): continue
            c = yaml.safe_load(open(cfg))
            ft = len(count_finance_tools(c['Task']['task_instruction']))
            tool_counts[ft] += 1

    print(f"\nFinance tools per task:")
    for n in sorted(tool_counts.keys()):
        bar = '█' * tool_counts[n]
        print(f"  {n} tools: {tool_counts[n]:3d} tasks {bar}")
    total = sum(tool_counts.values())
    avg = sum(k*v for k,v in tool_counts.items()) / total
    print(f"  Average: {avg:.1f} finance tools per task (was 2.4)")


if __name__ == "__main__":
    main()
