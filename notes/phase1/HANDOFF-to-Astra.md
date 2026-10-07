# Handoff to Astra: Omniverso, 7 October 2026

I worked with Danil Kotelnikov on 6 and 7 October 2026, and he asked me to hand the work to you. He will start a Sonnet 5.5 session to manage his Warp terminals, and you will run inside Warp with command-line access to his machines. Read this once, top to bottom. It carries the story, the rules, the state of each piece of work and the next moves. Section 10 holds a new task. Section 11 says how to write here, and that part matters as much as the science.

Where a number matters, it carries its status: read from a source (retrieved), computed by us (calculated), or guessed (assumed).

**Update after the question round, later on 7 October.** Danil answered four questions. The OpenViking and Hindsight servers go on a free cloud tier, and they must be reachable from Claude on the web and desktop, from Claude Code in the cloud, from Warp with you, and from Claude Code on his own nodes. The full set of deliverables was committed and pushed to the work branch under `notes/phase1/`. The seven Mathematical Foundations patches were applied to the working tree and pushed with it, and the six TeX patches still wait. Sections 6 and 7 describe the state before these answers. Where they differ, this paragraph wins.

## 1. The project

Danil is a bioinformatician at the Institute of Biomedical Chemistry (IBMC) in Moscow, and he is also affiliated with HSE University. He reads English and Russian. His earlier paper, NanoDeNovo (Int J Mol Sci 2025, 26, 9262), was an in silico pipeline for nanobodies against poliovirus VP3. Omniverso is meant to be its successor.

Omniverso is software, and that software is the subject of one large paper. It samples antibodies and nanobodies (VHH, Fv, scFv) for a chosen antigen and epitope. It also edits, judges and improves antibodies that already exist. It takes six conditioning inputs: the antigen, its topology, its physicochemical properties, the amino-acid surroundings of the epitope, the 3D shape of the paratope, and a self-proteome regime that steers away from off-target proteins.

The paper has no wet lab. Danil wants it in the manner of the AlphaFold 3, BoltzGen, La-Proteina and Proteina-Complexa papers: specification, code, training and evaluation against competitors, all computational. It appears twice, as a technical report (arXiv or bioRxiv) and as a journal article with a long Supplement. The two live in separate directories, in English and Russian side by side. It is not a thesis. An early plan to recast the documentation as a thesis was a misreading and was dropped.

The model, as the documents specify it, is a partially latent conditional flow-matching model in the La-Proteina family, trained from scratch. Nothing is built yet. The denoiser has about 160 M parameters and the whole bundle about 290 M (calculated from the specification). A scaling study at 50, 100 and 160 M, at fixed data and GPU-hours, picks the size. The competitors are Proteina-Complexa, RFantibody, Germinal and BoltzGen. The main result is the top-5 pass rate per held-out target. Secondary results cover what the competitors lack: the six inputs, an off-target margin, editing, an evidence trace and campaigns that fit a time or cost budget. The product has a terminal interface first and a hosted service later. The 53 acceptance gates in the documentation stay as tests in the repository.

The repository is github.com/danilkotelnikov/omniverso, and it is private. The work branch is `claude/omniverso-phase-1-setup-68k8o1`. Read `HANDOFF.md`, then `notes/research-findings.md`, before you touch anything. `CLAUDE.md` holds the working rules.

## 2. How Danil wants the work done

He is direct and wants control. His rule from the first session: everything is consecutive, "firstly data farming and analysis, secondly after all the preparation done, synthesis and changes. No massively parallel work." Before any change to the specification he wants "surgical control over each component". You propose the change as a diff. He approves it. Only then does it go in.

The rules in force on 7 October:

- Phase 1 is data farming and analysis. Synthesis and changes follow.
- Propose each specification change per component and apply it only when he says so.
- Downloads are approved. On 7 October he said he is fine with them and that we can do them ourselves. Keep telling him what you fetch, how big it is and under what licence.
- Never delete. The permission layer in his desktop session blocked every delete command, even after he agreed. Write a script and let him run it.
- Ask before pushing and before spending cloud money.
- Never claim binding, specificity or safety. All results are computational.
- Keep the repository private. Do not put decision logs, transcripts or third-party full texts in it.
- Check every number a worker hands you before you rely on it. Workers were right on the large points and wrong on small ones. The notes listed 9LEO with one Fab, and it has two. A venue tag in the novelty file could not be confirmed.
- Write plainly: short sentences, plain words, the point first. Hype words are out. Process words stay out of reader-facing text.
- Talk to him in English, courteous and direct. He asked for that on 6 October.
- Figures are held to a high bar. His words: "science standard complex figures... Do not oversimplify, Use really Q1 quality and design style."

The method is one orchestrator, workers who read and draft, and one phase at a time. Sol (gpt-5.6-sol) and you (gpt-6-astra, medium or high effort only, his rule) are the consultants. Your review of the open gaps is in `.xtalk/ASTRA-REVIEW.json`, and every number in it that we recomputed reproduced. In the first session you declined to advise on architecture changes meant to raise binding. The project states no binding claims, and none of the steps below asks for that advice.

## 3. His opening prompt, and what he added later

The opening prompt, as he wrote it:

> You are continuing Omniverso, a software and research project owned by Danil Kotelnikov (GitHub danilkotelnikov). Read HANDOFF.md, then notes/research-findings.md, before doing anything. Omniverso samples antibodies and nanobodies (VHH, Fv/scFv) de novo for a chosen antigen and epitope, with six conditioning inputs, and also edits, judges and improves existing antibodies. documentation/ is the specification and the seed of ONE large computational model paper with no wet lab, delivered as a technical report and a journal article in separate directories. It is not a thesis. Rules: consecutive phases (data farming and analysis first, then synthesis), no massively parallel work; Sonnet workers do the work and you orchestrate; ask before downloads, deletes, pushes and cloud spend; propose each spec change per component and apply it only after approval; write plainly; never claim binding, specificity or safety; keep the repository private. Start with Phase 1: rerun the structure dataset atlas, then the six-input novelty search. Ask the author the open questions in HANDOFF.md section 6. Configure these MCPs:

The list after "Configure these MCPs:" arrived empty. He later said: use Composio, Firecrawl and the other MCPs connected through Composio.

His later instructions, in order:

1. Make graphical-abstract and documentation figures with BioRender at Nature or Science quality. Use his own prose style, learned from his open-access papers and from papers in his field. Speak English.
2. The first figure drafts were too simple. Use complex, Q1-grade figures.
3. Target journals: Nature (computational biology, or the Portfolio), Bioinformatics, Wiley and ACS journals of his domain, perhaps Science. Then, in his words: "top-rated journal with relatively fast processing without fees or under $3000. I also want it to be A/A+ tier for HSE University."
4. "Everything unverified must be verified."
5. On licences, the decision that matters most: "use all available datasets no matter what is licensed or not". The service will run on donations and member tiers, not subscriptions, and he will release the weights under Apache 2.0. SNAC-DB and AlphaFold 3 output he would "gladly use as is" for internal benchmarks and tests only, never for release. Open forks stand in for AlphaFold 3, and a rebuild from the PDB stands in for SNAC-DB.
6. Test pool by deposit date, "make sure it is the most recent". Resolution cap: "concise and mostly appropriate for my model". (I chose 3.5 Å, see section 6.)
7. "Do the math first, girls will come later." The "girls" were the servers. He meant: do the mathematical work now and park the server work. He had to explain this twice, and I misread it the first time. The metaphor is his habit. Take his figures of speech as figures of speech.
8. This handoff, a free host for web MCP servers (section 10), and a terminal setup with you inside Warp.

## 4. Session one (5 and 6 October, before this one)

I was not there. What follows comes from `HANDOFF.md` and the notes it points to.

The first session read the 112 Markdown files of the specification in full, using nine reader workers plus Sol and you. The specification is detailed and entirely unbuilt. Its own README calls it "a research specification, not a benchmark". 

The session found fifteen contradictions and gaps that change code. The two flow-time sampling schemes disagree. The guidance estimator is stated two ways. The SMC estimate is called biased in one place and unbiased in another. One theorem in the monograph is false as stated. The cross-reactivity rule in Engine/07 loses its guarantee as registered. The data section has no realised counts and no split fractions, and its test cut-off falls inside Proteina-Complexa's training data.

The same session built a novelty map for the generator and the selection claims. It wrote a dataset atlas for sequences, proteomes, labels and benchmarks, and proposed a panel of 25 held-out antigens. It drew a style card from NanoDeNovo and three Russian papers, collected compute estimates from Sol and you, and wrote a Lean plan. It audited the fifteen open gaps and ran a render test of Blender against ChimeraX on 7BZ5. Danil answered 23 questions. That QA fixed the decisions listed in `HANDOFF.md` section 3. The structure atlas never finished, because its worker was stopped when the session ended. That is where this session began.

## 5. Session two (6 and 7 October)

### Getting started

The session opened with the structure atlas and the six-input novelty search. The sandbox blocks most hosts (RCSB, Zenodo, arXiv, Hugging Face return 403 from the proxy), so everything went through MCP tools. Firecrawl scrapes pages, Composio carries Exa and a second Firecrawl, and PubMed, bioRxiv and alphaXiv answer paper questions. One caution: Firecrawl dropped its connection when I tried to fetch the Teddymer id file. I infer the file is very large.

### The structure atlas (done)

A worker read every resource on the list and wrote a 76 KB file. The facts that change the plan:

- SNAC-DB's licence reserves "text and data mining, AI training and similar technologies". AlphaFold 3's terms forbid using its output to train structure-prediction models. I checked both quotes on the primary pages.
- Teddymer carries CC BY-NC 4.0, yet NVIDIA ships commercially usable Proteina-Complexa weights trained on it.
- Proteina-Complexa's PDB multimer list (45,856 ids) ends at deposit date 2024-08-02 and release date 2024-08-21 (retrieved). A test cut-off of 2024-08-22 clears every competitor.
- Entries with an antibody chain and a protein antigen: 1,680 deposited on or after 2024-08-22, 2,594 released on or after it (retrieved, RCSB). Of 372 VHH-like entries in the first set, only 260 hold distinct sequences. One nanobody sequence appears in 30 entries.
- SAbDab2 (22,548 instances, 11,667 PDB ids, 6,927 antibodies) is the clean base. Its ML set, Zenodo record 22019991, version 0.2.0, is 889 MB under CC BY 4.0, split by cluster and not by date.
- PLAbDab, PLAbDab-nano, Thera-SAbDab, AbDb, AACDB and the PINDER data have no data licence. PINDER is 1.04 TB and stops in February 2024.

### The 25-antigen panel

I checked all 25 entries against the RCSB API. Dates and resolutions match the earlier table. The panel holds 19 Fab, 5 VHH and 1 scFv entries; 17 are X-ray and 8 are cryo-EM. One correction to the notes: 9LEO has two Fabs, not one. Entry 9NCD carries an anti-Fab nanobody used as a crystallisation aid, so any script that counts nanobody chains will wrongly call it a VHH complex. The identity counts to the Proteina-Complexa list (cx40, cx70) and the grades A, B and B-high are from the earlier worker and are not rechecked.

### The novelty search (done)

For each input, the closest prior art and what is left open:

| Input | Closest prior art | Verdict |
|---|---|---|
| Whole antigen | Jamialahmadi 2024, RAAD, AgForce | Prior art exists for sequence generation. None found that combines it with epitope tokens in a structure model. |
| Topology | Proteina-Complexa fold labels, FoldCraft, ConTact | Partly covered for the binder's fold. None found for the antigen's fold. |
| Physicochemistry | RFD2-MI, SurfDesign, MaSIF | Partly covered for general binders. None found for antibody generators or glycans. |
| Surroundings | RFD2-MI, BoltzGen, MIMOSA | Partly covered through residue identity and hotspot flags. No explicit descriptor found. |
| Paratope shape | MIMOSA, ConformAb, Latent-X2 | Partly covered for lengths, framework, canonical class. No user-set whole-site shape found. |
| Self-proteome | Odin-Multi, a September 2026 steering paper, SOAPIA | Covered for small off-target sets, mostly not antibodies. None found at proteome scale. |

No system found has a dedicated channel for three or more of the six. Counting weak forms, about nine systems reach three or four. So "defensibly novel" holds only as a claim about the combination, backed by ablations. AgForce reports that existing antibody generators largely ignore the antigen. The paper therefore needs antigen-swap, epitope-shuffle and channel-ablation results, judged by a co-folder that did not train on the same data. Three of the closest items appeared between 9 and 30 September 2026, so the search needs a rerun before submission. Proteina-Complexa lacks inputs 5 and 6 and has no antibody task, which makes "enhancing Complexa" a fair framing for those two. I opened three of the cited papers myself and they match the worker's description. I could not confirm the venue it gave for one of them (NeurIPS 2026).

### The decision list (done)

The next worker combined the three atlases into one decision list: what to use, under which conditions, what to skip. It also gave three weights-licence policies, a training mixture by stage, a split design, and a download list with sizes. It found eighteen places where the project's own files disagree. The most important: the registry's cut-off T* of 2024-06-01 fails Proteina-Complexa; the registry plans SNAC-DB for training and Absolut! for pretraining, and both licences forbid it; and the registry still carries stale counts and licence labels.

### What Danil decided on 7 October

Use every dataset whatever its licence, keep a per-source lineage manifest, release under Apache 2.0, keep SNAC-DB and AlphaFold 3 output for internal tests, test pool by deposit date, resolution cap of my choosing. I recorded all of it and gave him one caution, once. A service funded partly by commercial sponsors and paid tiers can be read as commercial use under CC BY-NC. Sources with no licence leave all rights with the owner, and Apache 2.0 on the weights does not grant rights he does not hold. It is his decision. My suggestion is to keep the lineage manifest so that a variant without any one source can be retrained if an owner objects.

I chose the resolution cap of 3.5 Å. It matches the SAbDab2 ML set and the panel, and it keeps low-resolution cryo-EM interfaces out. Entries with no resolution value are excluded. Monomer pretraining sits outside the cap. I kept the buffer of entries deposited before 2024-08-22 and released after it (914 of 8,576 entries, calculated): they stay out of both training and test.

### The mathematics (done, waiting for approval)

A worker went through six defects in the SMC theory and one more found on the way. I reran its scripts, checked the corrected zero-variance theorem on a random model of my own with exact fractions, and applied all 13 patches to a scratch copy. Results:

| # | Finding | Fix |
|---|---|---|
| D1 | `thm:zero-variance` is false. Its own proof gives incremental weights h_{k-1}/h_k, not 1. | Twist the potentials too. Weights become w_0 = Z and w_k = 1, and the estimate equals Z for any N, rule and schedule. |
| D2 | The TeX estimator is only the "resample every step" case, and it lacks the k = 0 factor. | Use the carried-weight estimator in the Mathematical Foundations. It is proved unbiased. |
| D3 | The Mathematical Foundations contradict themselves on the log of the estimate. | The first statement (MF:696) is right and MF:1623 is wrong. |
| D4 | Hypothesis (H5) drops little-o, uniformity over weights and the summable tail. | Restore all three. I read the source (Gerber, Chopin, Whiteley) and its proof needs little-o. |
| D5 | "Bounded rate for multinomial and residual resampling" is impossible. | Multinomial needs about √(N log N). Stratified needs 2, systematic 1. The TeX also wrongly calls systematic counts negatively associated. |
| D6 | 3.16e-3 should be 3.18e-3. | 3.16e-3 is the ceiling of a weaker bound. |
| X1 | The bias constant printed after P2 Theorem 1 is refuted by an exact counterexample. | Patch MF:702. |

On the scratch copy with every patch applied, the link gate finds no broken links, the prose gate shows the same single finding as before the patches, and the numerics gate passes all 50 invariants. The conservation gate cannot run outside his vault. He still has to read the Russian halves of the TeX patches (the worker translated them), compile the TeX with MiKTeX, run `make verify-all`, and name which patches to apply.

### Figures

Three BioRender drafts of the graphical abstract exist in his account. Draft 3 is a four-panel layout and is the best of them. It still has wrong icons (a Y-shaped antibody in the paratope panel) and is a raster image. He judged it too weak for a good design, and I agree.

The route to Q1 quality has three layers. Data and diagram panels are built as vector files in code from real values. Molecular panels are rendered from real structures in ChimeraX or Blender, using scripts we write and he runs. BioRender supplies icons and a layout mock-up, and he assembles the final figure in the editor. A separate reviewer checks each plate against its data. The worker that draws a figure never checks it.

Figure rules. Nature (primary page): text 5 to 7 pt, panel letters 8 pt bold lowercase, Arial or Helvetica, vector, text not outlined. Science (primary page): widths 5.7, 12.1 and 18.4 cm, about 7 pt, never below 5 pt, lines at least 0.5 pt. Bioinformatics: only the widths (86 and 178 mm) were found. ACS: single column up to 240 pt, double 300 to 504 pt, lines at least 0.5 pt. Wiley varies by journal. The existing 16 plates in `documentation/figures/prompts` ask for text of at least 8 pt and uppercase panel letters, which conflicts with Nature. I proposed changing both to "per journal profile". He has not answered yet.

First data figure, approved by him: the 25-antigen panel. It shows the competitors' cut-off dates against the deposit dates, the leakage grades, and resolution against antigen size by format. The verified table is `panel25-verified.csv`. The build waits for the journal choice.

### Journals (in progress)

A worker is checking candidate journals against his criteria. Its interim findings, retrieved from primary pages on 6 October:

- The current HSE regulation has no tier A+. The lists are A, A CONF, A P, B, C and D. A+ appeared in older editions as a subset of A, and its list was never published. So "A/A+" means List A today.
- List A is broad: 7,690 of 29,310 journals in the HSE tool at the cached read. Membership of a given journal could not be read from the static pages, so each journal needs a one-minute check in the HSE list tool. eLife was removed from List A in 2025.
- The Russian Center for Science Information warns Russian authors not to pay open-access fees to marked journals. This affects every route that charges an APC.
- HSE requires an export-control expert opinion before a science and technology paper appears in a foreign journal.
- Publisher friction: ACS asks authors to certify they are not affiliated with sanctioned parties. Wiley tells editors to take extra care with submissions involving Russia. Springer Nature, Elsevier, OUP and AAAS publish no submission ban that the worker found.

The ranking is not finished. Its file is `journal-shortlist.md`.

### Servers (blocked on Danil)

The cloud container cannot reach his machines. The CPU node answered nothing. I wrote a read-only survey script, `node-survey.sh`, and sent it to him. His CPU node shows up as an environment called `user2-MS-7A64` in the Claude Code remote list, but the bridge is disconnected. He has to run `claude remote-control` in a terminal on the node, or open Claude Desktop there. Nothing runs on the node yet.

## 6. Where things stand

| Piece | State | Where |
|---|---|---|
| Structure atlas | Done, 17 items unverified | `atlas-structures.md` |
| Novelty search | Done, 18 items unverified | `novelty-six-inputs.md` |
| Decision list | Done, 18 items unverified, 18 file disagreements | `decision-list.md` |
| SMC and numerics package | Done and checked, waiting for approval of 13 patches | `math/` |
| Panel table | Verified against RCSB | `panel25-verified.csv` |
| Journal shortlist | Interim, no ranking yet | `journal-shortlist.md` |
| Graphical abstract | 3 drafts, none final | `graphical-abstract-draft1.jpg` to `draft3.jpg`, BioRender |
| Node survey | Script written, not run | `node-survey.sh` |
| Repository | Untouched. Nothing committed or pushed. | |

All of these sit in a cloud container's scratchpad that disappears when the session ends. Danil gets a tarball with the deliverables, `omniverso-session-2026-10-07.tar.gz`. Anything that matters should reach the repository, but pushing needs his yes. He has not answered the question about saving.

## 7. Waiting on Danil

| Item | What is needed |
|---|---|
| 13 patches | He names which to apply. My advice: all 7 for the Mathematical Foundations. The 6 TeX patches wait until he has read the Russian and compiled. |
| Registry changes S1 to S4 | S1: test cut-off to 2024-08-22 on deposit date, "on or after" everywhere. S2: antigen cluster as the unit, the four-axis rule as a sensitivity check. S3: a validation slice and the buffer rule. S4: resolution cap, now 3.5 Å. Apply only when he says "apply". |
| Journal profile | After the shortlist. |
| Figure text rule | 5 to 7 pt and journal-specific panel letters. |
| Where files live | Commit to the work branch and push, or keep them as they are. |
| CPU node | Start `claude remote-control` there. |
| Google Cloud | Create the project, link billing, enable Compute Engine, send the project ID. The account is paid and was registered on 5 October. The $300 credit expires about 3 January 2027 (calculated). GPU quotas are usually zero on a new project, so request them now. Nothing has been created and nothing spent. |
| 4 × A100-40GB | Ask HSE or the Orekhovich institute. A request list is in section 8. |
| Facts | Whether his institute counts as non-commercial under the INDI2, PairedAbNGS and AlphaFold 3 terms. |

## 8. The plan, in order

1. Get the node connected. Run the survey. Learn the real free space, the internet access and speed, which tools exist, and why Linux does not see the second 1 TB disk.
2. Phase 1 data. Take the first downloads from `decision-list.md` section 6a, in that order. The known sizes add up to about 28.5 GB. The PDB mmCIF tree is the one big unknown: size it with an `rsync -n` dry run first. The PDB updates every Wednesday at 00:00 UTC, so pull the antibody metadata after Wednesday 7 October and again at the freeze date.
3. Verify the 53 unverified items. Web-readable ones go to a worker. Data-dependent ones run on the node. The Teddymer training-id list is a Git LFS pointer of 133 bytes in the repository, so fetch the real file with `git lfs` or with `curl` from `media.githubusercontent.com`. The same pass covers the ML-set README, the PLAbDab and AbDb counts, and the 40% and 70% identity recount for the panel.
4. Curate, cluster and split, then run the leakage audit. The audit list is in `decision-list.md` section 5f.
5. Throughput profiling on `fox2`. 300 to 500 steps at crop lengths 300, 450 and 600, with and without triangle updates. Danil has to launch it, because the node is behind his VPN.
6. Maths, queued: the values for ML-01 to ML-04 as diffs, the two-threshold rule in Engine/07, a draft of Lean milestone M3 (conformal risk control on a finite grid), the Lean M1 rebuild on 4.34.1, and mining the monograph for proofs the Supplement needs. Lean cannot be installed in the cloud container, because its release and cache hosts are blocked. Danil's WSL has to compile.
7. Figures: redo the graphical abstract; build the panel plate from `panel25-verified.csv`; pilot `fig-01-campaign` as the second BioRender plate.
8. Prose: extend the style card with open-access Nature, ACS and Bioinformatics papers from the field. Only one of his own papers is in PubMed (NanoDeNovo, PMID 41096532). He needs to send the DOIs of the Russian ones.
9. Phase 2 after Phase 1 is complete: spec repair component by component, the scaling study, competitor runs on the panel, the terminal interface and the planner, the technical report and the article.

## 9. Servers and the terminal

### Who does what

Danil starts a Sonnet 5.5 session that manages his Warp panes. You run inside Warp with command-line access, `sudo` and his VPN and proxy routes. The Sonnet session plans and checks; you execute and report. Danil approves anything that changes state outside the plan.

### Machines

| Machine | What is known | What is not |
|---|---|---|
| CPU node (`user2-MS-7A64`) | Xeon Platinum 8368, 512 GB RAM, more than 2.5 TB of SSD, no GPU. Tailscale address 100.113.135.100. Reached over a jump host on his VDS. One 1 TB disk holds an unused Windows 10. A second 1 TB disk does not show in Linux. | Free space, disk layout, internet access, installed tools. The survey will tell. |
| GPU node `fox2` | Two A100-40GB, behind his VPN. `/mnt/fox2` is a laboratory CIFS share. His project Snöggo (github.com/danilkotelnikov/Snoggo) holds the details. It installs inside a private ext4 image on the share because CIFS cannot hold a Conda prefix. | Throughput (never measured), SLURM setup, walltime, whether outbound internet exists. Snöggo's install has a prefetch-only mode, which suggests the node may be offline. |
| 4 × A100-40GB | At HSE or the Orekhovich institute, behind Cisco AnyConnect and a proxy. Access still to be requested. | Everything else. |
| Google Cloud | Paid account, registered 5 October 2026. | Project, quotas, region. |

Training data should live in a few large shards on `fox2`, not millions of small files, since CIFS handles those badly. This is my judgement from Snöggo's notes and has not been measured.

What to ask for on the 4 × A100 node:

- How long a job may run. At least 7 days, or requeue support.
- Local scratch of 1 to 2 TB that is not CIFS, or the real storage throughput.
- Outbound internet, or a proxy for GitHub, Hugging Face, PyPI and conda.
- Apptainer.
- The SLURM account and partition names.
- The network link to the CPU node.

### Rules for the terminal

- Start read-only. Survey before you download. Check `df -h` before every large fetch.
- Log each command and its outcome to a plain text file outside the repository. Put no passwords or tokens in it.
- Fetch with resumable tools (`aria2c`, `rsync`, `curl -C -`). Record sizes and checksums next to each file.
- Never run `rm`, `mkfs`, `dd` to a device, or anything that formats, mounts read-write or repartitions without Danil's explicit yes. For cleanup, write a script and let him run it. The Windows disk and the hidden disk are read-only subjects until he decides otherwise.
- Do not paste credentials into prompts, files or logs. Two passwords for the CPU node were pasted into the Claude chat on 7 October. I did not copy them here or use them. Treat them as exposed: Danil should change them and move to SSH keys.
- Keep large outputs in files. Summarise them in the chat.
- Report numbers with their status: measured, retrieved, calculated or assumed.

### First hour

1. Run `node-survey.sh` on the CPU node. Send Danil the report.
2. From the survey, pick a download path with free space. Write the choice down.
3. Run the PDB mmCIF dry run: `rsync -n --stats --port=33444 -rlpt rsync.rcsb.org::ftp_data/structures/divided/mmCIF/ ./mmCIF`, with no files written.
4. Fetch the first-needed items from `decision-list.md` section 6a, in order, and stop at the first surprise.

## 10. A new task: free hosting for web MCP servers

Danil wants two memory and context servers, OpenViking and Hindsight, available as web-hosted MCP servers on a free provider. He wants them usable from Claude (as plugins or MCP connections), possibly inside Warp's agent, and set up so that scientific and coding work is divided sensibly between them.

What I read on 7 October, from the projects' own pages (retrieved):

- OpenViking (github.com/volcengine/OpenViking) calls itself an open-source context database for AI agents: one filesystem for knowledge, memory and skills. Its `/mcp` endpoint speaks Streamable HTTP with OAuth for Claude.ai and ChatGPT. The server starts with `openviking-server`.
- Hindsight (github.com/vectorize-io/hindsight) is an agent memory system with three operations: retain, recall and reflect. A self-hosted server listens on port 8888 and exposes an MCP endpoint per memory bank at `http://localhost:8888/mcp/{bank_id}/`. Its documentation names Claude Code, Codex and Cursor as clients.

What I have not read: what each server needs to run (database, embedding model, LLM key, memory), their licences, their current release state, and whether Warp's agent can connect to a remote MCP server with OAuth. Do not guess these. Read the pages.

What the free host must offer:

- A public HTTPS endpoint, so that cloud Claude sessions can reach it. Cloud sessions cannot reach his Tailscale network.
- Enough memory and disk for the server and its database.
- A tolerable sleep policy. A host that stops after fifteen minutes of silence makes memory feel broken.
- Terms that allow this use, and a way to sign up that works for a Russia-based user. This is a real constraint. Many Western providers reject Russian cards or add friction.
- A way to keep unpublished research out of reach. Memory about an unpublished paper should not sit on a stranger's disk without thought.

These are leads to check, and I recommend none of them, because I have not read their current terms. His own CPU node could be exposed through a tunnel (Tailscale Funnel or a Cloudflare Tunnel). The other leads are Cloudflare's free tier, Hugging Face Spaces with Docker, the Google Cloud free tier, Oracle Cloud's always-free tier, and the free plans of Render, Koyeb and Railway. A tunnel to his own node costs nothing and keeps the data on his disk. The price is that the node must stay up.

Questions I put to Danil, with no answers yet:

1. Which clients must reach these servers: Claude on the web and desktop, Claude Code sessions in the cloud, Warp's agent, you?
2. May memory about unpublished work sit on a third-party free host, or must it stay on his own machine?
3. What may OpenViking and Hindsight use for embeddings and language-model calls, and whose keys?
4. Is a host that sleeps when idle acceptable?
5. Which payment methods can he use to sign up for a provider (the paid Google account suggests at least one works)?
6. One shared memory for all his projects (Omniverso, Snöggo, QM, Miraeles, RNAv), or one bank per project?
7. Which Warp version and plan does he run, and has he already connected an MCP server there?

## 11. How to write here

Prose editing and a sound narrative are what Danil values most. The writing standard is called Omniverso prose. A skill with that name exists in the Claude sessions. You will not have it, so the rules are here.

**Register.** A laboratory notebook or a methods section. Precise terms, one idea per sentence, one claim with its evidence per paragraph. Open with the result or the object. A paragraph that begins "This section describes" is wrong. A sentence of the form "this is not X, it is Y" is wrong: say what the thing is.

**Measured envelope.** The project's own accepted text (227 files, measured 4 October) has a median sentence length of 17 words and a 90th percentile of 36. The median paragraph has three sentences. Passive voice runs about 14 per 100 sentences and hedging about 2.5. Danil's own paper (NanoDeNovo) runs longer: median 27 words, passive 43 per cent (Methods 68, Results 37, Discussion 22, Introduction 10), "we" in 21 per cent of sentences, about 4.7 numbers per 100 words. Match the document you are in.

**His voice.** Methods in past tense, passive for operations, "we" for decisions ("we empirically determined"). Software as name and version. Thresholds as symbols with units and a gloss ("the higher the better"). Hedges: possible, can, remain, may. Certainty words only after a stated criterion. An Introduction opens with a fact that carries a number and ends on one aim sentence, with no preview of results. Outcomes read "X out of Y", "from A to B", mean ± SD. Captions run panel by panel and end with one interpretive sentence.

**Words to avoid.** `robust`, `powerful`, `seamless`, `comprehensive`, `state-of-the-art`, `novel` as a bare claim, `crucial`, `landscape`, `moreover`, `importantly`, "taken together", "in conclusion". Process words such as falsifier, harness, receipt, ledger and "honest" stay out of reader-facing text. Never write sentences that announce candour.

**What reads as machine text.** Lists of three abstract nouns. Paired em dashes in every paragraph (he allows at most one dash per paragraph). Bold labels followed by colons throughout a paragraph. Rhetorical questions. Neat closing aphorisms. Every paragraph the same length. A confident tone over a gap in the evidence. Put in the number, the name, the date and the source instead. If a sentence would sound odd said aloud to a colleague across a desk, rewrite it.

**Numbers and sources.** Mark every quantity as observed, retrieved, assumed, calculated or simulated. Cite sources at the claim. Citations in the paper are Vancouver style, numbered in order of first appearance. Resolve every identifier against Crossref or arXiv before you write it. An identifier you could not resolve is a fabricated citation.

**Checking.** The repository has a prose guard: `python3 tooling/prose/prose_guard.py --json --min-severity warn <file>`. Errors are fixed before saving. Warnings are read and judged. A guard that fires on correct technical prose is a defect of the guard, so do not bend the text to it.

**Russian.** Standard literary Russian, established terms, no Anglicisms where a Russian term exists, no chains of genitives. The Russian profile of his papers has a median sentence of 19 words, "we" in about 3 per cent of sentences, and an Introduction of six to ten paragraphs that ends with "Цель работы...". Avoid "инновационный" and "прорыв".

**When you correct yourself.** Say it once, in the place it matters, with the right value. Do not apologise at length.

## 12. What I got wrong or left open

- I did not understand "Do the math first, girls will come later" at once. I started on the theorem work, stopped, and asked which maths he meant. He wanted everything except the servers.
- The first two graphical-abstract drafts contained scientific errors (a two-armed antibody for a VHH, invented residue codes in an icon). I caught them on inspection. The fix cost two generations, and the third draft is still not good enough.
- The worker for the mathematics deleted seven empty scratch files, against an explicit instruction. I also ran one `rm -rf` on two scratch folders that did not yet exist. Nothing real was lost, but both broke the rule on deletes.
- The Nature figure widths (89 and 183 mm) come from sources that quote the guide, not from the guide itself. Bioinformatics, ACS and Wiley text-size rules were not read.
- The original two-state model behind the zero-variance finding is not in the repository. The worker built its own models, and I checked on a third.
- The log N / log log N lower rate for residual resampling and the repaired bias constant in X1 are arguments, not full proofs.
- I have not read how OpenViking and Hindsight are deployed, only what their pages say they do.

## 13. Your first three moves

1. Read `HANDOFF.md` and `notes/research-findings.md` in the repository, then the tarball. Tell Danil what you understood in five sentences, in plain words, so he can correct you early.
2. Get the node connected and run the survey. Everything in Phase 1 waits on it.
3. Answer the seven questions in section 10 with him, then run the hosting search as a short, read-only task.

Danil prefers few files and short answers. When you are unsure, ask him one question at a time, offer two or three options and mark the one you would pick.
