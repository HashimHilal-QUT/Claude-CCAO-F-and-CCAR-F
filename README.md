# Exam Preparation Questions

<table>
<tr>
<td align="center" width="50%">
<img width="340" height="340" alt="badge-ccao-f" src="https://github.com/user-attachments/assets/ba6d1501-89b1-4b7c-b9f8-a960825a52af" />
<br />
<strong>Claude Certified Associate – Foundations (CCAO-F)</strong>
</td>
<td align="center" width="50%">
<img width="340" height="340" alt="claude-certified-architect-foundations" src="https://github.com/user-attachments/assets/3ca4653e-04d6-4504-ab4f-c81d65a71587" />
<br />
<strong>Claude Certified Architect – Foundations (CCAR-F)</strong>
</td>
</tr>
</table>

## Live Website

https://ccaoccaf.z8.web.core.windows.net/

## Why This Site Is Useful for Exam Preparation

Preparing for the Claude Certified Associate – Foundations (CCAO-F) and Claude Certified Architect – Foundations (CCAR-F) exams can feel overwhelming. There are concepts to master, question formats to get comfortable with, and precious little time to waste. That's exactly why this site exists — and why it's genuinely useful for anyone on that journey.

### It Turns Passive Reading Into Active Practice

Most exam prep resources hand you a document and wish you luck. This site does the opposite. It gives you **searchable study cards** so you can drill into exactly the topic you're shaky on, and **timed practice quizzes** that simulate the pressure of the real exam. Active recall and timed practice are two of the most proven ways to lock in knowledge — and both are built in.

### UD-CCAR-F 360-Question Udemy Quiz

Open the separate **UD-CCAR-F 360-Question Quiz** page from the navigation bar or directly at [`site/ud-ccar-f-quiz.html`](site/ud-ccar-f-quiz.html). The quiz data is imported from `Udemy-CCAR-F_AI_V7.docx`. Rebuild its dataset and validation report after replacing the source document with:

```bash
python3 scripts/import_ud_ccar_f.py
```

The importer preserves Word question and answer-choice order and bold answer keys, recording all six practice tests with 60 questions each. Questions with unexpected answer-choice counts remain available in the scored quiz when the source provides an answer key and are marked for manual review.

### Code snippets in the quizzes (UD-CCAR-F and the Quiz Hub)

Each question shows a **Code context** block under the stem (the config, hook, API payload or prompt the question describes) and, after answering, a **Correct answer in code** block with a one-line key idea. Snippets live in `site/ud-ccar-f-snippets.json`, separate from the question data so `import_ud_ccar_f.py` never overwrites them. The Quiz Hub's CCAR-F (227) and CCAO-F (91) banks use the same file, keyed `ccaf:<id>` / `ccao:<id>`. Question text, options, answers and explanations are never modified: snippets are an overlay. Edit the template libraries in `scripts/snippet_lib_*.py` and the question-to-template tables (`MAPPING` in `scripts/build_snippets.py` for UD-CCAR-F, `scripts/snippet_hub_mapping.py` for the hub), then rebuild:

```bash
python3 scripts/build_snippets.py
python3 -m unittest scripts.test_ud_ccar_f
```

### Two Exams, One Destination

Whether you're targeting the Associate-level CCAO-F or the Architect-level CCAR-F, you don't need to hunt across the internet for scattered materials. Both question banks live in one place, clearly separated, so you can prepare for whichever credential you're pursuing — or both.

### A Full Training Hub, Not Just a Question Dump

The **CCAR-F Training Hub** goes well beyond flashcards. It bundles together:

- **Five chapter guides** that walk you through the material in a structured way
- **35 podcast episodes** so you can study on the go — during a commute, a workout, or a walk
- **A 27-page Architect's Playbook** that distills the big-picture thinking the Architect exam demands
- **A 120-question training quiz** to put everything to the test

That's a complete learning ecosystem: read it, listen to it, review the playbook, then prove you know it.

### Study Whenever and Wherever You Are

Because the site is a fast, lightweight static site, it loads quickly and works smoothly on any device. The podcast format in particular means you're not chained to a desk — you can absorb material while living your life. For busy professionals balancing work and certification goals, that flexibility is huge.

### It's Always Up to Date

The question banks and training materials are refreshed automatically whenever the source content changes. That means you're never studying from a stale copy — you're always working with the latest questions and guides. No manual downloads, no version confusion.

### Built to Be Trusted

The materials are hosted on a reliable cloud platform with a stable public address, so the site is available when you need it. There's no sign-up wall, no paywall, and no clutter — just the study material, front and center.

## The Bottom Line

If you're serious about earning a Claude certification, this site gives you the three things that matter most: **the right content, in the right formats, with the right amount of practice.** It respects your time, meets you wherever you are in your preparation, and keeps improving as the material evolves. That's not just a study site — it's a study partner.
