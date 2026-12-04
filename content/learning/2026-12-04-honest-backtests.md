---
title: Honest backtests: construction choices, technical indicators and news sentiment
slug: learning-2026-12-04
order: 20261204
date: 2026-12-04
summary: Three new papers ask how much of a return signal survives honest testing. Factor premiums shrink by half once estimation error is removed and turn negative after trading costs; technical indicators add nothing to raw price charts; and headline sentiment adds nothing to next-day forecasts once look-ahead is ruled out.
updated: 2026-12-04
---
**The trend this week.** Every backtest is a set of choices: which stocks, which weights, how old the data may be, which benchmark to beat and which costs to charge. Three papers from the last fortnight take one popular kind of return signal each (equity factors, technical indicators and news sentiment) and test it as strictly as their data allow. All three find that a large part of the apparent edge comes from the way the test is built rather than from the signal, and that what remains is smaller, and more fragile once trading costs are charged, than the headline numbers in earlier studies suggest.

## 1. The construction premium: how portfolio-sort choices inflate factor alphas

*Scheuch and Voigt (Humboldt University of Berlin; University of Copenhagen and the Danish Finance Institute), "The Construction Premium", arXiv working paper, December 2026.* [Read the paper](https://arxiv.org/abs/2612.01559)

**The question.** A value or momentum factor can be built in thousands of ways: with or without microcaps, equal or value weights, NYSE or all-exchange breakpoints, monthly or annual rebalancing, a one-month or six-month data lag. How much of a factor's alpha belongs to the characteristic itself, and how much to these construction choices?

**What they find.** The authors build every one of 23,040 specifications for each of 170 US stock characteristics, almost four million factors from 1960 to 2025, and separate the characteristic's alpha from the premium earned by each construction choice with a Bayesian hierarchical model. Construction matters about as much as the characteristic: for 64% of characteristics the gap between the best and the worst specification is larger than the characteristic's own alpha. Most of the spread across specifications is estimation error, and the factors built as in the original studies have an average estimated CAPM alpha of 5.8% a year against a corrected alpha of 2.9%, so about half of their published alpha is attributed to noise. After the correction, 60% of characteristics still earn a significantly positive alpha. The construction premium is predictable out of sample (1994 to 2025): factors with the most favourable choices beat those with the least favourable by 3.5% a year in CAPM alpha, with a Sharpe ratio of 1.56. But those factors hold more microcaps (26% of weight against 4%) and trade about twice as much, and after paying the quoted half-spread they earn 1.6% a year less. The premium was 6.3% a year in 1994 to 2003 and only 1.6% in 2014 to 2025.

[[fig:learn_20261204_a|CAPM alpha of the best minus the worst construction choices, before and after trading costs at the quoted half-spread, January 1994 to December 2025 (the paper's Table 4). Only the timing choices for slow-changing characteristics keep a positive premium after costs.]]

**Why it matters for the CFA Program.** Factor-based portfolio construction and multifactor models are Level II portfolio management topics, and backtesting pitfalls such as data snooping sit alongside them; sampling biases and multiple testing appear in Level I quantitative methods, and trading costs and implementation in Level III portfolio management. The paper gives candidates a concrete reason to ask how any published factor was built before trusting its alpha.

**Read with care.** The evidence covers US stocks only. Costs are measured at the quoted half-spread, without price impact or short-borrowing fees, so real-world costs for microcap-heavy factors are likely higher. Every factor is rescaled to 10% residual volatility, so the alphas are comparable across factors but are not the returns of an unlevered portfolio. The factors come from the Tidy Finance Factor Library, which both authors helped to build; Voigt acknowledges funding from the Danish Finance Institute.

## 2. Do technical indicators add anything to the price chart itself?

*Liu and Zheng (Xi'an University of Finance and Economics; Xi'an Polytechnic University), "Do Candlestick Charts Suffice? The Incremental Economic Value of Technical Indicators in Stock Return Prediction", arXiv working paper, November 2026.* [Read the paper](https://arxiv.org/abs/2611.30584)

**The question.** Machine-learning models can now read raw price charts (open, high, low and close, or OHLC). Once a model sees those prices, do trading volume and hand-built trend, momentum and volatility indicators still add value?

**What they find.** The authors train image-based and numerical models on about 3.36 million 20-day windows from 1,707 Chinese A-share stocks, with 2013 to 2018 for training, 2019 to 2020 for validation and 2021 to 2025 as the test period, and sort stocks weekly into ten portfolios by the predicted chance of a rise over the next five days. Each input works on its own: the high-minus-low portfolio earns 38% a year before costs from prices alone, and 17% to 27% from volume or a single indicator group. Adding the indicators to the price chart does not help: the combinations earn between 32% and 39% a year, and none raises the return or the factor-adjusted alpha significantly under any of the four model types; adding trend or momentum lowers the return slightly. The only significant gains, two higher Sharpe ratios in one model, are traced to volume rather than to the indicators. The edge is costly to capture, because the portfolios turn over more than six times their value each month. At a one-way cost of 10 basis points the high-minus-low return falls from 38% to 18% a year, at 15 basis points to 8% (no longer significant), and it breaks even at about 19 basis points.

[[fig:learn_20261204_b|Annualised high-minus-low return of the convolutional network's decile portfolios, January 2021 to December 2025, before costs (the paper's Table 3). Inputs on their own are shown in grey; prices combined with other inputs in blue.]]

**Why it matters for the CFA Program.** Market efficiency and return anomalies are Level I equity topics, and machine learning, including out-of-sample testing and overfitting, is a Level II quantitative methods topic. The paper shows how to test whether an extra input adds value rather than only whether a model works.

**Read with care.** The sample is one market (Chinese main-board stocks) and one horizon (five days). The returns are gross unless stated, the short leg is hard to implement in China, and the authors' cost model excludes borrowing fees and market impact; they present the long-only results as the more realistic benchmark (31% a year gross, 21% at 10 basis points). The findings apply to the seven indicators and parameters chosen, not to technical analysis as a whole. The authors declare no competing interests.

## 3. News sentiment under a strict out-of-sample test

*Mandal (Northeastern University, Toronto), "Does News Sentiment Add to Return Forecasts? A Leakage-Controlled Walk-Forward Evaluation with Market-Aligned Labels", arXiv working paper, November 2026.* [Read the paper](https://arxiv.org/abs/2611.40394)

**The question.** Many studies report that news sentiment improves return forecasts. Does the gain survive once every source of look-ahead is removed: sentiment that uses future news, thresholds fitted on the whole sample, price-level targets and weak benchmarks?

**What they find.** Using 4,843 headlines for NVIDIA and JPMorgan Chase, the author builds a sentiment score that only uses news already published (with a one-day lag), fits every setting on training data only, and tests 476 out-of-sample next-day return forecasts (238 trading days per stock) in 2019 and 2020. No model beats a forecast of zero return with statistical confidence on the pooled sample, and adding sentiment changes the forecast error by less than 0.6% in either direction (every p-value above 0.6). The only significant gain, for NVIDIA with simple linear models, comes from the March 2020 crash. The classification test shows how a headline metric can mislead: a rule that always predicts "neutral" is right on 74.4% of days, but its balanced accuracy is 33.3%, no better than chance across three classes; logistic regression with sentiment reaches only 37.2%.

[[fig:learn_20261204_c|Accuracy and balanced accuracy on the three-class market-impact label, NVIDIA and JPMorgan pooled, test windows in 2019 and 2020 (the paper's Table 5). A high accuracy can come from always predicting the most common class.]]

**Why it matters for the CFA Program.** Sentiment analysis of text, confusion matrices, accuracy, precision and F1 scores are Level II quantitative methods topics on big data projects, and look-ahead bias is a Level I quantitative methods topic. The paper is a compact worked example of why a model's accuracy must be compared with a naive benchmark.

**Read with care.** This is a small study: two large US stocks, two six-month test windows and a simple lexicon score (VADER) on headlines only. The test period is dominated by the 2020 pandemic shock, and the author notes that richer language models or full articles may behave differently. The NVIDIA-only result is not corrected for multiple testing, and the trading test ignores borrowing costs, slippage and position sizing. The paper received no external funding, and its code and data are public.

## The thread that connects them

Each paper strips away one way in which a backtest flatters a signal. Scheuch and Voigt show that construction choices and estimation error can account for about half of a published factor's alpha, Liu and Zheng that a richer input set is not the same as more information, and Mandal that a careful timeline and a naive benchmark can leave a popular signal with nothing to add. In all three, trading costs then take much of what is left. For a candidate the lesson is a checklist for any backtest: how was the portfolio built, what was the model compared with, could any input have seen the future, and what does it cost to trade?

These summaries are our own reading of the papers, and the charts plot numbers the papers report. Each paper remains the work and copyright of its authors; follow the links for the full text.
