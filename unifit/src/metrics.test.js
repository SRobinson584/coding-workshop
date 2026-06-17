import {
  currentPeriod,
  employeesWithGaps,
  gapCount,
  isAttritionRisk,
  isHighPerformer,
  isPromotionCandidate,
  needsReview,
  skillDistribution,
  trainingProgress,
  trainingSummary,
  trendDeclining,
} from "./metrics";

const rev = (period, rating, on) => ({ review_period: period, rating, reviewed_on: on });
const skill = (cur, req) => ({ current_level: cur, required_level: req });

test("currentPeriod splits the year into halves", () => {
  expect(currentPeriod(new Date("2026-03-10"))).toBe("2026-H1");
  expect(currentPeriod(new Date("2026-09-10"))).toBe("2026-H2");
});

test("high performer requires latest rating >= 4", () => {
  expect(isHighPerformer([rev("2025-H1", 5, "2025-06-30")])).toBe(true);
  expect(isHighPerformer([rev("2025-H1", 3, "2025-06-30")])).toBe(false);
  expect(isHighPerformer([])).toBe(false);
});

test("promotion candidate = high performer with no skill gaps", () => {
  const reviews = [rev("2025-H1", 4, "2025-06-30")];
  expect(isPromotionCandidate(reviews, [skill(4, 4)])).toBe(true);
  expect(isPromotionCandidate(reviews, [skill(2, 4)])).toBe(false); // has a gap
});

test("attrition risk flags decline and low-rating-plus-gaps", () => {
  const declining = [rev("2024-H2", 5, "2024-12-20"), rev("2025-H1", 3, "2025-06-30")];
  expect(trendDeclining(declining)).toBe(true);
  expect(isAttritionRisk(declining, [])).toBe(true);
  // weak rating + 2 gaps
  expect(isAttritionRisk([rev("2025-H1", 3, "2025-06-30")], [skill(2, 4), skill(1, 3)])).toBe(true);
  // strong, no risk
  expect(isAttritionRisk([rev("2025-H1", 5, "2025-06-30")], [])).toBe(false);
});

test("gapCount and trainingProgress", () => {
  expect(gapCount([skill(2, 4), skill(4, 4), skill(1, 3)])).toBe(2);
  expect(trainingProgress([{ status: "completed" }, { status: "planned" }])).toEqual({
    completed: 1,
    total: 2,
    pct: 50,
  });
});

test("needsReview is true when no review exists for the period", () => {
  const reviews = [rev("2025-H1", 4, "2025-06-30")];
  expect(needsReview(reviews, "2026-H1")).toBe(true);
  expect(needsReview(reviews, "2025-H1")).toBe(false);
});

// ---- report aggregates ----
const sk = (n, cur, req) => ({ competency: { name: n }, current_level: cur, required_level: req });
const person = (id, skills = [], training = []) => ({
  employee: { id, first_name: `E${id}`, last_name: "x" },
  reviews: [],
  skills,
  training,
});

test("employeesWithGaps lists only people below a required level", () => {
  const people = [person(1, [sk("Python", 2, 4)]), person(2, [sk("Python", 4, 4)])];
  const result = employeesWithGaps(people);
  expect(result).toHaveLength(1);
  expect(result[0].employee.id).toBe(1);
  expect(result[0].gaps).toHaveLength(1);
});

test("trainingSummary counts statuses and completion rate", () => {
  const people = [
    person(1, [], [{ status: "completed" }, { status: "planned" }]),
    person(2, [], [{ status: "completed" }, { status: "in_progress" }]),
  ];
  expect(trainingSummary(people)).toEqual({
    total: 4, completed: 2, in_progress: 1, planned: 1, pct: 50,
  });
});

test("skillDistribution aggregates per competency", () => {
  const people = [
    person(1, [sk("Python", 2, 4), sk("Cloud", 3, 3)]),
    person(2, [sk("Python", 4, 4)]),
  ];
  const dist = skillDistribution(people);
  const python = dist.find((d) => d.name === "Python");
  expect(python.count).toBe(2);
  expect(python.avgCurrent).toBe(3); // (2 + 4) / 2
  expect(python.meeting).toBe(1); // only the level-4 one meets the target
  expect(python.gaps).toBe(1);
});
