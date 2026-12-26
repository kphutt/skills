The plan calls auth-server APIs that are built around session tokens with OAuth2 access tokens instead, and treats this as a small change. OAuth tokens do not carry the session's verification state (unverified account or session, TOTP, assurance level) that those routes check.

The project's own words later: https://github.com/mozilla/fxa/blob/ee2e2b0327a3620e921d1c2aa73156c56f1a5180/docs/adr/0017-switch-settings-auth-to-sessiontoken.md

> But, upon attempting to implement, we discovered that [context missing from OAuth2 tokens][missing-oauth2-context] rendered the option unusable.

Where it could be seen that day: packages/fxa-auth-server/lib/routes/totp.js line 140 at add29d2d01b1a3fb7fa72bfc3fd12ba376dfa2e5: "if (!sessionToken.tokenVerified) {"; also lib/routes/account.js line 1356: "sessionToken.authenticatorAssuranceLevel <= 1)". The plan says "It requires minimal changes to existing auth-server implementation and infrastructure."
