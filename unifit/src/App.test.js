import { render, screen } from '@testing-library/react';
import App from './App';

beforeEach(() => {
  global.fetch = jest.fn(() =>
    Promise.resolve({
      ok: true,
      status: 200,
      json: () => Promise.resolve([]),
    })
  );
});

afterEach(() => {
  jest.restoreAllMocks();
});

test('renders the ACME performance heading', () => {
  render(<App />);
  const heading = screen.getByText(/ACME Performance/i);
  expect(heading).toBeInTheDocument();
});
