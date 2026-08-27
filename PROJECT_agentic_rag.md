# Agentic RAG Project — Build Plan

_Companion to `GAPS.md`. Written 27 August 2026._

---

## Why this project exists

Across 39 job descriptions (20 tailored, 19 scanned) the same handful of gaps
keep appearing, and one build closes almost all of them at once. This is not a
portfolio piece for its own sake. It is the cheapest path from where the CV is
now to the roles in the Tier A and Tier B lists.

**Gaps this closes, with how often each was named:**

| Gap | Frequency |
|---|---|
| Agents / agentic workflows | 9 of 19 |
| A cloud with something deployed on it | 7 of 19 |
| RAG | 5 of 19 |
| LangChain / LangGraph family | 5 of 19 |
| CI/CD | 4 of 19 |
| LLM provider APIs | 3 of 19 |
| Vector databases | 2 of 19 |
| LLM evaluation tooling **by name** | your strongest skill, currently unnameable |
| Public, linkable artifacts | scored at three employers, absent everywhere |

Nothing else available to you has that ratio.

---

## The narrative this project must produce

This matters more than any individual technology, so decide it before you start.

The most valuable thing you own professionally is the Canon decision: you built
the deterministic pipeline first, measured the language model against it, and
kept the model only where it earned its place. Every strong cover letter in the
last month has been built on that sentence.

**This project should reproduce that decision deliberately.** Build the dumb
version first, build the evaluation second, and add the agent only where the
numbers justify it. If the agent turns out to beat naive retrieval on some
question types and not others, that finding *is* the write-up, and it is far
more interesting than another demo that works.

Design the phases so that outcome is possible. A project that cannot produce a
negative result cannot produce a credible positive one.

---

## Choosing a domain

**The one criterion that matters: can you build a gold-standard question set
with known correct answers?** Everything else is preference. Without checkable
ground truth there is no evaluation, and evaluation is the entire point of this
project for you specifically. Rule out any corpus where you cannot write 50 to
100 questions and know, independently, what the right answer is.

Secondary criterion: does the domain double as a career asset in one of your
target tracks?

### Options

**1. Technical or field-service documentation.** Equipment manuals, fault
codes, maintenance procedures, troubleshooting guides.
*Strongest option.* It mirrors Canon almost exactly, which means the project
extends your best story rather than sitting beside it. Ground truth is
naturally checkable because procedures have correct answers. Sells directly to
FDE, industrial and enterprise roles. Public corpora exist for machinery,
avionics, automotive and consumer hardware.

**2. Regulated or life sciences documents.** Clinical guidelines, drug labels,
regulatory filings, standards documents.
Ties to the ZS life sciences sector and to Philips-type employers. Ground truth
is excellent because these documents are written to be unambiguous. Slightly
heavier reading load, and use only public sources.

**3. Energy, climate and sustainability reporting.** Emissions methodologies,
grid data documentation, CSRD or GHG Protocol standards.
Directly relevant to both Enjins roles, which are climate and energy focused.
Would let you open an interview with "I built this on your domain". Ground
truth is good, since the standards documents are written to be precise.

**4. Financial filings.** Annual reports, 10-Ks, prospectuses, earnings
transcripts.
Bridges toward the quant track and toward Text2SQL, which Databricks names
explicitly. Numbers in tables make ground truth easy to verify. The space is
crowded with demos, so your differentiation has to come from the evaluation
rather than from the idea.

**5. Your own job search.** The 19 job descriptions, `GAPS.md`, the 20 tailored
applications, your CV.
Genuinely useful to you, instantly legible in an interview, and you own the
corpus already. Reads as initiative rather than as a toy. Weakest ground truth
of the six, because "is this a good fit" is a judgement rather than a fact, so
it would need careful hand-labelling.

**6. Open source project documentation.** Docs plus issues plus discussions for
one large project.
Free, legal, and it creates a natural path to an actual upstream contribution,
which closes a separate tracked gap. Most generic of the six.

### Recommendation

**Option 1, Option 3, or Option 4.** Option 1 if you want maximum continuity
with the Canon story and the broadest employer appeal. Option 3 if you want
to aim squarely at the Enjins roles. Option 4 if you want the easiest ground
truth — numbers in tables are objectively checkable, which makes the gold set
faster to write and harder to argue with. The "crowded space" objection is
real but weak: your differentiation is the evaluation methodology, not the
domain, and that holds regardless of how many other RAG-over-10K demos exist.

Pick one and do not hedge across two corpora.

---

## Phases

Each phase has a goal, a definition of what exists at the end, and a gate you
must pass before moving on. Do not skip a gate because the next phase looks
more interesting.

### Phase 0 — Corpus and gold set

**Goal.** Have something to measure against before anything is built.

**Exists at the end.** A cleaned document corpus of meaningful size, and a
question set of **at least 40** items (grow toward 80+ as the project
matures) with reference answers and the source passage each answer comes
from. Include deliberate variety: simple factual lookups, questions needing
two or more documents, questions with no answer in the corpus, and ambiguous
questions. Tag each question with its type so you can slice scores later.

**Time budget warning.** This phase is the critical path and the most likely
stall point. Writing good questions with verifiable answers is tedious. Do
not rush it — everything downstream is worthless if the gold set is weak.
Budget two to three focused sessions for this alone, and treat the first 40
as the gate rather than waiting for 100.

**Gate.** You can hand the question set to someone else and they can grade an
answer without asking you what counts as correct. If they cannot, the set is
not finished.

> The unanswerable questions matter as much as the answerable ones. Systems
> that never say they do not know fail in production, and knowing your refusal
> rate is a genuine differentiator.

### Phase 1 — Baseline retrieval, no agent, no cleverness

**Goal.** Establish the dumb version that everything later must beat.

**Exists at the end.** Chunked and embedded corpus in a vector store, plain
similarity search, single model call to answer from retrieved context. Plus a
second, even simpler baseline such as keyword search, so you have two reference
points rather than one.

**Gate.** It runs end to end across the full question set and produces answers
you have not yet scored.

### Phase 2 — Evaluation harness

**Goal.** This is the phase that makes the project yours. Build it before the
agent exists, not after.

**Exists at the end.** An automated harness that scores any version of the
system against the gold set and produces a comparable number. It must measure
retrieval quality and answer quality separately, because they fail for
different reasons and conflating them hides the cause. Traces of every run must
be inspectable afterwards.

**Name the tools now.** Ragas for retrieval and generation metrics (context
precision, context recall, faithfulness, answer correctness). Phoenix or
LangSmith for tracing — pick one, not both. Naming these tools is a specific
gap in the ledger, and deferring the choice is how you end up hand-rolling a
scorer at 2 am.

**Gate.** You can run one command, get scores for both baselines, and explain
what each number means and how much run-to-run variance it carries. Report
uncertainty, not point estimates, exactly as you did in your research.

### Phase 3 — Retrieval improvements, measured one at a time

**Goal.** Find out which retrieval refinements actually pay.

**Exists at the end.** Two or three improvements attempted, each measured
independently against the Phase 1 baseline. Keep what wins, document what did
not, and delete the losers from the codebase.

**Gate.** For every change, a number showing whether it helped, hurt, or landed
inside the noise. "It felt better" is not a result.

### Phase 4 — The agent layer

**Goal.** Add planning and tool use, and find out where they beat plain
retrieval.

**Exists at the end.** An agent that decides what to do rather than following a
fixed path: it plans, calls at least two distinct tools, can retrieve more than
once when the first attempt is insufficient, and has an explicit stopping
condition. One tool should be something other than search, so that tool use is
real rather than nominal.

Build it on LangGraph — it is the most commonly named orchestration framework
in the gap analysis, so the CV line is credible. Be honest with yourself that
this is a CV-driven choice: a single agent with two tools barely needs a
framework, and you could do it with a while loop. The framework earns its
place only if the agent has branching logic or recoverable failures; if it
does not, keep the LangGraph footprint minimal rather than inventing
complexity to justify the dependency. Read enough of one alternative (e.g.
CrewAI or a plain tool-calling loop) to compare them out loud in an interview.

**Gate.** The agent is scored on the same gold set as the baselines, and you
can say precisely which question types it improves and which it does not. If it
loses on simple lookups while winning on multi-document questions, that is a
finding, not a failure. Record cost and latency per question as well: an agent
that wins on accuracy and loses badly on both is a real engineering trade-off,
and enterprises care about it.

### Phase 5 — Make it a service

**Goal.** Turn a script into something someone else can call, with enough
observability to debug wrong answers after the fact.

**Exists at the end.** A sync FastAPI app that takes a question and returns an
answer with its retrieved sources and a confidence indicator. Structured
logging of every request: query, retrieved chunks, model response, scores.
One provider, one model — compare alternatives in the write-up, not in an
adapter layer.

**Gate.** Someone else can call it, and when it returns a wrong answer you can
reconstruct why from the logs alone.

> Do not build: a caching layer (let Phase 4 cost numbers justify it first),
> async (sync is fine, nobody will ask), or a provider-swap interface (one
> provider used well beats an abstraction used once).

### Phase 6 — Deploy and automate

**Goal.** Close the cloud and CI gaps with something real.

**Exists at the end.** One Dockerfile, deployed on **one** cloud (GCP Cloud
Run or AWS App Runner — whichever you have credits for), with GitHub Actions
running pytest and the eval suite on every push. A regression in answer
quality fails the build the same way a broken test does. No Kubernetes, no
Terraform, no multi-environment setup.

**Gate.** A push triggers the pipeline, the pipeline runs the evals, and a
deliberate quality regression is caught automatically.

> Evaluation in CI is the part almost nobody does. It converts "I care about
> evaluation" from a claim into infrastructure, and it is the single most
> interview-worthy detail in the whole project.

### Phase 7 — Write it up

**Goal.** Make the work legible to someone who will never run it.

**Exists at the end.** A public repository with an honest README, and a short
write-up covering the problem, the baseline, what the evaluation measured, what
each change did to the numbers, what did not work, and what the cost and
latency trade-offs were. Include at least one chart.

**Gate.** A stranger can read it in ten minutes and understand what you
measured and what you concluded. State clearly what the system still gets
wrong.

---

## Evaluation and validation, as a cross-cutting concern

This section is the reason the project is worth building. Everything above
serves it.

**Always compare against something dumber.** Every claim of improvement is
relative to a baseline you also ran. This is the discipline that produced your
Canon story and it should be visible in every result you report.

**Separate retrieval from generation.** A wrong answer is either a retrieval
failure or a generation failure, and the fix differs. Measure both.

**Report uncertainty.** You already know how to do this from your research.
Point estimates on a 60-question set are noise. Give intervals, and be explicit
about how many runs they come from.

**Measure refusals.** Track how often the system says it does not know, and how
often it should have. Confident wrong answers are the failure mode enterprises
actually fear.

**Track cost and latency alongside accuracy.** A configuration that is two
percent better and four times more expensive is usually the wrong choice, and
being the person who noticed is the point.

**Keep every run.** Traces, scores, configuration. The comparison across
versions is the story, and you cannot reconstruct it later from memory.

---

## Cost budget for evaluation runs

Budget this before Phase 2, not after. The maths:

- **Per eval run:** ~60 questions × retrieval + model call ≈ a few cents to a
  dollar depending on the model.
- **But you need multiple runs** for variance estimation, across multiple
  configs (baseline, each retrieval tweak, agent). Conservatively: 5 configs ×
  3 runs × 60 questions = 900 model calls per round of comparison.
- **LLM-as-judge scoring** (Ragas faithfulness, answer correctness) adds a
  second model call per question per metric. This can double or triple the
  per-run cost.
- **Budget:** set a hard cap (e.g. $30–50 for the whole project) and track
  spend per phase. Use a cheap model for scoring where Ragas allows it. If
  costs surprise you, cut the question set to 40 before cutting runs — variance
  estimation matters more than a larger n with one run each.

---

## Scope discipline

The failure mode here is building four impressive things badly instead of one
thing properly. These gaps close on depth, not breadth.

**Do not** build a polished frontend, support multiple corpora, add a second
agent framework for comparison, fine-tune a model, or optimise anything before
you have measured it. If a phase gate is failing, fix that rather than starting
the next phase.

**One corpus. One cloud. One orchestration framework. One good write-up.**

---

## When to stop

Stop when the Phase 6 gate passes and the write-up is public. At that point,
reapply to Databricks AI FDE (req CSQ427R332), apply to Team Rockstars, and
tell me: the base CV should be rewritten around this project rather than around
the four existing ones, and several of the tailored applications get materially
stronger.

**Do not wait for any of this before applying to the Tier A three** — Enjins
FDE, ML6 Unum, and Enjins AI Engineer. Those are competitive with the CV as it
stands today.
