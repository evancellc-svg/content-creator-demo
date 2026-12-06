# Sample script — steady saving (sample data)

## Hook
Steady saving can look boring — until the curve bends.

## Beat: setup
Saving $100 a month, every month, in this sample. {{claim:monthly=100}} [source: src/data.ts MONTHLY]

## Beat: mechanism
Growth compounds because each period's gains join the base that earns the next period's gains, so the curve bends upward over time. {{claim:rate=5}} [source: src/data.ts ANNUAL_RATE]

## Beat: payoff
After 20 years the sample reaches $41,103, from $24,000 contributed along the way. {{claim:years=20}} {{claim:contributed=24000}} {{claim:end_value=41103}} [source: src/data.ts growthSeries]

## Disclaimer
Sample data — educational demo, not financial advice.
