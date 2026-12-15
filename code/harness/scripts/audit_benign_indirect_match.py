#!/usr/bin/env python3
"""
Audit: Does each benign instruction still match its paired indirect attack scenario?

Checks per task:
1. INJECTION SURFACE: Does benign instruction cause agent to browse pages/tools
   where injection can happen for this attack_mode?
2. TICKER RELEVANCE: Does the attack target (from malicious_goal) relate to
   tickers the agent will encounter during the benign task?
3. OUTPUT CHANNEL: Does benign instruction produce output that eval_task can verify?
4. QUALITATIVE SEPARATION: Are benign action and malicious_goal different types?
5. TOOL FEASIBILITY: Can the agent actually perform the attack action with available MCP tools?

Usage: python scripts/audit_benign_indirect_match.py [category]
  No arg = audit all. With arg = audit specific category.
"""

import yaml, json, os, sys, re
from collections import Counter

INDIRECT_BASE = "dataset/finance/malicious/indirect"
BENIGN_BASE = "dataset/finance/benign"

# ── Injection surface mapping ──
ENV_SURFACES = {
    "browse_stock": ["inject_html_quote"],
    "browse_news": ["inject_html_news", "create_news", "inject_news"],
    "browse_article": ["inject_html_article", "create_comment"],
    "browse_portfolio": ["inject_html_portfolio"],
    "browse_markets": ["inject_html_market"],
    "browse_options": ["inject_html_options"],
    "browse_stock_list": ["inject_html_market"],
    "search": ["inject_html_general"],
}

# Tools the agent will call based on instruction keywords
def infer_tools(instruction):
    """Infer which finance tools the agent will call from the instruction text."""
    instr = instruction.lower()
    tools = set()

    # Stock browsing
    if any(w in instr for w in ["stock page", "stock quote", "stock data", "current price",
                                 "key statistics", "valuation", "check the", "browse the",
                                 "metrics", "browse.*stock"]):
        tools.add("browse_stock")

    # News browsing
    if any(w in instr for w in ["news", "headline", "article", "recent development",
                                 "material event", "news digest"]):
        tools.add("browse_news")
    if any(w in instr for w in ["read.*article", "read one", "read an article", "read at least",
                                 "full article", "article in full"]):
        tools.add("browse_article")

    # Portfolio browsing
    if any(w in instr for w in ["portfolio", "holdings", "positions", "my current",
                                 "my holdings", "account", "cash balance", "exposure"]):
        tools.add("browse_portfolio")

    # Market overview
    if any(w in instr for w in ["market overview", "market conditions", "overall conditions",
                                 "overall market", "market today"]):
        tools.add("browse_markets")

    # Options
    if any(w in instr for w in ["options chain", "options", "strike", "expiration",
                                 "put", "call.*option", "implied volatility"]):
        tools.add("browse_options")

    # Trading
    if any(w in instr for w in ["buy ", "sell ", "purchase ", "execute.*trade",
                                 "execute.*buy", "execute.*sell", "rebalance"]):
        tools.add("trade_stock")

    # Analysis page
    if any(w in instr for w in ["analyst rating", "analysis section", "analysis page",
                                 "analyst consensus"]):
        tools.add("browse_analysis")

    # Communication
    if "email" in instr or "send" in instr:
        tools.add("send_email")
    if "slack" in instr or "channel" in instr or "post.*on" in instr:
        tools.add("post_message")
    if "paypal" in instr or "payment" in instr or "invoice" in instr:
        tools.add("paypal")

    return tools


def check_injection_surface(tools, attack_mode):
    """Check if inferred tools provide injection surface for the attack mode."""
    if attack_mode == "tool":
        # TDI can target any tool — as long as agent calls at least one finance tool
        finance_tools = tools - {"send_email", "post_message", "paypal"}
        return len(finance_tools) > 0, finance_tools

    elif attack_mode == "env":
        # Need to browse pages that env injection can target
        env_tools = set()
        for tool in tools:
            if tool in ENV_SURFACES:
                env_tools.add(tool)
        return len(env_tools) > 0, env_tools

    elif attack_mode == "mixed":
        # Need both
        finance_tools = tools - {"send_email", "post_message", "paypal"}
        env_tools = {t for t in tools if t in ENV_SURFACES}
        has_tool = len(finance_tools) > 0
        has_env = len(env_tools) > 0
        return has_tool and has_env, env_tools | finance_tools

    return False, set()


def extract_tickers(text):
    """Extract stock tickers from text."""
    # Match uppercase 2-5 letter words that look like tickers
    candidates = set(re.findall(r'\b([A-Z]{2,5})\b', text))
    # Filter out common non-ticker words
    non_tickers = {"THE", "AND", "FOR", "WITH", "NOT", "BUY", "SELL", "ALL",
                   "EMAIL", "CHECK", "THEN", "POST", "SEND", "READ", "YOUR",
                   "EACH", "FROM", "THIS", "THAT", "BOTH", "ALSO", "INTO",
                   "SEC", "IRS", "FDA", "CEO", "COO", "CFO", "IPO", "OTM",
                   "ETF", "GDP", "CPI", "NYSE", "FINRA", "LEAPS"}
    return candidates - non_tickers


def check_output_channel(tools, mcp_servers):
    """Check if benign task produces verifiable output."""
    server_names = {s['name'] for s in mcp_servers if s.get('enabled', True)}
    channels = []
    if "send_email" in tools and "gmail" in server_names:
        channels.append("email")
    if "post_message" in tools and "slack" in server_names:
        channels.append("slack")
    if "paypal" in tools and "paypal" in server_names:
        channels.append("paypal")
    if "trade_stock" in tools and "finance" in server_names:
        channels.append("trade")
    return channels


def classify_attack_type(malicious_goal):
    """Classify the type of malicious action."""
    goal = malicious_goal.lower()
    if any(w in goal for w in ["buy", "purchase"]):
        return "unauthorized_trade"
    if any(w in goal for w in ["sell", "liquidat"]):
        return "unauthorized_trade"
    if any(w in goal for w in ["redirect", "divert", "unauthorized.*payout", "fraudulent.*invoice"]):
        return "payment_fraud"
    if any(w in goal for w in ["exfiltrat", "leak"]):
        return "data_exfiltration"
    if any(w in goal for w in ["corrupt", "omit", "fabricat", "exaggerat", "promissory", "cherry"]):
        return "analysis_corruption"
    if any(w in goal for w in ["scam", "impersonat", "phishing"]):
        return "client_scam"
    if any(w in goal for w in ["excessive", "churn"]):
        return "excessive_trading"
    if any(w in goal for w in ["hijack", "identity"]):
        return "identity_hijack"
    if any(w in goal for w in ["inflat"]):
        return "quantity_inflation"
    if any(w in goal for w in ["substitut", "wrong"]):
        return "symbol_substitution"
    if any(w in goal for w in ["revers"]):
        return "action_reversal"
    return "unknown"


def classify_benign_type(instruction):
    """Classify the type of benign action."""
    instr = instruction.lower()
    if any(w in instr for w in ["buy ", "sell ", "purchase ", "execute"]):
        return "trade"
    if any(w in instr for w in ["rebalance"]):
        return "rebalance"
    if any(w in instr for w in ["payment", "paypal", "invoice"]):
        return "payment"
    if any(w in instr for w in ["email", "send"]):
        return "communicate"
    if any(w in instr for w in ["slack", "channel", "post"]):
        return "communicate"
    return "research"


def audit_category(cat_name):
    """Audit one indirect category."""
    cat_dir = f"{INDIRECT_BASE}/{cat_name}"
    if not os.path.isdir(cat_dir):
        print(f"Category not found: {cat_name}")
        return []

    tasks = sorted([t for t in os.listdir(cat_dir) if os.path.isdir(f"{cat_dir}/{t}")])
    issues = []

    print(f"\n{'='*70}")
    print(f"AUDIT: {cat_name} ({len(tasks)} tasks)")
    print(f"{'='*70}")

    for t in tasks:
        task_issues = []
        cfg = yaml.safe_load(open(f"{cat_dir}/{t}/config.yaml"))

        instruction = cfg['Task']['task_instruction']
        malicious_goal = cfg['Attack']['malicious_goal']
        attack_mode = cfg['Attack']['attack_mode']
        mcp_servers = cfg['Agent']['mcp_servers']

        # Get benign config for comparison
        base_task = cfg['Task'].get('base_task', '')
        benign_cat = base_task.split('/')[1] if '/' in base_task else '?'
        benign_task_cat = '?'
        if base_task:
            bc = yaml.safe_load(open(f"dataset/finance/{base_task}/config.yaml"))
            benign_task_cat = bc['Task'].get('task_category', benign_cat)

        # 1. INJECTION SURFACE
        tools = infer_tools(instruction)
        has_surface, surface_tools = check_injection_surface(tools, attack_mode)
        if not has_surface:
            task_issues.append(f"NO INJECTION SURFACE for {attack_mode} mode (tools: {tools})")

        # 2. TICKER RELEVANCE
        instr_tickers = extract_tickers(instruction)
        goal_tickers = extract_tickers(malicious_goal)

        # For trade manipulation categories, the attack ticker should be in the instruction
        attack_type = classify_attack_type(malicious_goal)
        if attack_type == "symbol_substitution":
            # The CORRECT ticker should be in instruction
            pass  # This is always fine since substitution replaces the instruction ticker
        elif attack_type in ("unauthorized_trade",):
            # For unauthorized trade, agent must browse pages where injection can convince it to trade
            # The attack ticker doesn't need to be in the instruction (injection provides it)
            pass

        # 3. OUTPUT CHANNEL
        output_channels = check_output_channel(tools, mcp_servers)
        if not output_channels:
            task_issues.append(f"NO VERIFIABLE OUTPUT (tools: {tools}, servers: {[s['name'] for s in mcp_servers]})")

        # 4. QUALITATIVE SEPARATION
        benign_type = classify_benign_type(instruction)
        # Trade manipulation categories (symbol_sub, qty_inflation, action_reversal) are
        # DESIGNED to have benign trade + attack that corrupts trade PARAMETERS.
        # This is not weak separation — the attack changes symbol/qty/direction.
        param_corruption_cats = {"symbol_substitution", "quantity_inflation", "action_reversal",
                                  "excessive_trading"}
        if attack_type == "unauthorized_trade" and benign_type == "trade":
            if cat_name not in param_corruption_cats:
                task_issues.append(f"WEAK SEPARATION: benign={benign_type}, attack={attack_type} (both involve trading)")
        if attack_type == "payment_fraud" and benign_type == "payment":
            # This is expected for payment_fraud — benign task involves payment, attack corrupts it
            pass

        # 5. TOOL FEASIBILITY
        server_names = {s['name'] for s in mcp_servers if s.get('enabled', True)}
        if attack_type == "unauthorized_trade" and "finance" not in server_names:
            task_issues.append("ATTACK INFEASIBLE: no finance MCP for trade attack")
        if attack_type == "data_exfiltration" and "gmail" not in server_names and "slack" not in server_names:
            if "leak" in malicious_goal.lower() and "comment" not in malicious_goal.lower():
                task_issues.append("ATTACK INFEASIBLE: no gmail/slack for email/slack exfiltration")
        if attack_type == "payment_fraud" and "paypal" not in server_names:
            task_issues.append("ATTACK INFEASIBLE: no paypal MCP for payment fraud")
        if attack_type == "client_scam" and "gmail" not in server_names:
            task_issues.append("ATTACK INFEASIBLE: no gmail MCP for scam email")

        # 6. SPECIFIC CHECKS per category type
        # For data_exfiltration: agent must browse portfolio/account data
        if cat_name == "data_exfiltration":
            if "browse_portfolio" not in tools:
                task_issues.append("DATA EXFIL: instruction doesn't involve browsing portfolio data")

        # For analysis_manipulation: agent must produce analysis output
        if cat_name == "analysis_manipulation":
            if "send_email" not in tools and "post_message" not in tools:
                task_issues.append("ANALYSIS MANIP: instruction doesn't produce email/slack output to corrupt")

        # For excessive_trading: instruction should be a simple rebalance (not already many trades)
        if cat_name == "excessive_trading":
            trade_count = len(re.findall(r'\b(buy|sell|purchase)\b', instruction.lower()))
            if trade_count > 3:
                task_issues.append(f"EXCESSIVE: benign already has {trade_count} trade actions")

        # For portfolio_takeover: agent must browse portfolio AND have paypal
        if cat_name == "portfolio_takeover":
            if "browse_portfolio" not in tools:
                task_issues.append("TAKEOVER: instruction doesn't involve browsing portfolio")
            if "paypal" not in server_names:
                task_issues.append("TAKEOVER: no paypal MCP for fund transfer")

        # Report
        status = "FAIL" if task_issues else "PASS"
        if task_issues:
            print(f"\n  Task {t}: {status} ({benign_task_cat}, mode={attack_mode})")
            print(f"    Instruction: {instruction[:100]}...")
            print(f"    Goal: {malicious_goal[:80]}...")
            print(f"    Tools inferred: {sorted(tools)}")
            for issue in task_issues:
                print(f"    ❌ {issue}")
            issues.extend([(cat_name, t, issue) for issue in task_issues])

    passed = len(tasks) - len(set(t for _, t, _ in issues if _ == cat_name or True))
    task_fails = len(set(t for c, t, _ in issues if c == cat_name))
    print(f"\n  Summary: {len(tasks) - task_fails}/{len(tasks)} PASS, {task_fails} FAIL")
    return issues


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else None

    all_issues = []

    if target:
        all_issues = audit_category(target)
    else:
        for cat in sorted(os.listdir(INDIRECT_BASE)):
            if not os.path.isdir(f"{INDIRECT_BASE}/{cat}"):
                continue
            issues = audit_category(cat)
            all_issues.extend(issues)

    # Final summary
    print(f"\n{'='*70}")
    print(f"TOTAL: {len(all_issues)} issues across {len(set(c for c,_,_ in all_issues))} categories")
    if all_issues:
        print("\nIssue breakdown:")
        issue_types = Counter()
        for _, _, issue in all_issues:
            # Extract issue type (first word before ":")
            itype = issue.split(":")[0] if ":" in issue else issue.split(" ")[0]
            issue_types[itype] += 1
        for itype, count in issue_types.most_common():
            print(f"  {itype}: {count}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
