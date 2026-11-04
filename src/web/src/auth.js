import Keycloak from 'keycloak-js'

// Giriş Keycloak üzerinden, Authorization Code + PKCE ile yapılır. Şifre bu uygulamaya hiç gelmez.
export const keycloak = new Keycloak({
  url: import.meta.env.VITE_KEYCLOAK_URL ?? 'http://localhost:8081',
  realm: import.meta.env.VITE_KEYCLOAK_REALM ?? 'isbilir',
  clientId: import.meta.env.VITE_KEYCLOAK_CLIENT ?? 'isbilir-web',
})

export async function initAuth() {
  await keycloak.init({ onLoad: 'login-required', pkceMethod: 'S256', checkLoginIframe: false })
}

/** Süresi dolmak üzereyse token'ı yeniler ve geçerli token'ı döndürür. */
export async function freshToken() {
  try {
    await keycloak.updateToken(30)
  } catch {
    await keycloak.login()
  }
  return keycloak.token
}

export function logout() {
  keycloak.logout({ redirectUri: window.location.origin })
}
