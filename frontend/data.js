// ─────────────────────────────────────────────
//  API
//  All communication with the backend lives here.
//  Each function sends an HTTP request and returns
//  the response data as a JavaScript object.
// ─────────────────────────────────────────────

const API = "/api";

async function apiFetch(method, path, body) {
  const options = {
    method,
    headers: { "Content-Type": "application/json" },
  };

  // Only attach a body for POST / PUT requests
  if (body) options.body = JSON.stringify(body);

  const response = await fetch(API + path, options);

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }

  // DELETE returns a simple message, not data we need
  if (method === "DELETE") return;

  return response.json();
}

// Shortcuts so the rest of the code reads cleanly
const api = {
  get:    (path)        => apiFetch("GET",    path),
  post:   (path, body)  => apiFetch("POST",   path, body),
  put:    (path, body)  => apiFetch("PUT",    path, body),
  delete: (path)        => apiFetch("DELETE", path),
};
