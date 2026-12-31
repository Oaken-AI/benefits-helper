# benefits-helper

A Claude skill that helps people use their US workplace benefits: HSA, FSA, dependent care FSA, medical, dental, vision and other insurance. It works from the person's own plan papers, for any employer.

Ask it things like:
- Where do I go for HSA stuff?
- Can I get this receipt paid back, and what do I need?
- Check this month's bank export for anything I can claim.
- What should I ask before my child's procedure?
- Make a contacts file with all my benefits companies for my phone.

## Install

Claude Code: put this folder at `~/.claude/skills/benefits-helper`.

Claude app: zip the folder and upload it as a skill in the settings.

Then say "set up my benefits". It asks for your benefit guide and enrollment summary and makes a profile. Keep the profile outside this folder.

## The two tools

Python 3.9 or newer, no extra packages. Both work on your computer and send nothing out.

```bash
python scripts/find_claims.py export.csv --start 2027-01-01 --have hsa,dcfsa,medical,dental,vision
python scripts/make_vcard.py contacts.json benefits-contacts.vcf
```

`find_claims.py` reads a bank or card export and lists expenses that a benefit may pay back. The matching rules are in `assets/claim-rules.json`: first match wins, `skip` means never. It suggests only; check each one.

## Privacy

No passwords, Social Security numbers or member IDs belong in the profile or in a chat. Check that your employer allows its benefit guide in an AI tool. The skill never files a claim without your yes for that claim.

## Tests

```bash
uv run --no-project --with pytest --with vobject python -m pytest -q tests
```

General information, not tax, legal or medical advice. The plan documents and the IRS decide.
