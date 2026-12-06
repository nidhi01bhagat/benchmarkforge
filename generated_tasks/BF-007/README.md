# benchmarkforge/BF-007

Adds custom boolean spellings through `click.BoolParamType(bool_states=...)`
while preserving Click's existing spellings by default.

Validate with Harbor 0.25.0 from this directory:

```bash
uvx --from 'harbor==0.25.0' harbor lint .
uvx --from 'harbor==0.25.0' harbor run --path . --agent nop --jobs-dir jobs/nop --job-name BF-007-nop
uvx --from 'harbor==0.25.0' harbor run --path . --agent oracle --jobs-dir jobs/oracle --job-name BF-007-oracle
```

Run the NOP trial before the Oracle trial. The actual run results and logs are
preserved under `jobs/`; baseline and patched feature-test logs are under
`validation/`.
