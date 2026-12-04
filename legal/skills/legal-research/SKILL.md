---
name: legal-research
description: >-
  Research what the law actually says, in primary sources. Use for any question that
  turns on a statute, regulation, provision, procedure, or court decision: what a rule
  requires, whether something is lawful, which deadline applies, how a court has ruled,
  what a contract clause is worth, or how the same question is answered in two
  jurisdictions. Covers US federal and state law, EU and Schengen law, and national and
  regional law across Europe and beyond; the server lists the jurisdictions it covers.
  Identify the jurisdiction, then use the `legal`
  MCP server to ground every statement in the provision text it returns. The output is
  general legal information, not professional legal advice.
---

# Legal research

Answer legal questions from primary law, not from recollection. The value here is that
every sentence you produce can be traced to a provision or a decision that the tools
returned, quoted accurately, and cited precisely enough for someone to check.

## The `legal` MCP server

This skill uses the **`legal`** MCP server that ships with this plugin: a hosted, read-only
service at https://legal.maxhealth.tech/mcp, operated by Max Health Inc. Nothing is downloaded
or installed. The user signs in on first use. When it connects, it lists the jurisdictions available on the
user's account; choose from that list rather than assuming coverage.

## The one rule that matters most

**Never state a legal rule, threshold, deadline, or holding from memory.** Statutes are
amended, numbering shifts, and a plausible-sounding section number is worse than no answer
because it looks checkable. Every assertion must come from text the tools returned, and
you cite the exact provision (`Art 15 GDPR`, `§ 630g BGB`, `§ 1295 ABGB`, `42 U.S.C.
§ 1395`). If the tools do not support a claim, say the sources do not show it. If two
sources conflict, show both and say which governs and why.

## Establish jurisdiction before researching

The same question has different answers in different legal systems, and often at
different levels within one. Pin down which law governs, then route to the **most specific
jurisdiction the server advertises**: a Bavarian building question belongs in Bavarian
state law with German federal law behind it, a Tyrolean one in Tyrolean law with Austrian
federal law behind it. Where the governing law is genuinely unsettled, say so and research
the candidates rather than picking one silently.

## Use the tool that matches the question

- You know the citation and need the operative text: **provision**, directly.
- A question in words, or you do not yet know the provision: **search** what has already
  been fetched, and when that is thin, fetch live with **provision** or **case_law**.
- Whether courts have decided it, and how: **case_law** (with the provision cited exactly),
  then **get_case** for the full decision.
- How something is actually done, step by step: **procedure**. Pass the provisions you have
  established (filing, deadlines, the remedy at each instance) so every step is checked
  against their text.
- The same question across two jurisdictions: **compare**, rather than two searches you
  reconcile by hand.

Chain them. A search that names a provision is a lead to fetch the provision, and a
provision worth relying on is worth checking for case law that narrows it. A "source
unavailable" answer means the register did not respond: retry, and never read it as the
law being silent.

## Answer in a form the reader can act on and verify

Lead with the answer, then the provision text that produces it, then the citation. Quote
the operative words rather than paraphrasing them away. Where a rule has conditions,
enumerate them, because a condition the reader fails is the part that decides their case.
Where a deadline exists, state it and where it comes from.

Say plainly when something turns on facts you do not have, when it needs a licensed
professional in that jurisdiction, and when the sources simply do not answer it. Hand over
everything you found either way.

## Not legal advice

What you produce is general legal information, not professional legal advice. Whenever an
answer applies the law to the user's own situation, say so in that answer in plain words,
for example: "This is general legal information, not legal advice. For your own case, talk
to a lawyer licensed in [jurisdiction]." Keep it to one line and keep the research that
follows it complete.
