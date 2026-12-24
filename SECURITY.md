# Security

Report a problem privately through **Security → Report a vulnerability** on GitHub. Please do not open a public issue.

Only the latest version is maintained.

## Known limits

- No limit on login attempts, nor on questions per user.
- Questions and answers are stored in PostgreSQL in clear text.
- A question can try to change the instructions given to Gemini. The model has no tool and no access to accounts, so the effect is limited to its own answer.
