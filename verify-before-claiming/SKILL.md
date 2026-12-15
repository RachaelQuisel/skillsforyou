---
name: verify-before-claiming
version: 1.0.0
description: "Check every factual claim before sharing it with the user. Use before any reply, report, status update, plan, or client draft that describes a file, skill, package, automation, record count, schema ID, or finished work, and before any delete or clear that follows a count. Read the source, run the check, and state the check that was run. Never build on an empty result."
---

# Verify Before Claiming

## Goal

Every claim the user reads has been checked against its source in this session, and the reply names the check that backs it.

## Inputs

- The draft reply, report, plan, or message, before it is sent.
- The sources the claims are about: files, skills, packages, Airtable bases, automations, run logs, git, and command output.

## Outputs

- A reply where each claim is backed by a named check or removed.
- A claim may be labeled unverified only when its check cannot be run in this session. The label says why.
- For a delete or clear: a selection computed in code that uses the same rule, and gives the same count, as the set described to the user.

## Tone

- Plain and specific. Name the check you ran and state what it showed.
- No hedges in place of checks. "Likely" or "should" does not excuse skipping a check that costs one tool call.
- Name what was not checked in the same sentence as the claim.

## Steps

The rules below apply to every reply. The script step is for reports, client drafts, counts, IDs the user will paste, and deletes or clears.

1. Write the draft.
2. Apply the rules to every claim in the draft.
3. For reports, client drafts, counts, pasted IDs, and destructive writes, also run this command from the skill folder with the path to your draft:
   `python3 scripts/claim_check.py path/to/draft.md`
   It lists sentences with claim words and the rule that applies. Its list is a starting point. It misses claims, and an empty list does not mean the draft is verified.
4. For each claim, run the check its rule names, or remove the claim. Label it unverified only when the check cannot be run in this session, and say why.
5. Send the reply when every claim is backed, removed, or labeled with a reason.

## The rules

### Read before describing

1. **Read a local file before you describe it or recommend action on it.** A hedge such as "likely" does not excuse skipping a check that costs one tool call. Never carry an unverified claim into a rewrite. The rewrite presents it as fact.
2. **State the check that was run.** To claim X is not in a list, search for X itself, not a pattern that stands in for X. Confirm the list is complete and has no pagination cursor.
3. **Recommending a skill or command counts as describing it.** Read its `SKILL.md` or definition first. A name is a guess about behavior, not evidence.
4. **Search locally before advising recovery from a backup, another machine, or git.** State the scope searched, such as "not present under ~". Never claim "no copy exists."
5. **When a lookup returns nothing, report nothing.** Do not pad an empty result with weak close matches. Padding makes an empty result look partial.
6. **Read a third-party package before describing it.** Unpack it (`npm pack <pkg> && tar xzf <pkg>-<v>.tgz`) and read `README.md` and `dist/`. Never infer behavior from the package name or blurb. Reading the source is my job, not a caveat for the user.
7. **Treat an empty command result as a failed command until you prove otherwise.** Run the check a second way before building on it. A symlinked directory can make `find` skip its contents, so use `find -L`, or resolve the path with `readlink -f` first. Some commands print nothing when they succeed. Confirm the state changed before pointing anything else at the new state.

### Check live systems

8. **A schedule in a config file does not prove an automation runs.** Read its most recent run receipts and state the time of the newest one. Before blaming an automation for a record, check the source system for the input that produced it.
9. **Describe a code change from its diff, not from intent.** List every code path it touches before saying what it does.
10. **Trace the path a run actually took before saying what it touched.** When a test settles an open question, say so and retire the action item in the same report.
11. **A write call's response is not a read-back.** Before saying "read back" or "verified", confirm a separate read covered every record ID written. Build each run's report from one fixed section list, so a group reported for one account is not dropped for another.
12. **Re-list the live schema before putting an ID in anything the user will paste.** For Airtable, run `list_tables_for_base` or its live equivalent in the same session. Never take table or field IDs from a cached file.
13. **Check the authoritative source for a skill.** Use the source the user or project designates. Compare its version and instructions with the installed copy before claiming they match. If you can only inspect the installed copy, say which copy you checked.

### Counts and completion claims

14. **Compute counts and "every", "none", or "most recent" summaries in code.** Use one exact pattern over the full text of each item, not a truncated part. State what was searched and the date of the data.
15. **A destructive selection must match the set described.** Count the selection in code before the write. It must use the same selection rule and give the same count as the set the user approved. If either differs, stop and tell the user.
16. **A completion claim names the check that was run, not the goal.** Say "clean of cells matching X." Name what was not reviewed in the same sentence.

## Why these rules exist

These examples are invented.

- A garden club’s reminder was scheduled for Monday, but its last successful run was two weeks earlier. Checking the run history caught the gap before the organizer announced that reminders had gone out.
- A library approved clearing 12 expired holds. A preview selected 12 rows, but one belonged to a different branch. Comparing the selection rules caught the mismatch even though the counts agreed.
- A workshop registration tool accepted 20 updates. A separate read returned only 19 matching records. The organizer reported 19 confirmed changes and investigated the remaining record.
