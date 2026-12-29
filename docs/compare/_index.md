# Comparisons

Checked on 2026-12-27, against version 1.1.1 of kagent and 1.5.1 of GitHub Spec Kit. The any-rag page was checked on 2026-12-29, against version 1.1.0 of RAGFlow, 6.0.4 of Onyx and 1.5.8 of LightRAG.

Three pages put one of the any projects next to tools you may already know. Each one says first who should pick the other tool.

| Page | Pick the other when | Pick ours when |
|---|---|---|
| [kagent and the session operator](kagent.md) | you want several kinds of agents, a web interface, approvals or a project with a community | you run Claude Code only, and want each session as one Kubernetes object with its own pod |
| [RAGFlow, Onyx, LightRAG and any-rag](rag.md) | you have PDFs, many sources, or want written answers | your knowledge is Markdown and agents should search it |
| [GitHub Spec Kit and any-sdd](spec-driven.md) | you want specs as files next to the code | several agents and people share plans, questions and approvals |

## How these pages are made

- What we say about another product was read in its own repository on the dates above. Each row links to that source.
- What we could not confirm there is left out.
- We did not install the other products side by side with ours, and we publish no speed or quality numbers against them.
- Versions move. When a page is older than the release you look at, trust the release.

Something wrong or out of date? [Open an issue](https://github.com/damnedmaker/any-stack-docs/issues) with a link to the source, and we correct the page.
