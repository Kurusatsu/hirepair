# Contributing

Bug reports from real runs are the most useful contribution: LinkedIn changes its pages without notice, and recruiter mode has so far been tried only on fictional CVs.

## Before a pull request

```bash
python3 -m unittest discover -s tests
```

Node.js is needed for the browser-script tests; without it they are skipped.

## Rules

- Standard library only for Python and plain JavaScript for the UI.
- Never commit personal data: no real CVs, candidate data, e-mails, tracker rows or screenshots with real names. Use fictional examples.
- Safety stops stay: the agent does not type passwords, tick consent boxes, press Submit or send messages. See [docs/safety-rules.md](docs/safety-rules.md).
- A user-visible change updates both READMEs (English and Turkish) and, if the UI changes, both languages in `ui/app.js`.
