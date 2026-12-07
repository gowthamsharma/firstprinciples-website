---
title: Machine learning in portfolio construction: active weights, learned covariances and market regimes
slug: learning-2026-12-07
order: 20261207
date: 2026-12-07
summary: Three new papers put machine learning inside the portfolio process rather than in a return forecast. A reinforcement-learning agent that learns only tilts from a benchmark beats a mean-variance optimiser on information ratio; a covariance network trained under a long-only rule learns less than one trained without it; and regime labels anchored to known historical months make a regime-based allocation steadier.
updated: 2026-12-07
---
**The trend this week.** Most machine-learning research in finance tries to forecast returns. Three papers from the last fortnight take a different route: they keep a familiar portfolio framework (an active manager's benchmark, a minimum-variance optimiser, a regime-based asset allocation) and ask where a learning model fits inside it, and how it should be trained. All three find that the way the problem is framed for the model matters as much as the model itself: what it is asked to choose, which constraints it sees while it learns, and whether its labels keep their meaning when it is re-estimated.

## 1. Teaching a reinforcement-learning agent to tilt, not to build, a portfolio

*Rosaler, Kimura, Chen, Feng and Mbanga (BlackRock, New York), "Reinforcement Learning of Active Weights for Portfolio Optimization", arXiv working paper, December 2026.* [Read the paper](https://arxiv.org/abs/2612.04137)

**The question.** Reinforcement-learning (RL) agents for portfolios are usually asked to choose every portfolio weight and are judged on the Sharpe ratio. Most professional mandates, however, are judged against a benchmark. Does an agent do better if it only learns active weights (tilts away from the benchmark) and is rewarded on the information ratio, \( IR = \bar{R}_A / \sigma_A \), active return divided by tracking error?

**What they find.** The authors train a proximal policy optimisation agent on the 11 US sector ETFs, with 67 inputs built from momentum, volatility, size and beta, a reward based on a step-by-step version of the information ratio (their "differential information ratio") and a 2 basis point trading cost. Turnover is capped at 5% of the portfolio per monthly rebalance. They compare it with a mean-variance optimiser that maximises the same information ratio over the same tilts. Over the out-of-sample period from July 2018 to September 2026, against the cap-weighted sector benchmark it was trained on, the agent earns an active return of 2.02% a year with 2.91% tracking error, an information ratio of 0.692 net of costs; the optimiser earns 0.30% and an information ratio of 0.204. Against SPY itself the figures are 0.587 and 0.078, and against an equal-weighted sector benchmark 0.686 for the agent and minus 0.098 for the optimiser. The agent beat the cap-weighted benchmark in 59% of months, with an average monthly active return of 0.16 percentage points. Short-term and long-term momentum were the inputs that mattered most, and technology and energy contributed most of the active return.

[[fig:learn_20261207_a|Annualised information ratio net of costs, July 2018 to September 2026, with a 5% turnover cap per monthly rebalance (the paper's Table 2, Panels A to C). The mean-variance optimiser maximises the same information ratio over the same active weights.]]

**Why it matters for the CFA Program.** Active return, tracking error and the information ratio are core Level II and Level III portfolio management ideas, and reinforcement learning appears among the machine-learning methods in Level II quantitative methods. The paper is a clear example of the principle that the objective you optimise should match the measure on which you will be judged.

**Read with care.** This is a proof of concept on 11 assets and one test period of about eight years, which is short for judging an information ratio of 0.6 to 0.7; the paper reports no standard errors or significance tests for the gap. Prices for the two youngest sector funds are backfilled before their launch dates, and the final portfolio averages three training seeds. The benchmark used in training is a regression-based proxy for SPY's sector weights, not the official index weights. The authors work at BlackRock and state that the views are their own.

## 2. Should a covariance model learn under the constraints it will face?

*Abou Hamad, Delacour, Gourgues-Nassans, Handouka, Pena and Bongiorno (Université Paris-Saclay, CentraleSupélec), "Does End-to-End Portfolio Optimization Always Need Constrained Decision-Focused Learning?", arXiv working paper, December 2026.* [Read the paper](https://arxiv.org/abs/2612.02021)

**The question.** "End-to-end" learning trains a covariance model directly on the realised risk of the portfolio it produces. A long-only investor might expect to do best by putting the long-only optimiser inside the training loop. Does that help, or does forbidding short sales starve the model of information?

**What they find.** The authors train the same covariance network three ways (without constraints, long-only, and long-only followed by ten epochs with up to 5% short exposure) on the 1,000 largest US stocks and test minimum-variance portfolios over 1,322 five-day windows from 2000 to 2025. A long-only minimum-variance portfolio holds only a few of the stocks, so most covariance entries receive no learning signal. For long-only portfolios, training without constraints does as well as training long-only: realised volatility of 10.45% against 10.50%, a difference in variance of minus 0.90% whose 95% confidence interval includes zero. For long-short portfolios, the long-only-trained network is clearly worse: volatility rises from 8.16% to 9.31%, about 30% more variance, and it trails in 24 of the 26 test years. Allowing 5% short exposure for ten more epochs removes about half of that gap. All three networks beat linear (Ledoit–Wolf) shrinkage, which has about 21% more variance for long-only portfolios.

[[fig:learn_20261207_b|Annualised realised volatility of minimum-variance portfolios, 1,322 five-day windows from 2000 to 2025, by training rule and by the constraint applied when the portfolio is formed (the paper's Table 1).]]

**Why it matters for the CFA Program.** Minimum-variance portfolios, covariance estimation and the effect of short-sale constraints on the efficient frontier are Level I portfolio management topics, and estimation error in asset allocation returns at Level III. The paper shows that a constraint can be right for the portfolio and still wrong for the estimation step that feeds it.

**Read with care.** The test measures risk only, not return, and no trading costs are deducted. Each network is trained with a single seed, and the confidence intervals are conditional on the fitted models. The evidence covers US stocks and minimum-variance portfolios; other objectives or tighter constraints may behave differently. The work was supported by computing resources from CentraleSupélec and the École Normale Supérieure Paris-Saclay.

## 3. Market regimes that keep their meaning when the model is refitted

*Allain and Kogelbauer (ETH Zürich; King Abdullah University of Science and Technology), "Anchored Identification of Market Regimes for Dynamic Asset Allocation", arXiv working paper, November 2026.* [Read the paper](https://arxiv.org/abs/2611.41189)

**The question.** Regime models (mixtures and hidden Markov models) can sort months into states such as crisis or expansion, but each time the model is re-estimated the states can swap labels or drift in meaning. Can a little supervision keep "crisis" meaning crisis, and does that improve the allocation built on it?

**What they find.** The authors guide the model with economic templates (the expected direction of each indicator in each regime) and fourteen historical months chosen as clear examples of crisis, inflation, expansion or fragile markets. They use twelve monthly macro-financial indicators from 1971 onwards, refit every model as data arrive, use only filtered probabilities known at the time, and charge 5 basis points of trading cost. From January 1990 to April 2026, a three-asset rule (equities in expansion, commodities in inflation, Treasuries otherwise) on the anchored Student-t hidden Markov model has a sample Sharpe ratio of 1.19, against 0.98 and 0.83 with two standard ways of matching labels. It compounded at 9.16% a year with a maximum drawdown of 17.08%, against 7.01% and 33.15% for equal weights in the same three assets; buy-and-hold US equities earned more, 11.07% a year, with a 50.95% drawdown. With seven assets and regime portfolios fixed from pre-1990 data, the low-growth setting cut the drawdown to 7.26% while compounding at 5.94%, close to the 6.01% of equal weights.

[[fig:learn_20261207_c|Compound annual growth and maximum drawdown of fixed seven-asset regime portfolios and passive benchmarks, January 1990 to April 2026, net of costs (the paper's Table 3). The growth setting controls how much each regime portfolio favours expected growth over the Sharpe ratio.]]

**Why it matters for the CFA Program.** Tactical asset allocation, regime-dependent capital market expectations and drawdown as a risk measure are Level III asset allocation topics, and business-cycle phases are a Level I economics topic. The paper shows a concrete way to tie a statistical model's states to economic meaning, which is what an investment committee needs before it acts on them.

**Read with care.** The fourteen anchor months were chosen with hindsight, and the CPI series uses revised data rather than what investors saw at the time, so the backtest is not fully real-time. All results are sample Sharpe ratios from one US-centred history, cash earns zero, and the dollar exposure ignores carry and funding costs. Only the low-growth seven-asset portfolios beat the equal-weight benchmark's Sharpe ratio, and the regime strategies earn less than equities over the full period. The paper does not report funding or conflicts of interest.

## The thread that connects them

In each paper the learning model is not asked to find returns on its own: it sits inside a portfolio framework that a CFA candidate would recognise, and most of the gain comes from framing its task well. Rosaler and colleagues ask their agent only for tilts and reward it on the measure the manager is judged by; Abou Hamad and colleagues show that training under the final constraint can hide the information the model needs; and Allain and Kogelbauer pin a model's states to economic meaning so that an allocation rule can trust them. The common caveat is the evidence base: one market, one test period and few assets in two of the three studies, so the results are best read as careful demonstrations rather than settled facts.

These summaries are our own reading of the papers, and the charts plot numbers the papers report. Each paper remains the work and copyright of its authors; follow the links for the full text.
