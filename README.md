# Tic-Tac-Toe — Keboola Data App (python-js)

A vanilla-JavaScript Tic-Tac-Toe game (unbeatable minimax AI) served as a
Keboola Data App. A minimal Flask shell (`app.py`, port 5000) returns one
self-contained HTML page; the python-js runtime fronts it with nginx (8888).

Built as an end-to-end test of the `kbagent` CLI **0.64.0** data-app git-repo
feature: this repo is deployed as a Keboola App straight from git, and the
`kbagent data-app git-repo` / `git-branches` / `git-entrypoints` commands
introspect it.

## Structure (Keboola "golden rule")
```
app.py                                  # Flask entrypoint, GET+POST / (health check)
pyproject.toml                          # flask dependency, requires-python
keboola-config/
  setup.sh                              # cd /app && uv sync
  nginx/sites/default.conf              # 8888 -> 127.0.0.1:5000
  supervisord/services/app.conf         # uv run python /app/app.py
```

## Deploy
```
kbagent data-app create --project <alias> --name "Tic-Tac-Toe" --slug tictactoe \
  --git-repo <this-repo-url> --git-public --type python-js --auth public --wait
```
