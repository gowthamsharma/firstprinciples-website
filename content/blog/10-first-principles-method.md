---
title: Why first principles beats memorising for the CFA exams
slug: blog-first-principles-method
order: 10
summary: Memorised formulas fade between levels and fail under a twist in the question. Ideas rebuilt from their foundations last, and they let you answer questions you have never seen.
figure: forgetting
caption: An illustration, not data: memorised facts must be re-learned before each level; understood ideas carry forward.
tags: first principles learning, how to understand finance, memorising vs understanding, CFA study method, learning finance intuitively
group: Strategy: how to tackle the exams
updated: 2027-01-01
---
The CFA Program is long: three levels over two to four years, with the same ideas returning at every level in harder forms. That changes what "studying efficiently" means.


[[figure]]

## The problem with memorising

A memorised fact is fast to learn and fast to forget. It also breaks when the exam asks it from an unusual angle: a vignette that inverts the usual setup, or a constructed-response question that asks you to *justify*. Level II and Level III are built from exactly those questions.

## What first principles means in practice

1. **Find the bedrock.** For bond pricing: money later is worth less than money now. For accounting: every transaction affects at least two accounts, so the balance sheet always balances.
2. **Rebuild the idea step by step**, drawing each step. If a step does not follow from the last, you have found the gap in your understanding.
3. **Write the formula last.** By then it is a summary of what you already see, so you can rebuild it in the exam if memory fails.
4. **Predict before you check.** Before working a practice question, guess the direction of the answer: does the price rise or fall? Is this a DTA or a DTL? Being wrong in a prediction teaches more than being right in a calculation.

## An example

Why does LIFO lower profit when prices rise? Not "because LIFO is conservative". When prices rise, the newest units cost the most. LIFO assumes the newest units are sold first, so the most expensive costs go to cost of sales, and profit falls. Once you see that, the LIFO reserve, LIFO liquidations and the tax effect all follow without memorising anything new. ([See it worked through](prereq-lifo-reserve.html).)

## The cost, and why it is worth it

First-principles study is slower per topic: maybe 20% more time on the first pass. It pays back at revision, because there is less to re-memorise, and again at the next level, because the foundations are still there.


## A second example: why deferred tax exists

Memorised version: "a deferred tax liability arises when taxable income is lower than accounting profit." Few people remember which way round that goes.

From first principles: companies keep two sets of rules, one for investors (accounting) and one for the tax authority. If the tax rules let a company depreciate a machine faster, it pays less tax now than its accounting profit suggests. That tax is not avoided, only postponed: it will be paid later when the tax depreciation runs out. A tax you will pay later is a liability. So faster tax depreciation creates a deferred tax liability, and you can now derive the rule instead of memorising it. Our [deferred tax lesson](prereq-deferred-tax.html) walks through it with a diagram.

## A third example: a bond price built from one idea

The bedrock is the one from the list above: money later is worth less than money now. A bond is only a list of future payments, so its price is the value today of each payment, added up. Take a three-year bond with a 5% annual coupon and a face value of 100, priced at a 6% yield:

\[ \begin{aligned} P &= \frac{5}{1.06} + \frac{5}{1.06^{2}} + \frac{105}{1.06^{3}} \\ &= 4.717 + 4.450 + 88.160 \\ &= 97.33 \end{aligned} \]

Three rules that candidates usually memorise now follow from this one line.

- **Price and yield move in opposite directions.** The yield sits in every denominator, so a higher yield shrinks every term. At 7% the same bond is worth 94.75.
- **A bond whose coupon is below its yield trades below par.** At a 5% yield the three terms add up to exactly 100; at 6% the investor is paid 5 a year when the market demands 6, and the only way to make up the shortfall is to pay less than 100 today.
- **Duration is a weighted average of time.** Each payment's share of the price is its weight, so most of this bond's weight sits on the final payment (88.16 of 97.33). The weighted average time, the Macaulay duration, is therefore close to three years:

\[ \begin{aligned} D_{\text{Mac}} &= \frac{1 \times 4.717 + 2 \times 4.450 + 3 \times 88.160}{97.33} \\ &= 2.857 \text{ years} \end{aligned} \]

Dividing by one plus the yield gives the modified duration, \( D_{\text{Mod}} = 2.857 / 1.06 = 2.696 \), and with it the first estimate of the price change when the yield rises by one percentage point:

\[ \begin{aligned} \Delta P &\approx -D_{\text{Mod}} \times \Delta y \times P \\ &= -2.696 \times 0.01 \times 97.33 \\ &= -2.62 \end{aligned} \]

The exact change, from repricing at 7%, is \( 94.75 - 97.33 = -2.58 \). The estimate overstates the fall a little, and the gap is convexity: the price curve bends, so the straight-line estimate always lies below it for an option-free bond. That is the whole of Level I duration and convexity, and none of it needed a separate rule.

## What to memorise and what to derive

First principles does not mean deriving everything in the exam. Some facts have no idea behind them to rebuild, and the exam does not give you time to derive long formulas from scratch. I sort each item into one of three groups:

| Type of item | Examples | What I do with it |
|---|---|---|
| Follows in one or two steps from a bedrock idea | bond price and yield, LIFO in rising prices, deferred tax liabilities | understand it once, derive it when unsure |
| Longer formula built from ideas I understand | Macaulay duration, the DuPont decomposition, the Gordon growth model | understand where each term comes from, then memorise the form |
| Convention or rule with no deeper logic | IFRS and US GAAP classification choices, the Standards' numbering, calculator keystrokes | memorise, with flashcards and repetition |

The first group is where first principles saves the most time. The third group is where it saves none, and pretending otherwise wastes hours.

## How to practise it

- **Ask "why must this be true?"** before writing down any formula.
- **Draw it:** a timeline, a balance sheet, a supply and demand graph.
- **Predict, then check:** before calculating, decide whether the answer should be bigger or smaller, and by roughly how much.
- **Explain it to someone else** in two sentences. If you cannot, you do not own it yet.
- **Then drill questions**, so understanding becomes speed.

## Questions people ask

### What does learning from first principles mean?

Starting from a few facts that cannot be otherwise and reasoning step by step to the result, instead of memorising the result. You can rebuild the idea when you forget the formula.

### Does first principles take longer than memorising?

At first, yes. But the same ideas return at all three levels, so understanding once saves relearning twice. It also helps with questions that twist the usual setup.

### How can I practise first-principles thinking?

Before reading a solution, predict the answer and say why. After a wrong answer, ask which basic fact you missed rather than which formula.

### Do I still need to memorise formulas?

Yes, but fewer of them, and with less effort. Formulas whose terms you understand are easier to remember and easier to check: if you know why the yield is in the denominator of a bond price, you will not write it in the numerator under pressure. Pure conventions still need plain memorising.

### Is first principles enough to pass?

Understanding is necessary but you still need speed. Pair it with timed practice so that the reasoning becomes fast enough for exam conditions.
