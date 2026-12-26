<a href="https://github.com/spotify/luigi/pull/3491"><picture><source media="(max-width: 600px)" srcset="assets/hero-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg"><img src="assets/hero-light.svg" width="100%" alt="Devraj Pal, Python engineer, Hyderabad. The name is cut out of code from merged fixes. Beside it, os.path.commonprefix is corrected to os.path.commonpath."></picture></a>

I fix Python libraries that store, move and measure data. I look for the bugs that never raise an error: a file that disappears, a number that is slightly off, a refresh that says nothing changed.

The code in my name is from fixes I've had merged. The orange word was a security hole in [Spotify's Luigi](https://github.com/spotify/luigi/pull/3491): `commonprefix` compares letters, not folders, so an archive meant for `out` could also write into `out-evil`.

**<!--n:merged-->152<!--/n--> of my pull requests are merged in <!--n:projects-->70<!--/n--> projects with over 1,000 stars**, among them MLflow, Luigi, xarray, Medusa and DVC.

[Email](mailto:connectingwithdev@gmail.com) · [LinkedIn](https://linkedin.com/in/devraj-pal) · [All merged pull requests](https://github.com/pulls?q=is%3Apr+author%3Aitzzdev09+is%3Amerged+-user%3Aitzzdev09)

## Bugs that raised no error

Each drawing plays the bug, then the fix, with the real numbers. Orange is what the old code lost. Click one to open the pull request.

### Microsoft Data Formulator missed edited rows

<a href="https://github.com/microsoft/data-formulator/pull/539"><picture><source media="(max-width: 600px)" srcset="assets/rows-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/rows-dark.svg"><img src="assets/rows-light.svg" width="100%" alt="A table of 1,000 rows, one square each. Before, 99 were read and an edit to row 500 was reported as unchanged. Now all 1,000 are read and it is reported as changed."></picture></a>

It read 99 rows of a table to decide whether anything had changed. An edit to any other row was missed, and people kept working with the old data.

### fsspec deleted the file it was moving

<a href="https://github.com/fsspec/filesystem_spec/pull/2205"><picture><source media="(max-width: 600px)" srcset="assets/move-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/move-dark.svg"><img src="assets/move-light.svg" width="100%" alt="/a/f and memory:///a/f are the same file. Before, moving one to the other deleted its data. Now the data is kept."></picture></a>

fsspec is the file layer under Dask and pandas. If you moved a file to its own path, spelled another way, it copied the file onto itself and then deleted it. I have <!--n:fsspec-->32<!--/n--> merged pull requests here.

### fastparquet saved 2025 as 1970

<a href="https://github.com/dask/fastparquet/pull/995"><picture><source media="(max-width: 600px)" srcset="assets/dates-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/dates-dark.svg"><img src="assets/dates-light.svg" width="100%" alt="The date 5 January 2025 in milliseconds. Before, 1736035 was stored, which is 1 January 1970. Now 1736035200000 is stored."></picture></a>

Dates kept in seconds were divided by 1,000 where they had to be multiplied.

### BACpypes3 dropped the 33rd bit

<a href="https://github.com/JoelBender/BACpypes3/pull/238"><picture><source media="(max-width: 600px)" srcset="assets/bits-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/bits-dark.svg"><img src="assets/bits-light.svg" width="100%" alt="4294967296 in binary is a one and 32 zeros. Before, only the last 32 bits were sent, so it arrived as 0. Now five bytes are sent and it arrives as 4294967296."></picture></a>

BACpypes3 talks to building control systems. It cut whole numbers down to 32 bits when it sent them.

### Ludwig scored the same model three ways

<a href="https://github.com/ludwig-ai/ludwig/pull/4287"><picture><source media="(max-width: 600px)" srcset="assets/batches-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/batches-dark.svg"><img src="assets/batches-light.svg" width="100%" alt="The error score of the same four predictions. Before, it was 0.5000 with batch size 1, 0.7071 with 2 and 1.0000 with 4. Now it is 1.0000 each time."></picture></a>

It averaged this error score batch by batch, so a smaller batch made the same model look better.

### Three more, on security and maths

- [fsspec](https://github.com/fsspec/filesystem_spec/pull/2246) no longer passes your API key along when a server redirects to a different host.
- [pySMT](https://github.com/pysmt/pysmt/pull/909) no longer changes what a formula means when a variable you insert has the same name as a bound one.
- [Python Optimal Transport](https://github.com/PythonOT/POT/pull/855) had two pairs of arguments swapped in a cost function, so the cost itself was wrong.

## Tools I've built

### [probation](https://github.com/itzzdev09/probation)

When an AI tool rewrites a working function, probation keeps the old version in service and runs the new one beside it on the same live calls. It switches over only when there is enough evidence that both behave the same.

I tested it on a billing service with 15 planted mistakes. This is how many calls each one ran before it was caught, in the slowest of three runs.

<a href="https://github.com/itzzdev09/probation/blob/main/docs/EVALUATION.md"><picture><source media="(max-width: 600px)" srcset="assets/probation-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/probation-dark.svg"><img src="assets/probation-light.svg" width="100%" alt="How many calls each of 15 planted mistakes ran before it was stopped. Twelve showed a difference within 1,009 calls. speculative_branch was held back, quadratic_loop was rolled back, and unseen_currency was missed."></picture></a>

It stopped 14. No customer in the test paid in yen, so the last mistake never looked different. [The full evaluation](https://github.com/itzzdev09/probation/blob/main/docs/EVALUATION.md) lists the false alarms too.

### Others

- **[mcpfuzz](https://github.com/itzzdev09/mcp-fuzzer)** attacks the tools of an MCP server and reports a bug only when something really happened, such as a file being written or a planted secret coming back. [Watch a run](https://itzzdev09.github.io/mcp-fuzzer/).
- **[modellock](https://github.com/itzzdev09/model-lockfile)** is a lockfile for Hugging Face models. It pins each one to a commit and tells you if someone else has taken over the name. [Try it in the browser](https://itzzdev09.github.io/model-lockfile/).
- **[cryptomod](https://github.com/itzzdev09/crypto-codemod)** finds the encryption a quantum computer could break, in seven languages, and patches the parts that are safe to change. [Try it in the browser](https://itzzdev09.github.io/crypto-codemod/).
- **[whichagent](https://github.com/itzzdev09/whichagent)** replays your git history as tasks for coding agents and lets your own tests decide which one is better on your code. `pip install whichagent`

Earlier work: [PrismPrice](https://github.com/itzzdev09/PrismPrice) for pricing decisions, [PrepArsenal](https://github.com/itzzdev09/PrepArsenal) for exam practice, and [XAI-PyTorch-IDS](https://github.com/itzzdev09/XAI-PyTorch-IDS) for explainable intrusion detection.

## Reviewing

I have reviewed [<!--n:reviewed-->524<!--/n--> pull requests](https://github.com/pulls?q=is%3Apr+reviewed-by%3Aitzzdev09+-author%3Aitzzdev09) by other people. I run the change, then try to break it.

- In [Pygments](https://github.com/pygments/pygments/pull/3625), a new pattern took 19 seconds on 26 short comments. Before the change it took under a millisecond.
- In [pySMT](https://github.com/pysmt/pysmt/pull/921), a stricter parser also refused scripts that were valid.

Both were fixed before they were merged.

<sub>Most repositories on this profile are forks I use to send fixes. The ones I wrote are under <a href="https://github.com/itzzdev09?tab=repositories&type=source">Sources</a>.</sub>
