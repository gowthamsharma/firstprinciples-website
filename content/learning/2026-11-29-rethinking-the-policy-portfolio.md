---
title: Rethinking the policy portfolio: total portfolio approach, gold and crowded trades
slug: learning-2026-11-29
order: 20261129
date: 2026-11-29
summary: Three recent papers question the fixed-weight policy portfolio. One reduces the debate between the total portfolio approach and strategic asset allocation to a single tracking-error setting; one shows that simple, rules-based changes to stock, bond and gold weights beat fixed mixes; one adds a penalty for trades that every model is making at once.
updated: 2026-11-29
---
**The trend this week.** For decades the standard way to run a fund was a fixed policy portfolio, such as 60% equities and 40% bonds, rebalanced back to its weights and judged against a benchmark built from them. Large asset owners are now asking whether that structure costs more than it protects. Three papers from this year look at the question from three sides: governance, allocation rules and crowding.

## 1. The total portfolio approach is a tracking-error decision

*Alankar, Maymin, Maymin, Scholes and Zhang (Janus Henderson Investors), "Dynamic Tracking Error and the Total Portfolio Approach", arXiv working paper, 2026.* [Read the paper](https://arxiv.org/abs/2603.03213)

**The question.** The total portfolio approach (one fund-wide objective, no fixed asset-class weights) and strategic asset allocation (a policy portfolio with ranges around it) are usually presented as rival philosophies. The authors ask what actually separates them.

**What they find.** In their framing the two differ in one governance setting: how far the fund may drift from the policy portfolio, its tracking-error limit. Using US equity and bond data from 2000 to 2026, with simulations from 2004 to 2026, Sharpe ratios are statistically indistinguishable across the whole range of limits, while the variability of realised tracking error differs roughly twelvefold. The cost of a tight limit is highest in crises, exactly when expected returns are highest and boards feel most pressure to cut risk. They propose letting the tracking-error budget itself move over time. The clearest test holds four policies to roughly the same one-year drawdown the board of a 70/30 fund has already accepted, about 38%. A rule that cuts equity only as the fund nears a floor below its one-year high, with no forecast, compounds at 10.48% a year against 8.89% for the passive benchmark; a typical board reaction, forcing the fund to 30/70 after a 20% loss, compounds at only 5.59% because it locks in the loss and misses the recovery.

[[fig:learn_tpa|Compound annual return of four policies in the paper's drawdown-budget test (its Exhibit 12). The forced seller has the smallest drawdown but the lowest return, because it de-risks at the trough and never re-risks.]]

**Why it matters for the CFA Program.** This is the Level III asset allocation and governance material seen from the board's chair: the policy portfolio, rebalancing ranges and risk budgets are governance choices, not just optimisation outputs. It also links to the Level I idea of tracking error as active risk.

**Read with care.** The results use US stocks and bonds only, and the authors work at an asset manager. "Indistinguishable Sharpe ratios" means the differences are not statistically significant, not that the strategies are identical.

## 2. Simple dynamic rules beat fixed stock, bond and gold weights

*Devanathan, Tzikas and Boyd (Stanford University), "Simple Dynamic Stock/Bond/Gold Portfolios", arXiv working paper, September 2026.* [Read the paper](https://arxiv.org/abs/2609.07946)

**The question.** How much better than a fixed 60/40 stock-bond mix, or a fixed 50/30/20 stock-bond-gold mix, can an investor do with public data and standard methods?

**What they find.** From 2006 to 2026, after a conservative allowance for trading costs, simply scaling exposure to hold volatility steady improves risk-adjusted returns and drawdowns. Portfolios chosen by convex optimisation, one using a trailing-average return forecast and one using a regression on public economic data, improve returns and risk-adjusted returns further, and beat seven standard risk-based allocation methods. The best version reaches a Sharpe ratio of 1.08, nearly twice the 0.56 of the fixed 60/40 portfolio, and cuts the maximum drawdown from 33.7% to 18.1%. The code to reproduce every result is published.

[[fig:learn_gold|Sharpe ratio and maximum drawdown of the six portfolios from 2006 to 2026, net of trading costs (the paper's Table 1). Grey: fixed weights; blue: volatility control; teal: optimised.]]

**Why it matters for the CFA Program.** Mean-variance optimisation, risk-based allocation (such as risk parity) and the role of real assets all appear at Level III. The paper is a clean, reproducible example of how much (or how little) the forecast adds once volatility is controlled.

**Read with care.** Twenty years includes two exceptional periods for gold. Backtests of allocation rules always face the risk that the rules were chosen with hindsight; the open code lets you test that yourself. The optimised portfolios also trade far more: annual turnover near 280%, against about 4% for the fixed mixes.

## 3. Penalise the trade everyone is making

*Benhamou, Ohana, Guez, Setrouk, Saadi and Jacquot, "Penalize the Common Trade: A Collision-Aware Layer for Learned Portfolios", arXiv working paper, November 2026.* [Read the paper](https://arxiv.org/abs/2611.03453)

**The question.** If many funds use similar machine-learning signals, they may pile into the same positions. The authors call this a signal collision and ask how one portfolio can protect itself.

**What they find.** They model crowding as an externality: each allocator takes on more common exposure than is good for the group. Their practical fix subtracts a penalty for loading on the recent common direction of returns, found from the leading principal component, before the portfolio is formed. On ten liquid cross-asset exchange-traded funds over 760 weeks (2012 to 2026), with 10 basis points of trading cost, the layer cut maximum drawdown from 23.6% to 14.1% and volatility from 12.6% to 10.7%, with a roughly unchanged Sharpe ratio (0.667 against 0.664). The annual return fell from 9.18% to 7.98%: the layer buys a shallower fall, not a higher return.

[[fig:learn_crowd|Maximum drawdown and Sharpe ratio as the penalty on the common trade is strengthened, from the paper's sensitivity table. The authors' chosen setting, 0.75, gives the shallowest drawdown; stronger penalties cost return without further protection.]]

**Why it matters for the CFA Program.** Crowding and liquidity risk appear in Level III portfolio construction and risk management; principal components appear in Level II quantitative methods.

**Read with care.** Part of the gain is simply lower risk: a momentum portfolio scaled to the same volatility already cuts the drawdown to 19.9%. The authors report that the confidence interval for the drawdown improvement includes zero, and that linking the common direction to AI-driven crowding would need holdings and flow data.

## The thread that connects them

All three treat the fixed policy portfolio as one choice among many rather than the default. The governance paper says the real decision is how much drift to allow; the allocation paper shows that simple, transparent rules can use that freedom well; the crowding paper warns that when everyone uses the same freedom in the same way, the risk comes back. For a Level III candidate the practical lesson is to read "strategic asset allocation" as a set of governance settings, each with a cost.

These summaries are our own reading of the papers, and the charts plot numbers the papers report. Each paper remains the work and copyright of its authors; follow the links for the full text.
