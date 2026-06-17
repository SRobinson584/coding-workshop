import { api } from "./api";

beforeEach(() => {
  localStorage.clear();
});

afterEach(() => {
  jest.restoreAllMocks();
});

// Regression: a failed login (401 with no token present) must surface the
// server's actual message, not the generic "session expired" message.
test("failed login surfaces the server error message", async () => {
  global.fetch = jest.fn(() =>
    Promise.resolve({
      ok: false,
      status: 401,
      text: () => Promise.resolve(JSON.stringify({ detail: "Invalid email or password" })),
    })
  );
  await expect(api.login("x@y.com", "wrong")).rejects.toThrow("Invalid email or password");
});

// A 401 on an authenticated request (token present) clears the session.
test("401 on an authenticated request clears the stored session", async () => {
  localStorage.setItem("acme_token", "expired");
  localStorage.setItem("acme_role", "hr");
  global.fetch = jest.fn(() =>
    Promise.resolve({ ok: false, status: 401, text: () => Promise.resolve("{}") })
  );
  await expect(api.me()).rejects.toThrow(/session has expired/i);
  expect(localStorage.getItem("acme_token")).toBeNull();
});
