# Security & Privacy Policy

`wiki-keeper` automates work over personal and sometimes sensitive knowledge bases. Privacy is a
core design concern, not an afterthought.

## Reporting a vulnerability

If you find a security or privacy issue (for example, a skill instruction that could cause an agent
to read a forbidden source or leak private content), please **do not open a public issue**. Instead:

- Open a GitHub *security advisory* on this repository, or
- Email the maintainer listed on the GitHub profile.

You will get an acknowledgement as soon as possible. Please allow reasonable time to address the
issue before any public disclosure.

## Privacy guarantees the skill enforces

The skill is written so that an agent following it will:

- **Never store secrets** in skill files, runbooks, or automation prompts — only credential
  *requirements* (provider, scope, auth-check command, recovery step).
- **Never copy** private paths, user IDs, chat/thread IDs, tokens, or account names from one user's
  setup into another's.
- **Treat forbidden sources as a hard boundary** captured during the interview.
- **Keep private knowledge out of public outputs** (e.g. social replies use a public-safe context
  layer only).
- **Gitignore conversation archives before the first write** — assistant/chat logs can contain
  secrets and client data.
- **Separate detection from external action** — reminders, messages, calendar events, and posts
  require explicit user confirmation.

## If you adapt the example scripts

The scripts in `examples/` are read-only or dry-run by default. If you extend them to write or to
push to a remote, run a health check first and never auto-commit secrets unless you have explicitly
accepted that repository policy.
