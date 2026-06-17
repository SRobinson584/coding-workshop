import { render, screen } from '@testing-library/react';
import App from './App';

function mockFetch(meUser) {
  global.fetch = jest.fn((url) => {
    if (typeof url === 'string' && url.includes('/api/auth/me')) {
      return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(meUser) });
    }
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve([]) });
  });
}

beforeEach(() => {
  localStorage.clear();
  window.history.pushState({}, '', '/');
});

afterEach(() => {
  jest.restoreAllMocks();
});

test('signed-out users are redirected to the login page', async () => {
  mockFetch(null);
  window.history.pushState({}, '', '/dashboard/hr');
  render(<App />);
  // The login page is the only screen showing the "ACME Performance" heading.
  expect(await screen.findByText(/ACME Performance/i)).toBeInTheDocument();
});

test('a wrong-role user sees Access Denied', async () => {
  const employee = { id: 3, email: 'bob.carter@acmecorp.com', role: 'employee', employee_id: 3 };
  localStorage.setItem('acme_token', 'fake');
  localStorage.setItem('acme_role', 'employee');
  localStorage.setItem('acme_user', JSON.stringify(employee));
  mockFetch(employee);

  window.history.pushState({}, '', '/dashboard/hr'); // employee visiting the HR page
  render(<App />);

  expect(await screen.findByText(/Access Denied/i)).toBeInTheDocument();
});
