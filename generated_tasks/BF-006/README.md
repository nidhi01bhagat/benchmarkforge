# benchmarkforge/BF-006

Adds opt-in home-directory expansion to Click's `Path` parameter type.

Validate with Harbor 0.25.0:

```bash
uvx --from 'harbor==0.25.0' harbor lint .
uvx --from 'harbor==0.25.0' harbor run --path . --agent nop --jobs-dir jobs/nop --job-name BF-006-nop
uvx --from 'harbor==0.25.0' harbor run --path . --agent oracle --jobs-dir jobs/oracle --job-name BF-006-oracle
```

Run the nop trial before the oracle trial.
