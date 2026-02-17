const API = "/api";

async function apiFetch(method, path, body) {
  const token = localStorage.getItem("hv_token");

  // If there's no token at all, send to login immediately
  if (!token) {
    window.location.href = "/login.html";
    return;
  }

  const options = {
    method,
    headers: {
      "Content-Type": "application/json",
      // Attach the token to every request so the server
      // knows who is making it
      "Authorization": `Bearer ${token}`,
    },
  };

  if (body) options.body = JSON.stringify(body);

  const response = await fetch(API + path, options);

  // 401 means the token is invalid or expired — send to login
  if (response.status === 401) {
    localStorage.removeItem("hv_token");
    window.location.href = "/login.html";
    return;
  }

  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  if (method === "DELETE") return;

  return response.json();
}

const api = {
  get:    (path)       => apiFetch("GET",    path),
  post:   (path, body) => apiFetch("POST",   path, body),
  put:    (path, body) => apiFetch("PUT",    path, body),
  delete: (path)       => apiFetch("DELETE", path),
};
