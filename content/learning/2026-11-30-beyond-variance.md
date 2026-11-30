---
title: Beyond variance: downside risk, tail losses and noisy higher moments
slug: learning-2026-11-30
order: 20261130
date: 2026-11-30
summary: Three new papers test what happens when portfolios are built to control losses rather than variance. Minimising tail loss in ETF portfolios cuts drawdowns until trading costs bite; swapping volatility for downside volatility barely changes Sharpe ratios; and fourth-moment risk can only be managed once its estimates are cleaned.
updated: 2026-11-30
---
**The trend this week.** Variance treats a gain and a loss of the same size as equally bad, yet investors and boards care far more about the losses. Three papers from the second half of November ask what changes when a portfolio is built around downside risk instead: conditional value at risk (the average loss in the worst days), semivolatility (volatility of returns below a threshold) and kurtosis (how fat the tails are). Their answers are more sober than the usual case for downside measures: the gains are real in places, but they depend on trading costs, conventions and estimation noise.

## 1. Tail-risk optimisation in equity–bond ETFs: lower losses, until costs arrive

*Afroz, Shirvani, Appiah, Rachev and Fabozzi (Texas Tech University, Kean University and Johns Hopkins University), "Revisiting Equity–Bond Diversification under Tail Risk and Structural Market Change: Evidence from Global ETFs and Model-Implied Option Prices", arXiv working paper, November 2026.* [Read the paper](https://arxiv.org/abs/2611.21897)

**The question.** After a period that included the pandemic crash, high inflation and rapid rate rises, do portfolios built to minimise variance or tail loss still protect investors who hold balanced and multi-asset ETFs?

**What they find.** The authors use thirty equity–bond and multi-asset ETFs listed in the United States, Canada and Australia, with daily US-dollar returns from 2020 to 2024. Each day they estimate weights on the previous 504 trading days and compare minimum-variance and minimum-CVaR portfolios, long-only and long–short, with an equally weighted portfolio over 754 out-of-sample days from January 2022 to December 2024. Before costs, every optimised portfolio has a smaller fall than equal weighting: the long–short minimum-variance portfolio's maximum drawdown is 9.1% against 20.0%, and its 99% daily CVaR is 0.83% against 1.95%. Yet equal weighting has the best Sharpe, Sortino and Rachev ratios, all of which are negative or below one in this difficult period. The long–short portfolios also run gross exposure of four to five times capital and daily turnover of up to 21.7%, against 0.17% for equal weighting. At 20 basis points per trade, the long–short CVaR portfolios' drawdowns jump to 31.5% and 48.8%, while the long-only portfolios (18.1% to 20.3%) end close to equal weighting (20.1%) and only the long–short minimum-variance portfolio (14.0%) stays well below it.

[[fig:learn_20261130_a|Maximum drawdown of the seven portfolios, January 2022 to December 2024, with no trading cost and with 20 basis points per trade (the paper's Table 6). The long–short tail-risk portfolios lose their advantage once costs are charged.]]

**Why it matters for the CFA Program.** Value at risk, conditional value at risk and drawdown are Level I and Level II portfolio and risk management topics; the choice of risk objective in asset allocation and the cost of rebalancing are Level III portfolio construction topics. The paper is a clear case of a risk measure that improves on paper but is undone by implementation.

**Read with care.** The test covers only three years, with negative excess returns for every strategy, so rankings by Sharpe ratio are unusual (a larger denominator can make a negative ratio look better). Short-borrowing and financing costs are not modelled, which would weigh further on the long–short portfolios. The weights are held fixed in the cost scenarios rather than re-optimised with costs in mind.

## 2. Semivolatility instead of volatility: the threshold matters more than the measure

*Cesarone, Corradini and Giunta (Roma Tre University), "Semivariance and Semivolatility in Portfolio Selection: A Unified Framework for Downside-Risk Portfolio Models", arXiv working paper, November 2026.* [Read the paper](https://arxiv.org/abs/2611.32638)

**The question.** Downside-risk portfolios are often presented as simple variations of their variance-based versions. Does replacing volatility with semivolatility in minimum-risk, maximum Sharpe (Sortino), risk-parity and most-diversified portfolios actually change the result?

**What they find.** The paper first sets out when each downside-risk problem is well posed: risk contributions add up only when the risk measure scales one for one with the weights, which semivolatility does and semivariance does not. It then backtests seventeen long-only strategies on the stocks of the Dow Jones Industrial Average (from about 2010) and the Nasdaq-100 (from about 2014) to October 2026, with 50 basis points of trading cost and monthly rebalancing. Swapping volatility for below-mean semivolatility produces no statistically significant change in the Sharpe ratio in any family on either index; in risk parity the two are equivalent within the costs of trading. The choice of threshold has the larger effect: using the market index's return as the threshold lowers the risk-parity Sharpe ratio on the Dow Jones by 0.148, the only difference that survives the statistical adjustment. Equal weighting ranks first on the Nasdaq-100 (Sharpe ratio 1.156).

[[fig:learn_20261130_b|Out-of-sample Sharpe ratios on Dow Jones stocks for the variance-based and the semivolatility (below-mean) version of each portfolio family, net of 50 basis points of trading cost (the paper's Table 4). The pairs are close; none of the differences is statistically significant.]]

**Why it matters for the CFA Program.** Semivariance and downside deviation appear at Level I, the Sortino ratio in performance evaluation, and risk parity and risk budgeting at Level III. The paper shows candidates why the target or threshold in a downside measure must always be stated.

**Read with care.** The stock universes are today's index members traced back in time, so survivorship and look-ahead bias favour every strategy over the index; the authors compare strategies with each other rather than with the index for that reason. The equivalence test was chosen after the analysis, and the authors call it exploratory. The authors state no funding and no competing interests.

## 3. Fat tails need clean estimates: shrinking the cokurtosis tensor

*Ruelloux, Bongiorno and Challet (Université Paris-Saclay, CentraleSupélec; Ruelloux is also with Barclays Bank Ireland), "Nonlinear Shrinkage for Higher Moments Estimation in Large Portfolios", arXiv working paper, November 2026.* [Read the paper](https://arxiv.org/abs/2611.27274)

**The question.** Portfolio kurtosis depends on the cokurtosis of every group of four assets, a huge object that is very noisy to estimate. Can it be filtered well enough to be useful, in the way that covariance matrices are cleaned?

**What they find.** The authors extend covariance cleaning to fourth-moment tensors and calibrate the filter on past pairs of estimation and test windows (they call it the higher-order average oracle). On random sets of Russell 1000 constituents, with investment dates from January 2010 to August 2025, the raw sample cokurtosis is worse than simply forecasting zero for every portfolio size: for 50 stocks and 100-day windows its relative error is 3.048, against 1.685 for a cross-validated filter and 0.783 for the oracle filter. The gains carry through to portfolios: the oracle filter halves the error in forecasting portfolio volatility (0.101 against 0.202) and cuts the error in portfolio kurtosis by 56%. Longer 500-day windows make sample estimates worse, as they pick up episodes such as March 2020, while the filtered estimates stay stable. Portfolios that penalise both variance and the fourth moment achieve lower realised volatility and kurtosis with the filtered estimates.

[[fig:learn_20261130_c|Relative out-of-sample error for 50 stocks with 100-day estimation windows (the paper's Table 1). A value of one equals the error of forecasting zero; the raw sample cokurtosis is three times worse than that.]]

**Why it matters for the CFA Program.** Skewness, kurtosis and the limits of sample statistics are Level I quantitative methods topics; estimation error and its effect on optimised portfolios are Level III portfolio construction topics. The paper explains in practical terms why "add a kurtosis term" is not a free improvement.

**Read with care.** The tests use random sets of up to 50 stocks rather than investable funds, and the allocation test allows short sales and ignores expected returns and costs. The filter cannot handle skewness (odd moments), and filtering covariance and cokurtosis separately does not guarantee they describe one consistent distribution. One author is also affiliated with Barclays Bank Ireland and acknowledges funding from ANRT under an industrial doctorate (CIFRE) contract.

## The thread that connects them

Each paper replaces variance with a measure closer to what investors fear, and each finds that the measure alone is not the gain. Tail-loss optimisation helps only if its turnover can be paid for; downside volatility adds little unless the threshold is chosen with care; and fourth-moment risk can be managed only after the estimates are cleaned. For a candidate the lesson is that a risk objective comes with three questions: what it costs to trade, what threshold it uses, and how noisy its inputs are.

These summaries are our own reading of the papers, and the charts plot numbers the papers report. Each paper remains the work and copyright of its authors; follow the links for the full text.
