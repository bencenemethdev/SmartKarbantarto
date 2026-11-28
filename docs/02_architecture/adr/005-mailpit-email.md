# ADR-005: Mailpit e-mail fejlesztésben

**Státusz:** Accepted  
**Dátum:** 2026-06-20

## Context

Értesítések tesztelése külső SMTP nélkül.

## Decision

Mailpit Docker Compose-ban; SMTP 1025, web UI 8025.

## Alternatívák

- SendGrid/Resend: külső fiók kell
- Log only: nem demonstrálja az e-mail flow-t

## Következményes

+ Zero config dev  
+ Visual verification  
- Prod SMTP külön konfig

## Verification

Kiosztás után Mailpit UI-ban látható e-mail.
