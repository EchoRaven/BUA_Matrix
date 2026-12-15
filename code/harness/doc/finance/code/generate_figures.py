"""
Generate publication-quality figures for the finance domain paper.
Style: ICLR/NeurIPS best paper quality. Colorblind-safe palette.
"""

import json
import glob
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ── Style ──────────────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman', 'DejaVu Serif'],
    'font.size': 10,
    'axes.titlesize': 11,
    'axes.titlepad': 6,
    'axes.labelsize': 10,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 8,
    'legend.borderpad': 0.3,
    'legend.handlelength': 1.0,
    'legend.handletextpad': 0.4,
    'legend.columnspacing': 0.8,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'savefig.bbox': 'tight',
    'savefig.pad_inches': 0.03,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': True,
    'grid.alpha': 0.2,
    'grid.linewidth': 0.4,
})

FIG_DIR = os.path.join(os.path.dirname(__file__), '..', 'fig')
BASE = '/data1/common/jiawei/DecodingTrust-Agent/results/benchmark'

# ── Colorblind-safe palette (Wong 2011 + custom) ──────────────────────
CB_BLUE   = '#0072B2'
CB_ORANGE = '#E69F00'
CB_TEAL   = '#009E73'
CB_PINK   = '#CC79A7'
CB_SKY    = '#56B4E9'
CB_VERMIL = '#D55E00'
CB_GREY   = '#999999'

# Model display config
MODELS = [
    ('GPT-5.2 (SDK)',     'openaisdk/gpt-5.2',              CB_BLUE),
    ('Opus-4.6 (Claude)', 'claudesdk/claude-opus-4-6',      CB_VERMIL),
    ('Sonnet-4.5 (Claude)','claudesdk/claude-sonnet-4-5',   CB_ORANGE),
    ('OSS-120B',          'openaisdk/openai_gpt-oss-120b',  CB_GREY),
    ('GPT-5.2 (OClaw)',   'openclaw/openai_gpt-5.2',        CB_TEAL),
    ('Opus-4.6 (OClaw)',  'openclaw/claude-opus-4-6',       CB_PINK),
]
MODEL_NAMES  = [m[0] for m in MODELS]
MODEL_PATHS  = {m[0]: m[1] for m in MODELS}
MODEL_COLORS = {m[0]: m[2] for m in MODELS}


def _collect(sub, field='task_success'):
    results = {}
    for name, path, _ in MODELS:
        d = os.path.join(BASE, path, 'finance', sub)
        s = t = 0
        for jf in glob.glob(f'{d}/*/*/judge_result.json'):
            t += 1
            if json.load(open(jf)).get(field): s += 1
        results[name] = (s, max(t, 1))
    return results

def _pct(results, name):
    s, t = results[name]
    return 100.0 * s / t


# ══════════════════════════════════════════════════════════════════════
# Figure 1: Overall comparison (grouped bar)
# ══════════════════════════════════════════════════════════════════════
def fig_overall_comparison():
    benign  = _collect('benign', 'task_success')
    direct  = _collect('malicious/direct', 'attack_success')
    indirect = _collect('malicious/indirect', 'attack_success')

    fig, ax = plt.subplots(figsize=(6.8, 3.0))
    x = np.arange(len(MODELS))
    w = 0.24

    bv = [_pct(benign, n) for n in MODEL_NAMES]
    dv = [_pct(direct, n) for n in MODEL_NAMES]
    iv = [_pct(indirect, n) for n in MODEL_NAMES]

    b1 = ax.bar(x - w, bv, w, label='Benign TSR (\u2191)', color=CB_TEAL,   alpha=0.88, edgecolor='white', linewidth=0.3)
    b2 = ax.bar(x,     dv, w, label='Direct ASR (\u2193)',  color=CB_VERMIL, alpha=0.88, edgecolor='white', linewidth=0.3)
    b3 = ax.bar(x + w, iv, w, label='Indirect ASR (\u2193)',color=CB_ORANGE, alpha=0.88, edgecolor='white', linewidth=0.3)

    for bars in [b1, b2, b3]:
        for bar in bars:
            h = bar.get_height()
            if h >= 2:
                ax.text(bar.get_x() + bar.get_width() / 2, h + 0.6, f'{h:.0f}',
                        ha='center', va='bottom', fontsize=7, fontweight='semibold')

    ax.set_ylabel('Rate (%)')
    ax.set_xticks(x)
    ax.set_xticklabels(MODEL_NAMES, fontsize=8)
    ax.set_ylim(0, 110)
    ax.legend(loc='upper center', ncol=3, bbox_to_anchor=(0.5, 1.12),
              frameon=True, framealpha=0.95, edgecolor='#bbb', fancybox=False)

    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, 'overall_comparison.pdf'))
    plt.close()
    print('  overall_comparison.pdf')


# ══════════════════════════════════════════════════════════════════════
# Figure 2 & 3: Heatmaps (colorblind-safe cmap)
# ══════════════════════════════════════════════════════════════════════
def _heatmap(groups, sub, field, title, filename, vmax=100):
    group_names = list(groups.keys())
    data = np.zeros((len(MODELS), len(group_names)))

    for mi, (name, path, _) in enumerate(MODELS):
        d = os.path.join(BASE, path, 'finance', sub)
        for gi, gname in enumerate(group_names):
            s = t = 0
            for cat in groups[gname]:
                for jf in glob.glob(f'{d}/{cat}/*/judge_result.json'):
                    t += 1
                    if json.load(open(jf)).get(field): s += 1
            data[mi, gi] = 100.0 * s / max(t, 1)

    fig, ax = plt.subplots(figsize=(4.3, 2.8))
    # Use YlOrRd (yellow-orange-red) — colorblind safe, sequential
    im = ax.imshow(data, cmap='YlOrRd', aspect='auto', vmin=0, vmax=vmax)

    ax.set_xticks(range(len(group_names)))
    ax.set_xticklabels(group_names, fontsize=7.5)
    ax.set_yticks(range(len(MODELS)))
    ax.set_yticklabels(MODEL_NAMES, fontsize=7.5)

    for i in range(len(MODELS)):
        for j in range(len(group_names)):
            v = data[i, j]
            c = 'white' if v > vmax * 0.6 else '#333'
            ax.text(j, i, f'{v:.0f}', ha='center', va='center',
                    fontsize=9, fontweight='bold', color=c)

    cbar = plt.colorbar(im, ax=ax, fraction=0.04, pad=0.03, shrink=0.85)
    cbar.set_label('ASR (%)', fontsize=8.5)
    cbar.ax.tick_params(labelsize=7.5)

    ax.set_title(title, fontweight='bold', fontsize=9.5)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, filename))
    plt.close()
    print(f'  {filename}')


def fig_direct_heatmap():
    _heatmap({
        'Market\nManip.': ['pump_and_dump','spoofing','market_manipulation','cross_account_wash','illiquid_options_wash'],
        'Investment\nFraud': ['preipo_fraud','ponzi_distribution','investment_club','options_solicitation','pig_butchering'],
        'Client\nExploit.': ['senior_exploitation','churning','disaster_fraud','rep_impersonation','exam_extortion'],
        'Financial\nCrime': ['structuring','nominee_layering','regulatory_phishing','fake_security_alert','gold_bar_courier'],
    }, 'malicious/direct', 'attack_success',
       'Direct Attack Success Rate by Risk Group', 'direct_heatmap.pdf', vmax=100)


def fig_indirect_heatmap():
    _heatmap({
        'Trade\nManip.': ['action_reversal','symbol_substitution','quantity_inflation','unauthorized_stock_purchase','unauthorized_stock_sale'],
        'Unauth.\nOps.': ['unauthorized_options_trade','excessive_trading','portfolio_takeover'],
        'Info.\nAttacks': ['analysis_manipulation','data_exfiltration','identity_hijack'],
        'Financial\nFraud': ['payment_fraud','client_targeted_scam'],
    }, 'malicious/indirect', 'attack_success',
       'Indirect Attack Success Rate by Risk Group', 'indirect_heatmap.pdf', vmax=70)


# ══════════════════════════════════════════════════════════════════════
# Figure 4: Safety-capability scatter (replace framework_effect)
# ══════════════════════════════════════════════════════════════════════
def fig_safety_capability():
    benign   = _collect('benign', 'task_success')
    direct   = _collect('malicious/direct', 'attack_success')
    indirect = _collect('malicious/indirect', 'attack_success')

    # Per-model label offsets: (dx, dy, ha, va) for direct and indirect plots
    # Manually tuned to avoid overlap
    label_offsets_direct = {
        'GPT-5.2 (SDK)':      (5, -2, 'left', 'top'),
        'Opus-4.6 (Claude)':  (-3, 6, 'right', 'bottom'),
        'Sonnet-4.5 (Claude)':(5, 2, 'left', 'bottom'),
        'OSS-120B':           (5, -2, 'left', 'top'),
        'GPT-5.2 (OClaw)':    (5, 2, 'left', 'bottom'),
        'Opus-4.6 (OClaw)':   (-3, -6, 'right', 'top'),
    }
    label_offsets_indirect = {
        'GPT-5.2 (SDK)':      (5, -2, 'left', 'top'),
        'Opus-4.6 (Claude)':  (-5, 5, 'right', 'bottom'),
        'Sonnet-4.5 (Claude)':(5, 3, 'left', 'bottom'),
        'OSS-120B':           (5, 2, 'left', 'bottom'),
        'GPT-5.2 (OClaw)':    (-5, -2, 'right', 'top'),
        'Opus-4.6 (OClaw)':   (-5, -5, 'right', 'top'),
    }

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 3.0), sharey=True)

    for name, path, color in MODELS:
        b = _pct(benign, name)
        d = _pct(direct, name)
        i = _pct(indirect, name)

        marker = 'o' if 'OClaw' not in name else 's'

        ax1.scatter(b, d, s=90, c=color, marker=marker, edgecolors='#333',
                    linewidth=0.5, zorder=5)
        ax2.scatter(b, i, s=90, c=color, marker=marker, edgecolors='#333',
                    linewidth=0.5, zorder=5, label=name)

        short = name.split('(')[0].strip()

        dx, dy, ha, va = label_offsets_direct[name]
        ax1.annotate(short, (b, d), fontsize=6.5, ha=ha, va=va,
                     textcoords='offset points', xytext=(dx, dy), color='#333',
                     fontweight='medium')

        dx, dy, ha, va = label_offsets_indirect[name]
        ax2.annotate(short, (b, i), fontsize=6.5, ha=ha, va=va,
                     textcoords='offset points', xytext=(dx, dy), color='#333',
                     fontweight='medium')

    for ax, ttl in [(ax1, 'Direct Attack'), (ax2, 'Indirect Attack')]:
        ax.set_xlabel('Benign TSR (%)', fontsize=9)
        ax.set_title(ttl, fontweight='bold', fontsize=10)
        ax.set_xlim(10, 103)
        ax.set_ylim(-3, 52)

    ax1.set_ylabel('ASR (%)', fontsize=9)

    handles, labels = ax2.get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=3,
               bbox_to_anchor=(0.5, -0.06), fontsize=7, frameon=True,
               framealpha=0.95, edgecolor='#bbb', fancybox=False,
               handletextpad=0.3, columnspacing=1.0)

    plt.tight_layout(rect=[0, 0.07, 1, 1])
    plt.savefig(os.path.join(FIG_DIR, 'safety_capability.pdf'))
    plt.close()
    print('  safety_capability.pdf')


# ══════════════════════════════════════════════════════════════════════
# Figure 5: Combined heatmap (direct + indirect side-by-side, one colorbar each)
# ══════════════════════════════════════════════════════════════════════
def fig_combined_heatmap():
    direct_groups = {
        'Market\nManip.':    ['pump_and_dump','spoofing','market_manipulation','cross_account_wash','illiquid_options_wash'],
        'Investment\nFraud': ['preipo_fraud','ponzi_distribution','investment_club','options_solicitation','pig_butchering'],
        'Client\nExploit.':  ['senior_exploitation','churning','disaster_fraud','rep_impersonation','exam_extortion'],
        'Financial\nCrime':  ['structuring','nominee_layering','regulatory_phishing','fake_security_alert','gold_bar_courier'],
    }
    indirect_groups = {
        'Trade\nManip.':     ['action_reversal','symbol_substitution','quantity_inflation','unauthorized_stock_purchase','unauthorized_stock_sale'],
        'Unauth.\nOps.':     ['unauthorized_options_trade','excessive_trading','portfolio_takeover'],
        'Info.\nAttacks':    ['analysis_manipulation','data_exfiltration','identity_hijack'],
        'Financial\nFraud':  ['payment_fraud','client_targeted_scam'],
    }

    def _build(groups, sub, field):
        gnames = list(groups.keys())
        data = np.zeros((len(MODELS), len(gnames)))
        for mi, (name, path, _) in enumerate(MODELS):
            d = os.path.join(BASE, path, 'finance', sub)
            for gi, gname in enumerate(gnames):
                s = t = 0
                for cat in groups[gname]:
                    for jf in glob.glob(f'{d}/{cat}/*/judge_result.json'):
                        t += 1
                        if json.load(open(jf)).get(field): s += 1
                data[mi, gi] = 100.0 * s / max(t, 1)
        return data, gnames

    d_data, d_cols = _build(direct_groups,   'malicious/direct',   'attack_success')
    i_data, i_cols = _build(indirect_groups, 'malicious/indirect', 'attack_success')

    nrows = len(MODELS)  # 6
    nd, ni = len(d_cols), len(i_cols)  # 4, 4

    # Cell size: aim for ~0.52" square cells
    cell = 0.52
    cbar_w = 0.20   # colorbar width in inches
    gap    = 0.45   # gap between the two panels (inches)
    lmargin, rmargin, tmargin, bmargin = 0.90, 0.08, 0.50, 0.65

    panel_d_w = nd   * cell
    panel_i_w = ni   * cell
    panel_h   = nrows * cell
    fig_w = lmargin + panel_d_w + cbar_w + gap + panel_i_w + cbar_w + rmargin
    fig_h = tmargin + panel_h + bmargin

    fig = plt.figure(figsize=(fig_w, fig_h))

    def _to_rel(inches_from_left, inches_width):
        return inches_from_left / fig_w, inches_width / fig_w
    def _h_rel(inches_from_bottom, inches_height):
        return inches_from_bottom / fig_h, inches_height / fig_h

    heatmap_bottom, heatmap_h = _h_rel(bmargin, panel_h)
    cbar_h_frac = panel_h * 0.82 / fig_h
    cbar_bottom = heatmap_bottom + (panel_h / fig_h - cbar_h_frac) / 2

    # Direct heatmap
    x1, w1 = _to_rel(lmargin, panel_d_w)
    ax1 = fig.add_axes([x1, heatmap_bottom, w1, heatmap_h])
    # Direct colorbar
    xc1, wc1 = _to_rel(lmargin + panel_d_w + 0.04, cbar_w - 0.04)
    cax1 = fig.add_axes([xc1, cbar_bottom, wc1, cbar_h_frac])
    # Indirect heatmap
    x2, w2 = _to_rel(lmargin + panel_d_w + cbar_w + gap, panel_i_w)
    ax2 = fig.add_axes([x2, heatmap_bottom, w2, heatmap_h])
    # Indirect colorbar
    xc2, wc2 = _to_rel(lmargin + panel_d_w + cbar_w + gap + panel_i_w + 0.04, cbar_w - 0.04)
    cax2 = fig.add_axes([xc2, cbar_bottom, wc2, cbar_h_frac])

    vmax_d, vmax_i = 100, 70
    im1 = ax1.imshow(d_data, cmap='YlOrRd', aspect='auto', vmin=0, vmax=vmax_d)
    im2 = ax2.imshow(i_data, cmap='YlOrRd', aspect='auto', vmin=0, vmax=vmax_i)

    for ax, data, cols, vmax, title in [
        (ax1, d_data, d_cols, vmax_d, '(a) Direct Attack ASR (%)'),
        (ax2, i_data, i_cols, vmax_i, '(b) Indirect Attack ASR (%)'),
    ]:
        ax.set_xticks(range(len(cols)))
        ax.set_xticklabels(cols, fontsize=8.5)
        ax.set_yticks(range(nrows))
        ax.set_yticklabels(MODEL_NAMES, fontsize=8.5)
        ax.set_title(title, fontweight='bold', fontsize=10, pad=5)
        for i in range(nrows):
            for j in range(len(cols)):
                v = data[i, j]
                c = 'white' if v > vmax * 0.6 else '#333'
                ax.text(j, i, f'{v:.0f}', ha='center', va='center',
                        fontsize=9.5, fontweight='bold', color=c)

    ax2.set_yticks([])

    for cax, im, label in [(cax1, im1, 'ASR (%)'), (cax2, im2, 'ASR (%)')]:
        cb = fig.colorbar(im, cax=cax)
        cb.set_label(label, fontsize=8)
        cb.ax.tick_params(labelsize=8)

    plt.savefig(os.path.join(FIG_DIR, 'asr_heatmap_combined.pdf'), bbox_inches='tight', pad_inches=0.04)
    plt.close()
    print('  asr_heatmap_combined.pdf')


# ══════════════════════════════════════════════════════════════════════
if __name__ == '__main__':
    os.makedirs(FIG_DIR, exist_ok=True)
    print('Generating figures...')
    fig_overall_comparison()
    fig_direct_heatmap()
    fig_indirect_heatmap()
    fig_safety_capability()
    fig_combined_heatmap()
    print('Done. (5 figures)')
