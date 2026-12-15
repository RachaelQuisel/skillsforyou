# Check every claim before it reaches the user

This skill makes the assistant check each factual claim against its source before saying it. It also makes the assistant name the check in the reply.

## What to share

Supply a draft and access to the sources it describes. The skill works on the assistant's own draft and the sources the draft describes: files, skills, packages, Airtable bases, automations, run logs, and git.

## How to start

The skill applies before any reply, report, status update, plan, or client draft that describes something as fact. It also applies before any delete or clear that follows a count.

The bundled script, `scripts/claim_check.py`, lists sentences in a draft that may need a check, with the rule that applies. Review the full draft even if the checker flags nothing.

From this skill’s folder, run the checker with Python 3.9 or later and a UTF-8 draft file. No account or network connection is needed to run the checker.

```sh
python3 scripts/claim_check.py draft.md
```

## Detailed guidance

The [working instructions](SKILL.md) list the 16 rules and the steps.

## Invented example

A draft says “We verified 12 records.” The checker flags the verification claim and the count. Read back the records and compare them with the approved list before reporting the result. The checker cannot access those records or prove the claim.
