"""Analyze the three completed fresh markets in the 100-round wealth campaign."""
import json
import math
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 300

ROOT = Path(__file__).resolve().parent / "runs" / "wealth_live_12llm_100round_fast110"
MARKETS = {
    "s42_heterogeneous": ("42 heterogeneous", '#287c8e', '-'),
    "s43_equal": ("43 equal", '#64748b', '--'),
    "s43_heterogeneous": ("43 heterogeneous", '#b56b43', '-.'),
}

def compute_gini(values):
    x = sorted(values)
    n = len(x)
    total = math.fsum(x)
    return 0.0 if total == 0 else 2 * math.fsum((i + 1) * v for i, v in enumerate(x)) / (n * total) - (n + 1) / n

def analyze_market(m_name):
    m_dir = ROOT / m_name
    ledger_path = m_dir / "ledger.jsonl"
    manifest_path = m_dir / "manifest.json"
    
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
        
    rounds_data = []
    deliveries = []
    fresh_responses = 0
    
    with open(ledger_path, "r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            kind = obj.get("kind")
            if kind == "round":
                rounds_data.append(obj)
            elif kind == "wire_response":
                fresh_responses += 1
            elif kind == "delivery_attempt" and obj.get("status") == "returned":
                deliveries.append(obj)
                
    assert len(rounds_data) == 100, f"{m_name} has {len(rounds_data)} rounds, expected 100"
    
    # 1. Financial Audit
    initial_shares = sum(a['shares'] for a in rounds_data[0]['opening'].values())
    strict_shares_conserved = True
    
    ginis = []
    prices = []
    volumes = []
    
    for r in rounds_data:
        clearing = r['price']
        prices.append(clearing)
        volumes.append(r['volume'])
        
        # Check share conservation
        tot_shares = sum(a['shares'] for a in r['closing'].values())
        if tot_shares != initial_shares:
            strict_shares_conserved = False
            
        # Compute Gini of wealth across all 20 accounts
        wealths = [a['wealth'] for a in r['closing'].values()]
        ginis.append(compute_gini(wealths))
        
    # Micro Agent Performance
    r_final = rounds_data[-1]
    closing_accounts = r_final['closing']
    opening_accounts = rounds_data[0]['opening']
    
    agent_summaries = {}
    for aid, st in closing_accounts.items():
        init_st = opening_accounts[aid]
        init_wealth = init_st['cash'] + init_st['shares'] * 100.0
        fin_wealth = st['wealth']
        agent_summaries[aid] = {
            'role': 'maker' if aid == 'maker' else ('llm' if aid.startswith('llm') else aid.split('_')[0]),
            'init_cash': init_st['cash'],
            'init_shares': init_st['shares'],
            'init_wealth': init_wealth,
            'final_cash': st['cash'],
            'final_shares': st['shares'],
            'final_wealth': fin_wealth,
            'wealth_change': fin_wealth - init_wealth,
            'wealth_return_pct': (fin_wealth - init_wealth) / init_wealth * 100.0,
            'dividend_income': st['dividend_income'],
            'interest_income': st['interest_income'],
        }
        
    # Analyze LLM Actions from deliveries
    llm_actions = {f"llm_{i}": {'buy': 0, 'sell': 0, 'hold': 0, 'invalid': 0} for i in range(12)}
    for d in deliveries:
        resp = d.get('response', {})
        choices = resp.get('choices', [{}])
        if not choices:
            continue
        msg = choices[0].get('message', {})
        content = msg.get('content') or msg.get('reasoning_content')
        if content:
            try:
                parsed = json.loads(content)
                act = str(parsed.get('action', '')).lower()
                q = parsed.get('quantity', 0)
                # Find which agent from request messages
                req = d.get('request', {})
                user_msg = req.get('messages', [{}, {}])[1].get('content', '')
                if '"agent_id": "' in user_msg:
                    # extract agent_id
                    aid = user_msg.split('"agent_id": "')[1].split('"')[0]
                else:
                    # check own_executed_outcomes or persona
                    aid = None
                    for i in range(12):
                        cand = f"llm_{i}"
                        if f'"{cand}"' in user_msg or f'llm_{i}' in user_msg:
                            aid = cand
                            break
                if aid and aid in llm_actions:
                    if act in ('buy', 'sell', 'hold'):
                        if act != 'hold' and q == 0:
                            act = 'hold'
                        llm_actions[aid][act] += 1
                    else:
                        llm_actions[aid]['invalid'] += 1
            except Exception:
                pass
                
    # Market Metrics
    p_series = np.array(prices)
    v_series = np.array(volumes)
    returns = np.diff(np.log(p_series))
    sd_returns = float(np.std(returns) * 100.0) if len(returns) > 0 else 0.0
    mean_abs_gap = float(np.mean(np.abs(p_series - 100.0) / 100.0) * 100.0)
    
    # Max Drawdown
    peaks = np.maximum.accumulate(p_series)
    drawdowns = (peaks - p_series) / peaks
    max_dd = float(np.max(drawdowns) * 100.0)
    
    return {
        'name': m_name,
        'manifest': manifest,
        'prices': prices,
        'volumes': volumes,
        'ginis': ginis,
        'initial_shares': initial_shares,
        'shares_conserved': strict_shares_conserved,
        'fresh_responses': fresh_responses,
        'terminal_price': prices[-1],
        'peak_price': float(np.max(p_series)),
        'trough_price': float(np.min(p_series)),
        'total_volume': int(np.sum(v_series)),
        'sd_returns': sd_returns,
        'mean_abs_gap': mean_abs_gap,
        'max_dd': max_dd,
        'initial_gini': ginis[0],
        'terminal_gini': ginis[-1],
        'agent_summaries': agent_summaries,
        'llm_actions': llm_actions,
    }

def generate_plots(results):
    rounds = np.arange(1, 101)
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    for name, (label, color, style) in MARKETS.items():
        result = results[name]
        price_ax = axes[0, 0 if name.startswith("s42_") else 1]
        price_ax.plot(
            rounds, result['prices'], color=color, linestyle=style, lw=2,
            label=f"{label} (peak USD {result['peak_price']:.1f}, end USD {result['terminal_price']:.1f})",
        )
        axes[1, 0].plot(rounds, result['volumes'], label=label, color=color, linestyle=style)
        axes[1, 1].plot(rounds, result['ginis'], label=label, color=color, linestyle=style)

    for ax, seed in zip(axes[0], (42, 43)):
        ax.axhline(100.0, color='gray', linestyle=':', label='Fundamental ($100)')
        ax.set(title=f"Seed {seed}: Clearing Price", ylabel="Price ($)")
    axes[1, 0].set(title="Trading Volume", ylabel="Shares Traded")
    axes[1, 1].set(title="Wealth Gini Coefficient", ylabel="Gini Coefficient")
    for ax in axes.flat:
        ax.set_xlabel("Round")
        ax.legend(frameon=True)
        ax.grid(True, alpha=0.3)

    fig.tight_layout()
    plot_path = ROOT / "price_and_volume_comparison.png"
    fig.savefig(plot_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {plot_path}")

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    x = np.arange(12)
    width = 0.35
    for ax, seed in zip(axes, (42, 43)):
        names = [name for name in MARKETS if name.startswith(f"s{seed}_")]
        for index, name in enumerate(names):
            label, color, _ = MARKETS[name]
            agents = results[name]['agent_summaries']
            returns = [agents[f'llm_{i}']['wealth_return_pct'] for i in range(12)]
            offset = width * (index - (len(names) - 1) / 2)
            ax.bar(x + offset, returns, width, label=label, color=color, alpha=0.85)
        ax.axhline(0.0, color='black', lw=0.8)
        ax.set_xticks(x, [f"LLM {i}" for i in range(12)], rotation=45, ha='right')
        ax.set(title=f"Seed {seed}: Individual LLM Trader Returns", ylabel="Total Wealth Return (%)")
        ax.legend(frameon=True)
        ax.grid(True, alpha=0.3)

    fig.tight_layout()
    plot_path = ROOT / "agent_wealth_returns.png"
    fig.savefig(plot_path, dpi=300)
    plt.close(fig)
    print(f"Saved: {plot_path}")


def main():
    results = {}
    for name in MARKETS:
        print(f"Analyzing {name}...")
        results[name] = analyze_market(name)

    print("\nGenerating comparative figures...")
    generate_plots(results)

    fresh_responses = sum(result['fresh_responses'] for result in results.values())
    cleared_rounds = sum(len(result['prices']) for result in results.values())
    shares_conserved = all(result['shares_conserved'] for result in results.values())

    report_path = ROOT / "ANALYSIS_REPORT.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# 100-Round 12-LLM Campaign Analysis\n\n")
        f.write("**Date:** 2026-11-10\n")
        f.write("**Model:** DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash`)\n")
        f.write("**Environment:** Goedel Machines Inference Student Pass (110 RPM, 4 concurrent workers)\n")
        f.write(f"**Scope:** {len(results)} completed markets, {cleared_rounds} cleared rounds, "
                f"and {fresh_responses:,} fresh model responses.\n\n")
        f.write("The seed-42 equal-wealth path was excluded because it contains replayed decisions. "
                "The fresh replacement stopped early and is outside this completed-market comparison.\n\n")

        f.write("## 1. Verification\n\n")
        f.write(f"- **Share conservation at each close:** {'Passed' if shares_conserved else 'Failed'} "
                f"across {cleared_rounds} rounds.\n\n")

        f.write("## 2. Market-Level Results\n\n")
        f.write("| Market | Endowment | Peak Price | Trough Price | Final Price | Total Vol | Return SD | Mean Gap | Max DD | Init Gini | Final Gini |\n")
        f.write("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |\n")
        for name, result in results.items():
            wealth = result['manifest']['config']['wealth']
            f.write(f"| **{name}** | {wealth} | ${result['peak_price']:.2f} | ${result['trough_price']:.2f} | "
                    f"${result['terminal_price']:.2f} | {result['total_volume']} sh | {result['sd_returns']:.3f}% | "
                    f"{result['mean_abs_gap']:.2f}% | {result['max_dd']:.2f}% | "
                    f"{result['initial_gini']:.3f} | {result['terminal_gini']:.3f} |\n")
        f.write("\n## 3. Interpretation\n\n")
        equal = results['s43_equal']
        heterogeneous = results['s43_heterogeneous']
        f.write(f"In seed 43, the equal and heterogeneous markets peaked at "
                f"${equal['peak_price']:.2f} and ${heterogeneous['peak_price']:.2f}, respectively. "
                "This is a descriptive comparison for one seed. "
                "The seed-42 heterogeneous path is reported on its own.\n\n")

        f.write("## 4. Figures and Run Summary\n\n")
        f.write("- [Price and volume panel](price_and_volume_comparison.png)\n")
        f.write("- [LLM wealth returns](agent_wealth_returns.png)\n")
        f.write("- [Original campaign summary](summary.json)\n")

    print(f"Saved: {report_path}")


if __name__ == "__main__":
    main()
