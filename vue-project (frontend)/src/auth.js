export function setAuth({ token, username, is_admin }) {
  localStorage.setItem("token", token);
  localStorage.setItem("username", username);
  localStorage.setItem("is_admin", String(is_admin));
}

export function clearAuth() {
  localStorage.removeItem("token");
  localStorage.removeItem("username");
  localStorage.removeItem("is_admin");
}

export function isLoggedIn() {
  return !!localStorage.getItem("token");
}

export function isAdmin() {
  return localStorage.getItem("is_admin") === "true";
}

export function getUsername() {
  return localStorage.getItem("username") || "";
}
