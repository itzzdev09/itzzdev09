<a href="https://github.com/spotify/luigi/pull/3491"><picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/hero-small-dark.svg"><source media="(max-width: 600px)" srcset="assets/hero-small-light.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg"><img src="assets/hero-light.svg" width="100%" alt="Devraj Pal, Python engineer, Hyderabad. The code os.path.commonprefix with prefix crossed out and path written in by hand. In Spotify's Luigi, this let an archive write outside its own folder."></picture></a>

I fix Python libraries that store, move and measure data. I look for the bugs that never raise an error: a file that disappears, a number that is slightly off, a refresh that says nothing changed.

**<!--n:merged-->152<!--/n--> of my pull requests are merged in <!--n:projects-->70<!--/n--> projects with over 1,000 stars**, among them MLflow, Luigi, xarray, Medusa and DVC.

[Email](mailto:connectingwithdev@gmail.com) · [LinkedIn](https://linkedin.com/in/devraj-pal) · [All merged pull requests](https://github.com/pulls?q=is%3Apr+author%3Aitzzdev09+is%3Amerged+-user%3Aitzzdev09)

## Wrong answers, corrected

Each of these ran without an error and gave the wrong result. Print is what came out, red is what comes out now. Every fix came with a test, and each picture opens the pull request.

<a href="https://github.com/microsoft/data-formulator/pull/539"><picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/proofs/data-formulator-small-dark.svg"><source media="(max-width: 600px)" srcset="assets/proofs/data-formulator-small-light.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/proofs/data-formulator-dark.svg"><img src="assets/proofs/data-formulator-light.svg" width="100%" alt="After setting row 500 to shipped and refreshing, the table still said open. It now says shipped."></picture></a>

**Microsoft Data Formulator** checked 99 rows of a table to decide whether it had changed. An edit to any other row was missed, and people kept working with the old data. It now checks every row.

<a href="https://github.com/fsspec/filesystem_spec/pull/2205"><picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/proofs/fsspec-small-dark.svg"><source media="(max-width: 600px)" srcset="assets/proofs/fsspec-small-light.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/proofs/fsspec-dark.svg"><img src="assets/proofs/fsspec-light.svg" width="100%" alt="After moving /a/f to memory:///a/f, fs.exists returned False. It now returns True."></picture></a>

**fsspec**, the file layer under Dask and pandas, deleted a file when you moved it to its own path spelled another way. Moving a folder into itself deleted everything in it. I have <!--n:fsspec-->32<!--/n--> merged pull requests here.

<a href="https://github.com/dask/fastparquet/pull/995"><picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/proofs/fastparquet-small-dark.svg"><source media="(max-width: 600px)" srcset="assets/proofs/fastparquet-small-light.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/proofs/fastparquet-dark.svg"><img src="assets/proofs/fastparquet-light.svg" width="100%" alt="The date 2025-01-05 in seconds was stored as 1736035 milliseconds. It is now stored as 1736035200000."></picture></a>

**fastparquet** divided by 1,000 where it had to multiply, so dates kept in seconds were saved as 1 January 1970.

<a href="https://github.com/JoelBender/BACpypes3/pull/238"><picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/proofs/bacpypes3-small-dark.svg"><source media="(max-width: 600px)" srcset="assets/proofs/bacpypes3-small-light.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/proofs/bacpypes3-dark.svg"><img src="assets/proofs/bacpypes3-light.svg" width="100%" alt="Encoding and decoding the integer 4294967296 gave 0. It now gives 4294967296."></picture></a>

**BACpypes3**, which talks to building control systems, cut whole numbers down to 32 bits when it sent them.

<a href="https://github.com/ludwig-ai/ludwig/pull/4287"><picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/proofs/ludwig-small-dark.svg"><source media="(max-width: 600px)" srcset="assets/proofs/ludwig-small-light.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/proofs/ludwig-dark.svg"><img src="assets/proofs/ludwig-light.svg" width="100%" alt="RMSPE evaluated with batch size 1 gave 0.5. It now gives 1.0."></picture></a>

**Ludwig** averaged this error score batch by batch, so a smaller batch made the same model look better.

Three more, on security and maths:

- [fsspec](https://github.com/fsspec/filesystem_spec/pull/2246) no longer passes your API key along when a server redirects to a different host.
- [pySMT](https://github.com/pysmt/pysmt/pull/909) no longer changes what a formula means when a variable you insert has the same name as a bound one.
- [Python Optimal Transport](https://github.com/PythonOT/POT/pull/855) had two pairs of arguments swapped in a cost function, so the cost itself was wrong.

## Tools I've built

### [probation](https://github.com/itzzdev09/probation)

When an AI tool rewrites a working function, probation keeps the old version in service and runs the new one beside it on the same live calls. It switches over only when there is enough evidence that both behave the same.

I tested it on a billing service with 15 planted mistakes. It stopped 14.

<a href="https://github.com/itzzdev09/probation/blob/main/docs/EVALUATION.md"><picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="assets/probation-small-dark.svg"><source media="(max-width: 600px)" srcset="assets/probation-small-light.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/probation-dark.svg"><img src="assets/probation-light.svg" width="100%" alt="The names of fifteen planted mistakes. Fourteen are crossed out. The last, unseen_currency, is circled and marked missed."></picture></a>

The one it missed charged yen a hundredfold. No customer in the test paid in yen, so nothing ever looked different. [The full evaluation](https://github.com/itzzdev09/probation/blob/main/docs/EVALUATION.md) lists the false alarms too.

### Others

- **[mcpfuzz](https://github.com/itzzdev09/mcp-fuzzer)** attacks the tools of an MCP server and reports a bug only when something really happened, such as a file being written or a planted secret coming back. [Watch a run](https://itzzdev09.github.io/mcp-fuzzer/).
- **[modellock](https://github.com/itzzdev09/model-lockfile)** is a lockfile for Hugging Face models. It pins each one to a commit and tells you if someone else has taken over the name. [Try it in the browser](https://itzzdev09.github.io/model-lockfile/).
- **[cryptomod](https://github.com/itzzdev09/crypto-codemod)** finds the encryption a quantum computer could break, in seven languages, and patches the parts that are safe to change. [Try it in the browser](https://itzzdev09.github.io/crypto-codemod/).
- **[whichagent](https://github.com/itzzdev09/whichagent)** replays your git history as tasks for coding agents and lets your own tests decide which one is better on your code. `pip install whichagent`

Earlier work: [PrismPrice](https://github.com/itzzdev09/PrismPrice) for pricing decisions, [PrepArsenal](https://github.com/itzzdev09/PrepArsenal) for exam practice, and [XAI-PyTorch-IDS](https://github.com/itzzdev09/XAI-PyTorch-IDS) for explainable intrusion detection.

## Reviewing

I have reviewed [<!--n:reviewed-->525<!--/n--> pull requests](https://github.com/pulls?q=is%3Apr+reviewed-by%3Aitzzdev09+-author%3Aitzzdev09) by other people. I run the change, then try to break it.

- In [Pygments](https://github.com/pygments/pygments/pull/3625), a new pattern took 19 seconds on 26 short comments. Before the change it took under a millisecond.
- In [pySMT](https://github.com/pysmt/pysmt/pull/921), a stricter parser also refused scripts that were valid.

Both were fixed before they were merged.

<sub>Most repositories on this profile are forks I use to send fixes. The ones I wrote are under <a href="https://github.com/itzzdev09?tab=repositories&type=source">Sources</a>.</sub>
