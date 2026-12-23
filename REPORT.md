# PageLens — capstone report

## Problem

Students often need to search long documents for specific facts and verify the evidence behind answers. PageLens provides a small document question-answering interface with visible source passages.

## Objectives

1. Accept PDF and text documents and extract their content.
2. Summarize documents and retrieve relevant passages for questions.
3. Show page and section references and decline questions with no matching terms.
4. Evaluate retrieval on a repeatable sample and document limitations.

## Architecture and methods

The architecture diagram is in README.md. The app extracts text with pypdf, splits it into overlapping chunks, and ranks chunks using TF-IDF cosine similarity. Offline answers and summaries use sentence extraction. Optional generation calls Gemini or OpenAI with the selected passages and an instruction to use only those passages and cite their labels. The prompt treats document text as data. No model training is performed.

## Evaluation

The included evaluate.py runs five questions against a fictional campus handbook. Retrieval hit@3 measures whether at least one of the top three passages contains the expected phrase. The observed result was **5/5 (100%)**. This small, hand-written sample does not measure answer accuracy or generalization. Unit tests cover retrieval, missing evidence, summaries, invalid input and chunk overlap.

## Limitations and failure cases

Lexical retrieval can miss paraphrases and can return irrelevant passages that share words. The offline answer may include incomplete sentence fragments at chunk boundaries. Generated answers may misinterpret evidence or cite it incorrectly. Scanned and encrypted PDFs are unsupported. Large documents can slow processing. The optional LLM service requires a valid key and network access and may incur costs. The app falls back to offline output if generation fails.

## Responsible AI and privacy

The app exposes source passages for verification and shows a notice before sending excerpts to the selected external provider. Google states that free-tier content may be used to improve its products. Use non-confidential material. Avoid uploading personal data. API keys belong in the host's secrets settings or local environment. Check original documents before relying on an answer.

## Demo plan

Ask about Saturday hours, inspect the cited passage, ask an unrelated question, generate a summary, and upload a second document. If a key is configured, enable generation and repeat the question.
