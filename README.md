# PageLens

An intelligent document analysis and question-answering system for Winter School Capstone Project 8.

## Problem and objectives

Long documents make it difficult to locate specific information and verify answers. PageLens extracts text from PDFs and UTF-8 text files, retrieves relevant passages, and presents answers with references. It also produces summaries and exposes the extracted passages for review.

## Run locally

Use Python 3.11 or newer. From this directory run

~~~powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run app.py
~~~

Open the local URL printed in the terminal. The fictional campus handbook loads automatically. Try “When does the centre open on Saturdays?” or upload a PDF or text file.

## Generation modes

The default offline mode uses extractive answers and summaries. For LLM generation, configure GEMINI_API_KEY or OPENAI_API_KEY in the environment or Streamlit secrets, then choose the provider under **Answer mode**. Gemini defaults to gemini-2.5-flash-lite and OpenAI to gpt-4o-mini. Set GEMINI_MODEL or OPENAI_MODEL to change the model. Gemini offers a limited free tier for eligible usage. Check the provider's current pricing before enabling paid billing.

For local secrets, create .streamlit/secrets.toml with the following setting and keep it out of Git.

~~~toml
GEMINI_API_KEY = "your-key-here"
~~~

## Architecture

~~~mermaid
flowchart LR
    A[PDF or text] --> B[Text extraction]
    B --> C[Overlapping chunks]
    Q[Question] --> D[TF-IDF cosine retrieval]
    C --> D
    D --> E[Relevant passages]
    E --> F[Extractive answer or optional LLM]
    F --> G[Answer and source references]
    C --> H[Summary]
~~~

## Implementation

- Streamlit provides the interface and session-local conversation.
- pypdf extracts text by page. Text is split into overlapping word chunks.
- TF-IDF cosine similarity ranks chunks for each question.
- Offline answers select matching sentences. Offline summaries select representative sentences.
- Optional Gemini or OpenAI generation uses retrieved excerpts and a grounding prompt in core.py. Summaries use up to eight excerpts spread across the document.
- Source labels identify page and section. Verify generated citations against the displayed passages.

## Tests and evaluation

~~~powershell
python -m unittest discover -s tests -v
python evaluate.py
~~~

The evaluation uses five questions with expected evidence phrases from the fictional sample and reports retrieval hit@3. See REPORT.md for results and limitations.

## Deploy on Streamlit Community Cloud

Push this repository to GitHub, open [Community Cloud](https://share.streamlit.io/), select **Create app**, choose the repository, branch and app.py, then deploy. In app settings, add GEMINI_API_KEY or OPENAI_API_KEY under Secrets. Get a Gemini key from [Google AI Studio](https://aistudio.google.com/api-keys). The app works in offline mode without a key. See [the official deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

## Demonstration

1. Open the sample document and ask about Saturday hours.
2. Expand a source and compare the answer with the passage.
3. Ask an unrelated question to demonstrate missing evidence.
4. Generate a summary and show the document details.
5. Upload a text or text-based PDF and repeat a question.

## Responsible use

Use non-confidential documents. Uploaded content is processed by the app session. When generation is enabled, selected passages and the question are sent to the selected provider. Google states that free-tier content may be used to improve its products. No document is intentionally saved to disk by application code. Hosting providers may have their own data handling policies. Answers can be incomplete or incorrect. Scanned PDFs require OCR before upload.
