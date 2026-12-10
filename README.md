<a href="https://www.anshumanbuilds.dev">
  <img src="assets/banner.svg" width="100%" alt="Anshuman Singh: AI/ML engineer. LLM infrastructure, retrieval and agents, in Python and Rust." />
</a>

<p align="center">
  <a href="https://git.io/typing-svg"><img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=500&size=18&duration=2800&pause=900&color=5FBDBF&center=true&vCenter=true&width=640&lines=I+make+LLM+calls+cheap%2C+bounded+and+retryable;I+turn+messy+model+output+into+validated+data;I+build+knowledge+graphs+agents+can+reason+over;I+ship+Rust+cores+behind+Python+APIs" alt="Typing animation: I make LLM calls cheap, bounded and retryable; I turn messy model output into validated data; I build knowledge graphs agents can reason over; I ship Rust cores behind Python APIs" /></a>
</p>

<p align="center">
  <a href="https://www.anshumanbuilds.dev"><img src="https://img.shields.io/badge/anshumanbuilds.dev-07090c?style=for-the-badge&logo=vercel&logoColor=5fbdbf" alt="Portfolio" /></a>
  <a href="https://www.linkedin.com/in/anshuman2005/"><img src="https://img.shields.io/badge/LinkedIn-07090c?style=for-the-badge&logo=linkedin&logoColor=5fbdbf" alt="LinkedIn" /></a>
  <a href="https://www.anshumanbuilds.dev/resume.pdf"><img src="https://img.shields.io/badge/R%C3%A9sum%C3%A9-07090c?style=for-the-badge&logo=readdotcv&logoColor=f0a94e" alt="Résumé" /></a>
  <a href="https://discord.com/users/1374714895249178695"><img src="https://img.shields.io/badge/Discord-07090c?style=for-the-badge&logo=discord&logoColor=5fbdbf" alt="Discord" /></a>
</p>

B.Tech undergrad at **IIITDM Jabalpur**. I build the engineering around language models: the caching, budgets, parsing and retrieval that decide whether an LLM feature survives production. Most of it ships as small, tested libraries with a Rust core and a Python API.

<details>
<summary><b><code>$ whoami --verbose</code></b></summary>
<br/>

```python
class Anshuman:
    studying   = "B.Tech, IIITDM Jabalpur"
    builds     = ["LLM infrastructure", "retrieval & GraphRAG", "agents"]
    languages  = {"daily": ["Python", "Rust"], "web": ["TypeScript"]}
    close_at_hand = ["LangGraph", "Neo4j", "FastAPI", "Qdrant"]
    shipped    = ["llm-parry", "llm-beacon"]  # both on PyPI
    previously = "Software development intern, Kalp Intelligence (summer 2026)"
    won        = "CYHI Hackathon: team recommendation engine"
    looking_for = "AI/ML engineering internship"
```

</details>

## What I can build

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/capabilities-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/capabilities-light.svg" />
  <img src="assets/capabilities-dark.svg" width="100%" alt="Six abilities, each wired to the repositories that prove it: LLM infrastructure (parry, beacon); retrieval and GraphRAG (git-GRAPH, Nsure_graph_AI); multi-agent systems (SEARCHOps, blog-BRAIN-AI); Rust cores behind Python APIs (beacon, parry); Indic speech and language (Indie-VOICE, Bharat_Translate); AI products end to end (MetaForge, WAREOps)." />
</picture>

<sub>Every ability on the map names the repositories that prove it. Below, two of them run live.</sub>

## Watch it work

<a href="https://github.com/IND-Anshuman/parry">
  <img src="assets/terminal.svg" width="100%" alt="Terminal, two scenes. parry: one added line caches, budgets, rate-limits and retries an OpenAI call. beacon: JSON extracted from a chatty model reply; malformed output and schema violations fail loudly with exact positions." />
</a>

<table>
<tr>
<td width="50%" valign="top">

### [parry](https://github.com/IND-Anshuman/parry)

Caching, per-model rate limits, cost tracking, budgets and retries in front of the SDKs you already use. Nothing to configure, no call site to rewrite.

```python
import parry
parry.install()  # the only line you add
```

<a href="https://pypi.org/project/llm-parry/"><img src="https://img.shields.io/pypi/v/llm-parry?style=flat-square&color=5fbdbf&labelColor=07090c&label=pypi" alt="PyPI version" /></a>
<a href="https://pypi.org/project/llm-parry/"><img src="https://img.shields.io/pypi/dm/llm-parry?style=flat-square&color=f0a94e&labelColor=07090c" alt="Monthly downloads" /></a>
<a href="https://www.anshumanbuilds.dev/parry/"><img src="https://img.shields.io/badge/docs-read-5fbdbf?style=flat-square&labelColor=07090c" alt="Docs" /></a>

</td>
<td width="50%" valign="top">

### [beacon](https://github.com/IND-Anshuman/beacon)

Deterministic, tested building blocks for AI pipelines: JSON extraction, tool-call parsing, schema validation, PII redaction, retry classification and snapshot testing. Rust core, Python API.

```python
from beacon import extract_json, validate_schema
```

<a href="https://pypi.org/project/llm-beacon/"><img src="https://img.shields.io/pypi/v/llm-beacon?style=flat-square&color=5fbdbf&labelColor=07090c&label=pypi" alt="PyPI version" /></a>
<a href="https://pypi.org/project/llm-beacon/"><img src="https://img.shields.io/pypi/dm/llm-beacon?style=flat-square&color=f0a94e&labelColor=07090c" alt="Monthly downloads" /></a>
<a href="https://www.anshumanbuilds.dev/beacon/playground/"><img src="https://img.shields.io/badge/playground-try_it-5fbdbf?style=flat-square&labelColor=07090c" alt="Playground" /></a>

</td>
</tr>
</table>

<details>
<summary><b>What parry does to every call</b> (traced from <a href="https://github.com/IND-Anshuman/parry/blob/main/python/parry/_core.py"><code>_core.py</code></a>)</summary>
<br/>

```mermaid
flowchart LR
    A([your SDK call]) --> B{cached?}
    B -- hit --> Z([response, $0])
    B -- miss --> C{fits the budget?}
    C -- no --> X([BudgetExceeded, before anything is sent])
    C -- yes --> D[wait for the model's rate limit]
    D --> E[pick an API key from the ring]
    E --> F[[provider]]
    F -- transient error --> G[back off] --> D
    F -- ok --> H[record cost, store in cache] --> Y([response])
```

</details>

## Latest

<!-- LATEST:START -->
<table><tr><td width="33%" valign="top"><b>Latest releases</b><br/><br/><a href="https://pypi.org/project/llm-parry/1.0.0/"><b>parry</b> 1.0.0</a> · 10 Dec 2026<br/><br/><a href="https://pypi.org/project/llm-beacon/2.0.0/"><b>beacon</b> 2.0.0</a> · 10 Dec 2026<br/><br/><a href="https://pypi.org/project/llm-beacon/0.3.0/"><b>beacon</b> 0.3.0</a> · 05 Nov 2026<br/><br/><a href="https://pypi.org/project/llm-parry/0.2.0/"><b>parry</b> 0.2.0</a> · 03 Nov 2026</td><td width="33%" valign="top"><b>Merged upstream</b><br/><br/><a href="https://github.com/pgmpy/pgmpy/pull/3719">Remove deprecated pandas argument "inplace" from .d…</a><br/><sub>pgmpy/pgmpy · 20 Nov 2026</sub><br/><br/><a href="https://github.com/arjun7n9s/Verge/pull/1">Added a basic frontend skeleton</a><br/><sub>arjun7n9s/Verge · 06 Jul 2026</sub><br/><br/><a href="https://github.com/arjun7n9s/Wadla-Hackathon/pull/1">Add .gitignore file for Python project</a><br/><sub>arjun7n9s/Wadla-Hackathon · 18 Dec 2025</sub><br/><br/><a href="https://github.com/abhay-006/BHASHASETU/pull/1">making backend structure</a><br/><sub>abhay-006/BHASHASETU · 14 Oct 2025</sub></td><td width="33%" valign="top"><b>Recently pushed</b><br/><br/><a href="https://github.com/IND-Anshuman/beacon"><b>beacon</b></a><br/><sub>Python · 10 Dec 2026</sub><br/><br/><a href="https://github.com/IND-Anshuman/parry"><b>parry</b></a><br/><sub>Python · 10 Dec 2026</sub><br/><br/><a href="https://github.com/IND-Anshuman/when-eiip-goes-blind"><b>when-eiip-goes-blind</b></a><br/><sub>Python · 02 Dec 2026</sub><br/><br/><a href="https://github.com/IND-Anshuman/Resolve"><b>Resolve</b></a><br/><sub>TypeScript · 10 Nov 2026</sub></td></tr></table>
<!-- LATEST:END -->

## Also built

| Project | Ability it proves | What it does |
|---|---|---|
| [**git-GRAPH**](https://github.com/IND-Anshuman/git-GRAPH) | Retrieval & GraphRAG | Parses a Git repository into a temporal knowledge graph of code entities, tracks how they evolve, and answers agentic questions over the codebase. |
| [**SEARCHOps**](https://github.com/IND-Anshuman/SEARCHOps) | Multi-agent systems | Technology-intelligence platform: specialised agents on LangGraph research the web, build a knowledge graph and write reports. FastAPI, PostgreSQL, Redis, Qdrant, Neo4j. |
| [**MetaForge**](https://github.com/IND-Anshuman/MetaForge) | AI products, end to end | One video upload becomes captions, moderation verdicts, SEO metadata, translations and dubbed voiceovers, behind a safety gate that blocks flagged content first. |
| [**Nsure_graph_AI**](https://github.com/IND-Anshuman/Nsure_graph_AI) | Retrieval & GraphRAG | GraphRAG: retrieval over a knowledge graph instead of flat chunks. |
| [**Indie-VOICE**](https://github.com/IND-Anshuman/Indie-VOICE) | Indic speech | Speech generation for 22+ Indian languages, built on Indic Parler-TTS. |
| [**Bharat_Translate**](https://github.com/IND-Anshuman/Bharat_Translate) | Indic language | Translates code-mixed and romanised Indic text (Hinglish, Tanglish) with transliteration, confidence scoring and an LLM fallback. |

**Upstream:** merged into [pgmpy](https://github.com/pgmpy/pgmpy/pull/3719), the Python toolkit for causal and probabilistic reasoning.

## Toolbox

<p>
  <img src="https://img.shields.io/badge/Python-07090c?style=flat-square&logo=python&logoColor=5fbdbf" alt="Python" />
  <img src="https://img.shields.io/badge/Rust-07090c?style=flat-square&logo=rust&logoColor=f0a94e" alt="Rust" />
  <img src="https://img.shields.io/badge/TypeScript-07090c?style=flat-square&logo=typescript&logoColor=5fbdbf" alt="TypeScript" />
  <img src="https://img.shields.io/badge/PyTorch-07090c?style=flat-square&logo=pytorch&logoColor=f0a94e" alt="PyTorch" />
  <img src="https://img.shields.io/badge/LangGraph-07090c?style=flat-square&logo=langgraph&logoColor=5fbdbf" alt="LangGraph" />
  <img src="https://img.shields.io/badge/FastAPI-07090c?style=flat-square&logo=fastapi&logoColor=5fbdbf" alt="FastAPI" />
  <img src="https://img.shields.io/badge/PostgreSQL-07090c?style=flat-square&logo=postgresql&logoColor=5fbdbf" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Redis-07090c?style=flat-square&logo=redis&logoColor=f0a94e" alt="Redis" />
  <img src="https://img.shields.io/badge/Qdrant-07090c?style=flat-square&logo=qdrant&logoColor=f0a94e" alt="Qdrant" />
  <img src="https://img.shields.io/badge/Neo4j-07090c?style=flat-square&logo=neo4j&logoColor=5fbdbf" alt="Neo4j" />
  <img src="https://img.shields.io/badge/Docker-07090c?style=flat-square&logo=docker&logoColor=5fbdbf" alt="Docker" />
  <img src="https://img.shields.io/badge/Next.js-07090c?style=flat-square&logo=nextdotjs&logoColor=e8eef2" alt="Next.js" />
</p>

## By the numbers

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stats-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg" />
  <img src="assets/stats-dark.svg" width="100%" alt="Contributions, commits, PyPI downloads, merged pull requests and top languages. Refreshed daily." />
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/skyline-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/skyline-light.svg" />
  <img src="assets/skyline-dark.svg" width="100%" alt="3D skyline of the last year of contributions, one tower per day, with streaks and the busiest day." />
</picture>

<details>
<summary><b>🐍 Feed the year to the snake</b></summary>
<br/>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/IND-Anshuman/IND-Anshuman/output/snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/IND-Anshuman/IND-Anshuman/output/snake.svg" />
  <img src="https://raw.githubusercontent.com/IND-Anshuman/IND-Anshuman/output/snake-dark.svg" width="100%" alt="A snake eating the last year of contributions" />
</picture>

</details>

<p align="center">
  <sub>Stats are drawn by <a href="scripts/build_stats.py">a small script</a> from the GitHub and PyPI APIs, refreshed every day by GitHub Actions.</sub><br/>
  <img src="https://komarev.com/ghpvc/?username=IND-Anshuman&style=flat-square&color=5fbdbf&label=profile+views" alt="Profile views" />
</p>
