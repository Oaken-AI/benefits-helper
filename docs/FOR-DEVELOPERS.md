# For developers

## Check your download

The files are built from this repo and come out the same every time. Build them and compare with `SHA256SUMS.txt`:

```bash
python tools/build_downloads.py dist
```

## The tools

Python 3.9 or newer, no extra packages. They work on your computer and send nothing out.

```bash
python scripts/find_claims.py export.csv --start 2027-01-01 --have hsa,dcfsa,medical,dental,vision
python scripts/make_vcard.py contacts.json benefits-contacts.vcf
python scripts/time_saved.py show time-saved.json
```

`find_claims.py` reads a bank or card export and lists expenses that a benefit may pay back. The matching rules are in `assets/claim-rules.json`: first match wins, `skip` means never. It suggests only; check each one.

## Tests

```bash
uv run --no-project --with pytest --with vobject python -m pytest -q tests
```
