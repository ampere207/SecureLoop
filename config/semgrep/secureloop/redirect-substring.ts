declare const redirectAllowlist: Set<string>

function isRedirectAllowed(url: string) {
  let allowed = false
  for (const allowedUrl of redirectAllowlist) {
    // ruleid: secureloop.redirect-allowlist-substring
    allowed = allowed || url.includes(allowedUrl)
  }
  return allowed
}

function safeRedirect(url: string) {
  const destination = new URL(url)
  for (const allowedUrl of redirectAllowlist) {
    const allowed = new URL(allowedUrl)
    // ok: secureloop.redirect-allowlist-substring
    if (destination.origin === allowed.origin && destination.pathname === allowed.pathname) return true
  }
  return false
}

function harmlessStringCheck(label: string) {
  // ok: secureloop.redirect-allowlist-substring
  return label.includes('test')
}
