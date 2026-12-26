<a href="https://github.com/search?q=is%3Apr+author%3Aitzzdev09+is%3Amerged+-user%3Aitzzdev09&type=pullrequests"><picture><source media="(max-width: 600px)" srcset="assets/hero-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg"><img src="assets/hero-light.svg" width="100%" alt="Devraj Pal, Python engineer, Hyderabad. The name is cut out of code from merged fixes. Beside it, answer = wrong is corrected to answer = right."></picture></a>

Some bugs crash the program, so people notice them. I look for the other kind: everything seems to work, and the answer is wrong.

I fix them in free software that other programs are built on. **<!--n:merged-->152<!--/n--> of my fixes are now part of <!--n:projects-->70<!--/n--> popular projects**, including ones from Microsoft and Spotify. The code inside my name comes from those fixes.

[Email](mailto:connectingwithdev@gmail.com) · [LinkedIn](https://linkedin.com/in/devraj-pal) · [All my accepted fixes](https://github.com/search?q=is%3Apr+author%3Aitzzdev09+is%3Amerged+-user%3Aitzzdev09&type=pullrequests)

## Five bugs that gave no warning

Each picture plays the bug, then the fix. Orange is what went wrong.

### The edit nobody saw

<a href="https://github.com/microsoft/data-formulator/pull/539"><picture><source media="(max-width: 600px)" srcset="assets/rows-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/rows-dark.svg"><img src="assets/rows-light.svg" width="100%" alt="A table of 1,000 rows, one square each, and someone edited row 500. Before, 99 rows were checked and the answer was: no change. Now all 1,000 are checked and the change is found."></picture></a>

A Microsoft data tool looked for changes by checking 99 rows of a table. If you edited any other row, it said nothing had changed and kept showing the old data.

<sub>Fixed in Data Formulator. <a href="https://github.com/microsoft/data-formulator/pull/539">See the code</a></sub>

### The file that deleted itself

<a href="https://github.com/fsspec/filesystem_spec/pull/2205"><picture><source media="(max-width: 600px)" srcset="assets/move-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/move-dark.svg"><img src="assets/move-light.svg" width="100%" alt="photos/trip.jpg and s3://photos/trip.jpg are the same file. Before, moving one to the other deleted it. Now it is safe."></picture></a>

A file can have a short name and a full name. If you moved a file from one to the other, the program copied it onto itself, then deleted the "old" one. There was only ever one file, so it was gone.

<sub>Fixed in fsspec, which many Python data tools use to read and save files. I have <!--n:fsspec-->32<!--/n--> accepted fixes there. <a href="https://github.com/fsspec/filesystem_spec/pull/2205">See the code</a></sub>

### The date that slipped 55 years

<a href="https://github.com/dask/fastparquet/pull/995"><picture><source media="(max-width: 600px)" srcset="assets/dates-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/dates-dark.svg"><img src="assets/dates-light.svg" width="100%" alt="A timeline from 1970 to 2026. Before, 5 January 2025 was saved as 1 January 1970, 55 years off. Now it is saved correctly."></picture></a>

Computers count time from 1 January 1970. This program divided by 1,000 where it should have multiplied, so a date in 2025 was saved as the first day of 1970.

<sub>Fixed in fastparquet, which saves large tables to disk. <a href="https://github.com/dask/fastparquet/pull/995">See the code</a></sub>

### The four billion that became zero

<a href="https://github.com/JoelBender/BACpypes3/pull/238"><picture><source media="(max-width: 600px)" srcset="assets/bits-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/bits-dark.svg"><img src="assets/bits-light.svg" width="100%" alt="4,294,967,296 as a computer writes it: a one and 32 zeros. Before, only the last 32 digits were sent, so it arrived as 0. Now all of them are sent and it arrives as 4,294,967,296."></picture></a>

Computers write numbers in ones and zeros. This one is a single 1 followed by 32 zeros. The program sent only the last 32 digits, so the 1 was cut off and zero arrived.

<sub>Fixed in BACpypes3, which talks to heating, lighting and other systems in buildings. <a href="https://github.com/JoelBender/BACpypes3/pull/238">See the code</a></sub>

### The AI that looked twice as good

<a href="https://github.com/ludwig-ai/ludwig/pull/4287"><picture><source media="(max-width: 600px)" srcset="assets/batches-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/batches-dark.svg"><img src="assets/batches-light.svg" width="100%" alt="The error score of the same four answers. Before, it was 0.50 when they were marked one by one, 0.71 in pairs and 1.00 all at once. Now it is 1.00 each time."></picture></a>

This tool scores how wrong an AI's answers are, and lower is better. Marking the same four answers one by one gave half the error of marking them all at once.

<sub>Fixed in Ludwig, a tool for training AI models. <a href="https://github.com/ludwig-ai/ludwig/pull/4287">See the code</a></sub>

### Two security holes

- A downloaded archive could put files in a folder it had no right to touch. [Fixed in Spotify's Luigi](https://github.com/spotify/luigi/pull/3491).
- If one website sent you on to another, your secret key went along too. [Fixed in fsspec](https://github.com/fsspec/filesystem_spec/pull/2246).

## Tools I've built

### [probation](https://github.com/itzzdev09/probation): a trial period for code written by AI

New code can look right and still be wrong. probation keeps your old code running, tries the new code beside it on the same real requests, and switches over only when the two keep agreeing.

I tested it on a billing program with 15 mistakes planted in it. The chart shows how many requests each mistake went through before it was caught.

<a href="https://github.com/itzzdev09/probation/blob/main/docs/EVALUATION.md"><picture><source media="(max-width: 600px)" srcset="assets/probation-small.svg"><source media="(prefers-color-scheme: dark)" srcset="assets/probation-dark.svg"><img src="assets/probation-light.svg" width="100%" alt="How many live requests each of 15 planted mistakes went through before it was caught. Twelve were caught within 1,009. One was held back, one was switched back for being too slow, and one, charging yen 100 times over, was missed."></picture></a>

It stopped 14 of the 15. No customer in the test paid in yen, so the last mistake never showed.

<sub>Each number is the slowest of three runs. <a href="https://github.com/itzzdev09/probation/blob/main/docs/EVALUATION.md">Full results, including the false alarms</a></sub>

### More tools

- **[mcpfuzz](https://github.com/itzzdev09/mcp-fuzzer)** attacks the tools an AI assistant can use, to find the unsafe ones before someone else does. [Watch it run](https://itzzdev09.github.io/mcp-fuzzer/)
- **[modellock](https://github.com/itzzdev09/model-lockfile)** makes sure the AI model you downloaded is still the same one tomorrow, and warns you if someone has swapped it. [Try it](https://itzzdev09.github.io/model-lockfile/)
- **[cryptomod](https://github.com/itzzdev09/crypto-codemod)** finds encryption that a future quantum computer could break, and fixes the parts that are safe to change. [Try it](https://itzzdev09.github.io/crypto-codemod/)
- **[whichagent](https://github.com/itzzdev09/whichagent)** gives AI coding assistants jobs from your own project's past and shows which one does them best.

Earlier work: [PrismPrice](https://github.com/itzzdev09/PrismPrice) for setting prices, [PrepArsenal](https://github.com/itzzdev09/PrepArsenal) for exam practice, and [XAI-PyTorch-IDS](https://github.com/itzzdev09/XAI-PyTorch-IDS), which spots network attacks and explains why.

## Checking other people's code

I have reviewed [<!--n:reviewed-->525<!--/n--> code changes](https://github.com/search?q=is%3Apr+reviewed-by%3Aitzzdev09+-author%3Aitzzdev09&type=pullrequests) by other people. I run the change, then try to break it.

- One change took 19 seconds to read 26 short comments. Before, it took less than a thousandth of a second. ([Pygments](https://github.com/pygments/pygments/pull/3625))
- One made a program stricter, and it began to refuse files that were fine. ([pySMT](https://github.com/pysmt/pysmt/pull/921))

Both were fixed before they went in.

<sub>Most repositories here are copies I use to send fixes. The ones I wrote are under <a href="https://github.com/itzzdev09?tab=repositories&type=source">Sources</a>.</sub>
