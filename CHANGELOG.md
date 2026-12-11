# Changelog

## Final polish

- Improved Gemini API error messages for authentication, model access, quota, temporary service, SSL, and network failures.
- Added model ID normalization so both `gemini-model-name` and `models/gemini-model-name` formats work.
- Added PDF size/page limits and clearer handling for invalid, encrypted, or scanned PDFs.
- Strengthened source-grounding instructions and prompt-injection boundaries for retrieved document text.
- Added strict validation of generated multiple-choice quiz JSON.
- Added unique quiz-run keys, score summaries, unanswered-question handling, and per-topic accuracy tracking.
- Added a revision-plan generator based on recorded quiz performance and retrieved lecture evidence.
- Improved layout, workflow guidance, source visibility, and security notes.
- Updated the README and project report to describe the Gemini implementation accurately.
- Added automated helper tests.
