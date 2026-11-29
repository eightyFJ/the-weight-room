# service
Settings are read in this order, later sources override earlier ones:
1. `config/default.ini`
2. `config/<ENV>.ini`, where ENV comes from the file `config/ENV` (default `dev` if that file is missing)
3. `config/local.ini` - only if `config/default.ini` has `allow_local = true`
4. environment variables listed in `.env` (`SERVICE_PORT`, `SERVICE_HOST`, `SERVICE_WORKERS`)
Lines starting with `#` or `;` are comments in every file.
