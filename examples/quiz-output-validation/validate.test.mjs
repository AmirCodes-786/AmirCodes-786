import test from "node:test";
import assert from "node:assert/strict";
import { validateQuiz, reorderOptions } from "./validate.mjs";

const sample = () => ({
  prompt: "Which data structure follows FIFO?",
  options: ["Stack", "Queue", "Heap", "Tree"],
  answerIndex: 1
});
const batch = questions => JSON.stringify({ questions });

test("accepts valid JSON with an exact question count", () => {
  const q = sample();
  assert.deepEqual(validateQuiz(batch([q]), 1), [q]);
});
test("rejects non-JSON text", () => {
  assert.throws(() => validateQuiz("not JSON", 1), /valid JSON/);
});
test("rejects an invalid root object", () => {
  assert.throws(() => validateQuiz("null", 1), /questions array/);
});
test("rejects a short batch", () => {
  assert.throws(() => validateQuiz(batch([sample()]), 2), /count/);
});
test("rejects a missing prompt", () => {
  assert.throws(() => validateQuiz(batch([{ ...sample(), prompt: "" }]), 1), /question text/);
});
test("rejects a short option array", () => {
  assert.throws(() => validateQuiz(batch([{ ...sample(), options: ["Stack", "Queue"] }]), 1), /four nonempty/);
});
test("rejects equivalent options after normalization", () => {
  assert.throws(() => validateQuiz(batch([{ ...sample(), options: ["Stack", "Queue", " queue ", "Tree"] }]), 1), /duplicate options/);
});
test("rejects an out-of-range answer index", () => {
  assert.throws(() => validateQuiz(batch([{ ...sample(), answerIndex: 4 }]), 1), /answer index/);
});
test("rejects a string answer index instead of coercing", () => {
  assert.throws(() => validateQuiz(batch([{ ...sample(), answerIndex: "1" }]), 1), /answer index/);
});
test("rejects a duplicate prompt despite punctuation and case changes", () => {
  assert.throws(() => validateQuiz(batch([sample(), { ...sample(), prompt: "which data structure follows fifo!" }]), 2), /duplicate question/);
});
test("preserves the correct answer after every possible target position", () => {
  const q = validateQuiz(batch([sample()]), 1)[0];
  const original = structuredClone(q);
  for (let target = 0; target < 4; target++) {
    const order = [0, 2, 3];
    order.splice(target, 0, q.answerIndex);
    const reordered = reorderOptions(q, order);
    assert.equal(reordered.answerIndex, target);
    assert.equal(reordered.options[target], "Queue");
  }
  assert.deepEqual(q, original);
});
test("rejects a permutation with repeated or out-of-range indices", () => {
  assert.throws(() => reorderOptions(sample(), [0, 0, 2, 3]), /permutation/);
  assert.throws(() => reorderOptions(sample(), [0, 1, 2, 4]), /permutation/);
});
test("returns normalized objects without arbitrary model-supplied fields", () => {
  const result = validateQuiz(batch([{ ...sample(), prompt: "  " + sample().prompt, internal: "discard" }]), 1);
  assert.deepEqual(result, [sample()]);
});
