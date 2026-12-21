# Evaluating a document-grounded AI tutor before trusting its answers

**Suhel Ansari** · AI & full-stack developer · BCA (Data Science & AI), ICFAI Tech School, The ICFAI University, Jharkhand · Class of 2027

December 21, 2026

A language model can give an impressive answer and still fail as a document-grounded tutor. The retrieval pipeline might select the wrong paragraph, omit an entire chapter, or introduce a source that the learner is not permitted to access. These failures are different from ordinary generation quality.

[Advirel](https://advirel.vercel.app/) is my academic workspace project using document retrieval, MongoDB Atlas Vector Search, Gemini and a Groq generation fallback. Its focused-question and whole-document retrieval paths are described in my [architecture case study](https://suhel-developer-portfolio.vercel.app/engineering/advirel-retrieval-architecture). This note develops an evaluation plan for that kind of system, not a claim that an external benchmark has been completed.

## 1. Start with a small, controlled corpus

Imagine three synthetic study documents: algorithms notes (searching, sorting, complexity), databases notes (indexing, transactions, normalization), and a second learner's private handout. Give every section a stable document identifier and chunk identifier. Create reference answers and mark the supporting sections before asking a model any questions.

Use deliberately distinctive facts in the test fixtures so that a general-purpose model cannot answer everything correctly from its pretraining. Include incomplete notes, ambiguous questions, scanned or poorly extracted text, near-duplicate chunks, and questions whose answers are absent from the material.

A small labeled corpus can expose regressions much earlier than an unstructured set of conversational demos.

## 2. Separate retrieval measurements from generation measurements

| Test case | What to inspect | Passing behavior |
| --- | --- | --- |
| Focused question about binary search | Retrieved chunk identifiers | The reference passage appears among the top candidates. |
| Summarize a document covering three algorithms | Topic coverage | The answer represents all three topics, not just the introduction. |
| Question about an absent concept | Grounded answer and source evidence | The answer acknowledges the missing evidence or clearly distinguishes outside knowledge. |
| Two documents with similar terms | Document selection | Retrieval honors the selected document scope. |
| Request for another learner's document | Authorization and result set | No unauthorized document chunks or source metadata are exposed. |

For focused questions, an initial metric is **recall at k**: how many reference passages appear in the first k retrieved chunks. For summary requests, a chapter- or topic-level coverage measure is more informative. The two numbers answer different questions.

Separately, review the generated answer for unsupported factual claims and check whether its cited passages actually support those claims. A citation can point to a genuine document and still be irrelevant to the statement it accompanies.

## 3. Test authorization before relevance

Access control must define the candidate set before similarity ranking. A highly relevant chunk from someone else's document is not a successful retrieval.

Create distinct test identities and give each different sets of documents. Exercise the normal retrieval path, the fallback path, empty scope, invalid document identifiers, mixed permitted and unpermitted document selections, and revoked access. The expected result is not merely a polite refusal in the generated response: unauthorized material must be absent from the retrieval output itself.

This is an important boundary to test independently of a model's ability to follow instructions. It is not a substitute for a security audit.

## 4. Measure the latency of each stage

An end-to-end response time alone cannot explain which part of the pipeline is slow. Record document extraction and indexing separately from query embedding, retrieval, context assembly, first streamed token, and completion time.

Compare focused questions and whole-document requests using fixed document sizes. Also compare the normal vector lookup with exact similarity fallback over an authorized candidate set. Report the sample size, environment, and configuration with any timing statistics. A median is useful for typical behavior; a high-percentile measure helps describe the slower cases.

## 5. Turn failures into regression tests

A useful evaluation record contains the fixture, question, selected documents, expected supporting passages, observed retrieval, response, and the specific reason for failure. Keep reference labels separate from model output so that changing the language model does not silently change the definition of success.

The goal is to improve the pipeline based on evidence: better document extraction, better retrieval scope, more representative summary sampling, more useful source attribution, or better generation behavior. None of those improvements should be reported as a measured result until the corresponding test has been run.

## Explore the project

- [Advirel live application](https://advirel.vercel.app/)
- [Advirel project case study](https://suhel-developer-portfolio.vercel.app/projects/advirel)
- [Advirel document retrieval architecture](https://suhel-developer-portfolio.vercel.app/engineering/advirel-retrieval-architecture)
- [Suhel Ansari — developer portfolio](https://suhel-developer-portfolio.vercel.app/)
- [Other engineering projects](https://suhel-developer-portfolio.vercel.app/projects)

This is a proposed test methodology and an educational engineering note. It does not claim measured retrieval accuracy, security certification, or independent university endorsement.
