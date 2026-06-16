import { useEffect, useState } from "react";
import "./App.css";
import { api } from "./api";

function App() {
  const [health, setHealth] = useState(null);
  const [employees, setEmployees] = useState([]);
  const [query, setQuery] = useState("");
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.health().then(setHealth).catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    setLoading(true);
    const t = setTimeout(() => {
      api
        .listEmployees(query)
        .then((data) => {
          setEmployees(data);
          setError(null);
        })
        .catch((e) => setError(e.message))
        .finally(() => setLoading(false));
    }, 200);
    return () => clearTimeout(t);
  }, [query]);

  return (
    <div className="App">
      <header className="App-header">
        <h1>ACME Performance &amp; Development</h1>
        <p className="subtitle">
          Backend:{" "}
          {health ? (
            <span className="ok">
              API up · DB {health.database}
            </span>
          ) : (
            <span className="warn">connecting…</span>
          )}
        </p>

        <input
          className="search"
          placeholder="Search employees by name, email, or title…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />

        {error && <p className="warn">Error: {error}</p>}

        <table className="employees">
          <thead>
            <tr>
              <th>Name</th>
              <th>Title</th>
              <th>Department</th>
              <th>Email</th>
            </tr>
          </thead>
          <tbody>
            {loading && (
              <tr>
                <td colSpan={4}>Loading…</td>
              </tr>
            )}
            {!loading && employees.length === 0 && (
              <tr>
                <td colSpan={4}>No employees found.</td>
              </tr>
            )}
            {!loading &&
              employees.map((e) => (
                <tr key={e.id}>
                  <td>
                    {e.first_name} {e.last_name}
                  </td>
                  <td>{e.job_title}</td>
                  <td>{e.department ? e.department.name : "—"}</td>
                  <td>{e.email}</td>
                </tr>
              ))}
          </tbody>
        </table>
      </header>
    </div>
  );
}

export default App;
