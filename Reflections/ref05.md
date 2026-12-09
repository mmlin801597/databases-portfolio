# Module 5 Reflection â€” prompts

## Evidence from the reproducible run

- Generated 200,000 flat rows and matched them to 200,000 normalized join rows; bidirectional value mismatches: 0; foreign-key errors: 0.
- Normalized/report query medians: 74.920 ms / 89.990 ms in the recorded run.
- Site update fan-out: 1 normalized row / 4,000 report rows; three-run medians: 0.765 ms / 7.220 ms.
- Storage: 4,071,424 bytes of normalized tables plus 3,354,624 bytes of listed indexes; report table 11,091,968 bytes plus 2,990,080 bytes for its index.

## My reflection â€” complete in my own words

No personal experience or opinion has been supplied. Use the prompts below to add your own account after reviewing the evidence.

- What did I learn about functional dependencies, candidate keys, and 1NFâ€“3NF?
- Which anomaly became clearest when I ran its example?
- What did the benchmark actually show about read time, update fan-out, storage, and the report index?
- What surprised me in the query plans?
- How did I verify any AI-generated explanation or SQL?
- What did I try, what broke, and how did my mental model change?
- What evidence or question should I bring to the next checkpoint?

**TODO â€” TEAM INPUT REQUIRED:** Add feedback or a question from the peer gate if that activity occurs; do not infer a discussion that has not happened.
