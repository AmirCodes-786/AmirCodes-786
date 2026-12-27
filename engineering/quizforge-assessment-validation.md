# Making AI-generated quizzes reliable enough to use: QuizForge AI

**Project:** QuizForge AI, developed by Suhel Ansari, BCA (Data Science & Artificial Intelligence), The ICFAI University, Jharkhand (2024–2027).  
**Published:** 28 December 2026.

[Live product](https://suhel-ai-quiz.vercel.app/) · [Project overview](https://suhel-ai-quiz.vercel.app/about.html) · [Engineering case study](https://suhel-developer-portfolio.vercel.app/projects/ai-quiz-generator)

## Why valid JSON is not enough

An AI model can return a syntactically valid response that contains repeated questions, ambiguous choices or a correct-answer index that no longer matches the displayed choices. In a learning application, these failures affect scoring and learner feedback directly. Treating the result as an untrusted data structure makes the problem tractable.

QuizForge AI is an assessment and active-recall platform designed around user-supplied learning material. Its server-side generation workflow checks the amount of supplied study content, generates a requested assessment in batches when appropriate, cleans and validates questions, merges valid results while checking for repetition, and attempts to fill missing questions. A result that remains below the requested valid question count is rejected with an actionable error. The generation workflow also includes provider fallback and post-generation answer-position processing. This description summarizes the reviewed project behavior without releasing the private implementation.

## Three separate checks

| Boundary | What should be checked | What it does not prove |
| --- | --- | --- |
| Parsing | Response is valid JSON; an array exists | The questions are useful or accurate |
| Structural validation | Expected count, non-empty text, distinct options, valid answer index, no exact normalized duplicate prompts | The marked answer is factually correct |
| Learning quality | Questions cover relevant source concepts and explanations match evidence | Full learning outcomes or formal accreditation |

The model response must not become the scoring authority merely because it parsed successfully. Reject or repair invalid records before saving, then validate again after any option-position changes. In an authenticated assessment, retain the answer key server-side during the attempt and return only the fields needed to display the question. Reveal feedback at the intended stage.

## A reproducible reference example

The public [validation example](../examples/quiz-output-validation/validate.mjs) is a deliberately small, dependency-free JavaScript demonstration prepared with AI assistance for this engineering note. It uses synthetic questions; it is **not the private QuizForge production source or a benchmark of the live service**.

Its input contract is a JSON object containing a questions array. Each question has a prompt, four options, and a zero-based integer answer index. The example rejects incomplete batches, invalid indexes and normalized duplicate prompts or choices. It also shows how an explicit option permutation can preserve the correct answer index. No API key, AI provider, network request, or personal study data is needed.

Run the demonstration tests from the public project directory with Node.js 20 or later:

```bash
node --test examples/quiz-output-validation/validate.test.mjs
```

[Read the test cases](../examples/quiz-output-validation/validate.test.mjs).

**Verification on 28 December 2026:** 13 tests passed, 0 failed. These are tests of the small standalone reference example, not measurements of production reliability, quiz accuracy, latency, or user volume.

| Example case | Expected behavior |
| --- | --- |
| Correct JSON with an exact matching count | Accept the batch |
| Missing questions or invalid JSON | Reject |
| Duplicate options or question wording | Reject |
| Out-of-range or non-integer correct index | Reject |
| Reorder options into each of the four target positions | Preserve the same correct answer |
| Repeated or invalid permutation indices | Reject |
| Arbitrary fields not in the input contract | Discard |

## Remaining engineering questions

Structural checks only catch a subset of failures. Normalization is a heuristic: punctuation can carry meaning in a programming question, and paraphrases may escape exact-match deduplication. A more comprehensive evaluation can compare answer explanations with the source, measure topic coverage, assess distractor plausibility, and report human-reviewed factual accuracy on an agreed test set. For high-stakes use, educator review is important. Model retries also have latency and cost implications; retry budgets should remain bounded and observable.

The engineering outcome is a clear separation between generation, structural checks, answer presentation and learning-quality evaluation. This makes each boundary easier to test without claiming that validation eliminates model hallucinations.

## Explore Suhel's projects

- [Developer portfolio](https://suhel-developer-portfolio.vercel.app/)
- [Public project directory](../PROJECTS.md)
- [QuizForge AI live demo](https://suhel-ai-quiz.vercel.app/)
- [LinkedIn](https://www.linkedin.com/in/suhel-ansari-2a932224b)
