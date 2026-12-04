# GitHub Certification Practice Quiz — toolkit

Everything lives in `~/github-cert-quiz/`.

- **quiz.html** — the quiz. Double-click to open in any browser. A copy is also kept at
  `~/Desktop/GitHub-Cert-Quiz.html`. No internet needed; all questions are embedded.
- **manifest.json** — every screenshot ever transcribed, keyed by the image's content hash.
  Existing questions are never re-transcribed.
- **questions.json** — the deduplicated question set currently in the quiz.
- **courses/** — curated question sets, including GitHub Copilot and GitHub Administration.
- **template.html** — the app UI/logic the builder injects questions into.
- **update_quiz.py** — the incremental builder.
- **publish.py** — one command to rebuild **and** push the live GitHub Pages site.
- **index.html** — the published web app served by GitHub Pages (repo root, `main` branch).
- **site/** — legacy copy from the old standalone Pages repo; no longer the live source.
- **pending/** — scratch area where brand-new screenshots are staged for transcription.

**Live site:** https://ggingo.github.io/Certification-Study/

## GitHub Administration

Select **GitHub Administration** in the study-set bar. It includes 127 questions: 97 from the
[ghcertified English Admin question bank](https://github.com/v-fidelusaleksander/ghcertified/tree/eb61987aff40ee81a05a860454ec6f23567f6e0b/questions/en/admin),
18 reviewed questions adapted from
[lgmorand's GitHub Administration exam bank](https://github.com/lgmorand/github-certification-preparation-guide/tree/ea54822679af92b3009c1379c5eac48354c45cc1/content/exams),
and 12 adapted questions from the
[CertForge GH-100 question bank](https://github.com/certforge/GH_100_Cert_Prep/tree/c21d5c3c3b86e35c41c523e12076b738339504b5/practice-questions).
The original ghcertified Markdown sources, attribution, and GPL-3.0 license are preserved in
`courses/admin-source/`; run `python3 import_admin_questions.py` to regenerate its 97 quiz items.
The selected lgmorand source file and GPL-3.0 license are preserved in
`courses/admin-lgmorand-source/`. CertForge questions, attribution, and the MIT license are kept
in `courses/admin-certforge.json` and `courses/admin-certforge-source/`. The selected additions
were reviewed against current GitHub documentation; each question links to supporting docs.
This practice set is not an official exam or affiliated with GitHub.

- [GitHub Administration certification](https://learn.microsoft.com/en-us/credentials/certifications/github-administration/)
- [GH-100 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/gh-100)
- [Upstream ghcertified project](https://github.com/v-fidelusaleksander/ghcertified) (GPL-3.0)
- [lgmorand GitHub certification preparation guide](https://github.com/lgmorand/github-certification-preparation-guide) (GPL-3.0)
- [CertForge GH-100 question bank](https://github.com/certforge/GH_100_Cert_Prep) (MIT)

## Taking the quiz
- One question at a time; radio buttons for single-answer, checkboxes for "select all that apply".
- **Submit** to grade: correct picks turn green, wrong picks red, the right answer is always shown green.
- Missed questions are randomly re-inserted into the queue so you see them again.
- **Restart** button (top-right) starts over any time.
- **Auto-save & resume**: progress is saved in your browser after every answer. Close the tab and
  reopen `quiz.html` later — it offers **Resume** or **Start over**. (Saved progress is automatically
  discarded if the question set changes after you add new questions.)
- At the end: total answered, first-attempt %, and overall accuracy.

## Adding more questions later (the recurring workflow)
1. Add your new screenshots to the Word doc and save it
   (default location: `~/Downloads/Foundations Study Material.docx`).
2. In Copilot CLI, say: **"update my cert quiz with the new questions."**
   Behind the scenes that runs:
   ```
   python3 ~/github-cert-quiz/update_quiz.py
   ```
   which finds only the NEW screenshots and stages them in `pending/`.
   Transcribing images requires AI vision, so Copilot reads the staged images,
   writes their Q&A, and folds them in with:
   ```
   python3 ~/github-cert-quiz/update_quiz.py --ingest <transcriptions.json>
   ```
3. `quiz.html` (and the Desktop copy) are rebuilt automatically. Reopen and study.

If the doc lives somewhere else, point at it:
```
python3 ~/github-cert-quiz/update_quiz.py --docx "/path/to/your.docx"
```

> ⚠️ The toolkit reads a **local** `.docx` file. If you edit the doc in SharePoint/OneDrive
> online, **download the latest copy first** (or save it to a synced OneDrive folder),
> otherwise the local file is stale and no new questions will be found.

## Publishing updates to the live website
The published site at GitHub Pages is a static snapshot — it does **not** auto-update.
GitHub Pages serves the **root `index.html`** of this repo (`ggingo/Certification-Study`)
from the `main` branch. After adding questions, push the new build live with **one command**
(run it from your clone of the Certification-Study repo):
```
python3 publish.py
```
This detects new screenshots, rebuilds, copies the result into the root `index.html`,
and commits + pushes `main` (only if something changed). The live URL redeploys in ~1 minute.

If there are brand-new screenshots that still need transcribing, `publish.py` pauses and
asks you to transcribe them first (say *"transcribe the pending quiz images"* to Copilot),
then re-run `publish.py`.

Other options:
```
python3 ~/github-cert-quiz/publish.py --build-only   # skip docx detect; rebuild from manifest + publish
python3 ~/github-cert-quiz/publish.py --no-push       # build + stage only (dry run)
python3 ~/github-cert-quiz/publish.py --docx "/path/to/your.docx"
```

## Handy commands
```
python3 ~/github-cert-quiz/update_quiz.py --status   # counts + anything pending
python3 ~/github-cert-quiz/update_quiz.py --build     # rebuild quiz.html from manifest only
```
