// Standalone illustration using synthetic data. Not QuizForge production code.
const canonical = value => value.normalize("NFKC").trim().toLowerCase().replace(/[\p{P}\p{Z}\s]+/gu, " ");
const isObject = value => value !== null && typeof value === "object" && !Array.isArray(value);
const nonempty = value => typeof value === "string" && value.trim().length > 0;

/**
 * Accept only a complete batch of four-choice questions with a valid answer index.
 * Reject the whole batch instead of returning an incomplete or ambiguous assessment.
 */
export function validateQuiz(raw, expectedCount) {
  if (!Number.isInteger(expectedCount) || expectedCount < 1) {
    throw new TypeError("Expected a positive integer question count");
  }
  let parsed;
  try {
    parsed = JSON.parse(raw);
  } catch {
    throw new TypeError("Model output must be valid JSON");
  }
  if (!isObject(parsed) || !Array.isArray(parsed.questions)) {
    throw new TypeError("Expected a questions array");
  }
  if (parsed.questions.length !== expectedCount) {
    throw new RangeError("Question count does not match the request");
  }
  const seen = new Set();
  return parsed.questions.map((item, i) => {
    const label = "Question " + (i + 1);
    if (!isObject(item) || !nonempty(item.prompt)) {
      throw new TypeError(label + ": missing question text");
    }
    if (!Array.isArray(item.options) || item.options.length !== 4 || !item.options.every(nonempty)) {
      throw new TypeError(label + ": expected four nonempty options");
    }
    if (!Number.isInteger(item.answerIndex) || item.answerIndex < 0 || item.answerIndex >= item.options.length) {
      throw new RangeError(label + ": invalid answer index");
    }
    const questionKey = canonical(item.prompt).trim();
    if (!questionKey || seen.has(questionKey)) {
      throw new TypeError(label + ": empty or duplicate question");
    }
    seen.add(questionKey);
    const keys = item.options.map(option => canonical(option).trim());
    if (keys.some(key => !key) || new Set(keys).size !== keys.length) {
      throw new TypeError(label + ": empty or duplicate options");
    }
    return {
      prompt: item.prompt.trim(),
      options: item.options.map(option => option.trim()),
      answerIndex: item.answerIndex
    };
  });
}

/**
 * Apply an explicitly supplied permutation. Recalculate the correct index from the
 * original position, not from a second model call. Only use server-side for scoring.
 */
export function reorderOptions(question, order) {
  if (!isObject(question) || !Array.isArray(question.options) ||
      !Number.isInteger(question.answerIndex) || question.answerIndex < 0 ||
      question.answerIndex >= question.options.length ||
      !Array.isArray(order) || order.length !== question.options.length ||
      new Set(order).size !== order.length ||
      order.some(index => !Number.isInteger(index) || index < 0 || index >= question.options.length)) {
    throw new TypeError("Expected a valid question and permutation of its option indices");
  }
  return {
    ...question,
    options: order.map(index => question.options[index]),
    answerIndex: order.indexOf(question.answerIndex)
  };
}
