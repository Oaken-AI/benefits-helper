<img src="docs/logo.svg" alt="" width="96">

# benefits-helper

A skill for AI assistants that helps people use their US workplace benefits: HSA, FSA, dependent care FSA, medical, dental, vision and other insurance. It works from the person's own plan papers, for any employer.

**[Website and downloads](https://oakenai.tech/tools/benefits-helper)** · **[Buy the creator a coffee](https://donate.stripe.com/14A28t2PV1ys7kb6W953O02)** · [More free AI tools](https://oakenai.tech/tools)

Ask it things like:
- Where do I go for HSA stuff?
- Can I get this receipt paid back, and what do I need?
- Check this month's bank export for anything I can claim.
- What should I ask before my child's procedure?
- Make a contacts file with all my benefits companies for my phone.

## Install

| Assistant | Download | Where it goes |
|---|---|---|
| Claude app | [benefits-helper.zip](https://oakenai.tech/downloads/benefits-helper/benefits-helper.zip) | Customize > Skills > + > Create skill > Upload a skill |
| Claude Code | [benefits-helper.zip](https://oakenai.tech/downloads/benefits-helper/benefits-helper.zip) | Unzip into `~/.claude/skills/` |
| Codex, GitHub Copilot, Cursor, Gemini CLI | [benefits-helper.zip](https://oakenai.tech/downloads/benefits-helper/benefits-helper.zip) | Unzip into `~/.agents/skills/` |
| Gemini app (web, Mac) | [benefits-helper-gemini.zip](https://oakenai.tech/downloads/benefits-helper/benefits-helper-gemini.zip) | Customize > Skills > Create > Upload |
| ChatGPT | [benefits-helper-instructions.md](https://oakenai.tech/downloads/benefits-helper/benefits-helper-instructions.md) | Paste into the instructions of a project or custom GPT |
| Microsoft 365 Copilot | [benefits-helper-instructions.md](https://oakenai.tech/downloads/benefits-helper/benefits-helper-instructions.md) | Paste into the instructions of an agent |
| Anything else | [benefits-helper-instructions.md](https://oakenai.tech/downloads/benefits-helper/benefits-helper-instructions.md) | Paste as the first message |

The skill format is the same open one everywhere. The pasted version has the same rules without the tools. Menus change; if a step does not match, search that product's help for "skills".

Then say "set up my benefits" and add your benefit guide and enrollment summary. Keep the profile it makes outside this folder.

## Check your download

The files are built from this repo and come out the same every time. Build them and compare with `SHA256SUMS.txt`:

```bash
python tools/build_downloads.py dist
```

## It remembers

If you want, it keeps a memory file next to your benefits profile: where your papers are, what you decided and why, which claims are filed or paid, who you called and what they said, and what is due next. It is plain text on your computer that you can read, edit or delete. In assistants that cannot save files, such as a chat window, it gives you the updated page to save and bring back.

## Time saved, and a coffee

After a task it says how much time it probably saved you, for example "about 12 minutes", and now and then the total. These are estimates from the small table in `assets/time-table.json`, with your own minute per task taken off. You can change the table.

At 5, 15 and 40 hours saved, then every 40 more, and at most once a month, it asks if you want to buy the creator a coffee, with a [Stripe link](https://donate.stripe.com/14A28t2PV1ys7kb6W953O02). It is optional and not tax-deductible. Say "no coffee reminders" and it stops, or "stop counting" to turn all of it off. The count stays in a file on your computer; nothing is sent to us.

## The tools

Python 3.9 or newer, no extra packages. They work on your computer and send nothing out.

```bash
python scripts/find_claims.py export.csv --start 2027-01-01 --have hsa,dcfsa,medical,dental,vision
python scripts/make_vcard.py contacts.json benefits-contacts.vcf
python scripts/time_saved.py show time-saved.json
```

`find_claims.py` reads a bank or card export and lists expenses that a benefit may pay back. The matching rules are in `assets/claim-rules.json`: first match wins, `skip` means never. It suggests only; check each one.

## Privacy

No passwords, Social Security numbers or member IDs belong in the profile or in a chat. Check that your employer allows its benefit guide in an AI tool. The skill never files a claim without your yes for that claim.

## Tests

```bash
uv run --no-project --with pytest --with vobject python -m pytest -q tests
```

General information, not tax, legal or medical advice. The plan documents and the IRS decide.

MIT license.
