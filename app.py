import os, re, json
from collections import Counter, defaultdict
import streamlit as st
import fitz
from openai import OpenAI

st.set_page_config(page_title="Academic Document Study System", page_icon="📚", layout="wide")
st.title("📚 Academic Document Study System")
st.caption("A course-document study workspace with source-grounded answers, exam practice, and prompt experiments.")

with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("OpenAI API key", type="password")
    model = st.text_input("API model", value=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"))
    st.caption("Use a model available to your API account. API billing is separate from ChatGPT subscriptions.")
    st.divider()
    st.markdown("**Study workflow**")
    st.markdown("1. Upload course PDFs")
    st.markdown("2. Retrieve relevant lecture passages")
    st.markdown("3. Study, compare, or practise")
    st.markdown("4. Review weak topics")

uploads = st.file_uploader("Upload one or more lecture PDFs", type=["pdf"], accept_multiple_files=True)

def split_words(s):
    return re.findall(r"[a-zA-Z0-9_'-]+", s.lower())

def parse_pdfs(files):
    docs = []
    for f in files:
        data = f.getvalue()
        pdf = fitz.open(stream=data, filetype="pdf")
        for pno, page in enumerate(pdf, start=1):
            txt = page.get_text("text").strip()
            if txt:
                # Split page text into moderately sized overlapping passages.
                words = txt.split()
                step, width = 150, 190
                for start in range(0, max(1, len(words)), step):
                    chunk = " ".join(words[start:start+width])
                    if len(chunk) > 80:
                        docs.append({"file": f.name, "page": pno, "text": chunk})
        pdf.close()
    return docs

def rank_passages(query, passages, limit=7):
    q = set(split_words(query))
    scored = []
    for p in passages:
        terms = split_words(p["text"])
        counts = Counter(terms)
        overlap = sum(counts[t] for t in q)
        # Simple transparent lexical retrieval; not a semantic search claim.
        score = sum(1 + (counts[t] ** 0.5) for t in q if t in counts)
        if score:
            scored.append((score, p))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [p for _, p in scored[:limit]]

def build_context(passages):
    return "\n\n".join(
        f"[SOURCE: {p['file']} | PAGE: {p['page']}]\n{p['text']}" for p in passages
    )

def ask_llm(prompt, context):
    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model=model,
        input=(
            "You are an academic study assistant. The material between SOURCE markers is the "
            "only authoritative course evidence. Cite claims as [filename, p. X]. Never invent "
            "page references. If evidence is missing, say the uploaded documents do not establish it. "
            "Distinguish direct source statements from interpretation.\n\n"
            f"COURSE EXCERPTS:\n{context}\n\nTASK:\n{prompt}"
        )
    )
    return response.output_text

if uploads:
    if st.button("Process uploaded lecture PDFs", type="primary"):
        with st.spinner("Extracting text and indexing lecture passages..."):
            st.session_state["passages"] = parse_pdfs(uploads)
            st.session_state["file_names"] = [f.name for f in uploads]
            st.session_state["weak_topics"] = st.session_state.get("weak_topics", {})
        st.success(f"Processed {len(st.session_state['file_names'])} PDF(s), "
                   f"{len(st.session_state['passages'])} searchable passages.")

passages = st.session_state.get("passages", [])
if passages:
    st.caption(f"Loaded documents: {', '.join(st.session_state.get('file_names', []))}")
    tabs = st.tabs(["Study assistant", "Lecture comparison", "Exam practice", "Prompt laboratory", "Weak topics"])

    with tabs[0]:
        st.subheader("Ask your course documents")
        question = st.text_area("What do you want to understand?", placeholder="Explain the five principles of prompt engineering.")
        if st.button("Find answer", key="ask"):
            if not api_key:
                st.error("Enter your API key in the sidebar.")
            elif not question.strip():
                st.warning("Enter a question.")
            else:
                hits = rank_passages(question, passages)
                if not hits:
                    st.warning("No matching passage was found. Try using terms from the lecture.")
                else:
                    with st.spinner("Preparing a source-grounded answer..."):
                        st.markdown(ask_llm(question, build_context(hits)))
                    with st.expander("Retrieved source passages"):
                        for p in hits:
                            st.markdown(f"**{p['file']} — page {p['page']}**")
                            st.write(p["text"])

    with tabs[1]:
        st.subheader("Cross-lecture analysis")
        compare_q = st.text_area("What should be compared across lectures?", placeholder="Compare how the lectures define prompt engineering and discuss its principles.")
        if st.button("Compare lectures", key="compare"):
            if not api_key:
                st.error("Enter your API key in the sidebar.")
            elif not compare_q.strip():
                st.warning("Enter a comparison question.")
            else:
                hits = rank_passages(compare_q, passages, limit=12)
                files_found = sorted(set(p["file"] for p in hits))
                if len(files_found) < 2:
                    st.warning("The retrieved evidence currently covers fewer than two PDFs. Try broader terms.")
                with st.spinner("Comparing retrieved lecture evidence..."):
                    st.markdown(ask_llm(
                        "Compare the relevant ideas across the supplied lecture excerpts. Organize the answer by "
                        "similarities, differences, and a short synthesis. Cite every source-based point. "
                        "Do not claim a lecture discusses something unless its excerpt supports that claim.\n\n"
                        + compare_q, build_context(hits)
                    ))
                with st.expander("Evidence used"):
                    for p in hits:
                        st.markdown(f"**{p['file']} — page {p['page']}**")
                        st.write(p["text"])

    with tabs[2]:
        st.subheader("Lecture-to-exam practice")
        quiz_topic = st.text_input("Quiz topic", placeholder="e.g., few-shot prompting")
        difficulty = st.selectbox("Difficulty", ["Beginner", "Undergraduate", "Advanced"])
        n_questions = st.slider("Number of questions", 3, 10, 5)
        if st.button("Generate practice quiz", key="quiz"):
            if not api_key:
                st.error("Enter your API key in the sidebar.")
            elif not quiz_topic.strip():
                st.warning("Enter a topic.")
            else:
                hits = rank_passages(quiz_topic, passages, limit=10)
                if not hits:
                    st.warning("No relevant source passages found.")
                else:
                    prompt = (
                        f"Create exactly {n_questions} multiple-choice questions at {difficulty} level "
                        f"about {quiz_topic}. Use only the excerpts. Four options A-D, one correct answer. "
                        "Return valid JSON only, as an array of objects with keys: question, options "
                        "(object with A/B/C/D), answer (single letter), explanation, source (filename and page). "
                        "Avoid unsupported details."
                    )
                    with st.spinner("Generating quiz..."):
                        raw = ask_llm(prompt, build_context(hits))
                    try:
                        cleaned = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
                        quiz = json.loads(cleaned)
                        st.session_state["quiz_items"] = quiz
                        st.session_state["quiz_topic"] = quiz_topic
                        st.session_state["quiz_responses"] = {}
                    except Exception:
                        st.error("The model did not return valid quiz JSON. Try generating again.")
                        st.code(raw)
        quiz = st.session_state.get("quiz_items", [])
        if quiz:
            st.markdown(f"### Quiz: {st.session_state.get('quiz_topic','')}")
            with st.form("quiz_form"):
                answers = {}
                for i, item in enumerate(quiz):
                    st.markdown(f"**{i+1}. {item['question']}**")
                    opts = item["options"]
                    choices = [f"{k}. {opts[k]}" for k in ["A","B","C","D"]]
                    chosen = st.radio("Choose one", choices, key=f"q_{i}", index=None)
                    answers[i] = chosen[0] if chosen else None
                submitted = st.form_submit_button("Check answers")
            if submitted:
                correct = 0
                weak = st.session_state.get("weak_topics", {})
                for i, item in enumerate(quiz):
                    ok = answers[i] == item["answer"]
                    correct += int(ok)
                    if not ok:
                        topic_key = st.session_state.get("quiz_topic", "General")
                        weak[topic_key] = weak.get(topic_key, 0) + 1
                    st.markdown(f"**Question {i+1}: {'Correct' if ok else 'Incorrect'}**")
                    if not ok:
                        st.write(f"Correct answer: {item['answer']}. {item['options'][item['answer']]}")
                    st.write(item.get("explanation", ""))
                    st.caption(f"Source: {item.get('source','Check lecture PDF')}")
                st.session_state["weak_topics"] = weak
                st.success(f"Your score: {correct}/{len(quiz)}")

    with tabs[3]:
        st.subheader("Prompt engineering laboratory")
        lab_task = st.text_area("Experiment task", value="Summarize the key concepts and definitions in the selected lecture material.")
        lab_scope = st.selectbox("Evidence scope", ["Top 6 retrieved passages", "Top 12 retrieved passages"])
        if st.button("Run prompt comparison", key="lab"):
            if not api_key:
                st.error("Enter your API key in the sidebar.")
            elif not lab_task.strip():
                st.warning("Enter a task.")
            else:
                limit = 6 if lab_scope.startswith("Top 6") else 12
                hits = rank_passages(lab_task, passages, limit=limit)
                context = build_context(hits)
                basic = lab_task + "\nUse the supplied excerpts."
                engineered = (
                    "Role: You are a careful university teaching assistant.\n"
                    "Task: " + lab_task + "\n"
                    "Constraints: Use only supplied excerpts; cite filename and page for factual claims; "
                    "do not fill gaps with outside knowledge.\n"
                    "Format: Use a short overview, organized key points, definitions, and a final revision recap.\n"
                    "Quality check: Before finalizing, check that each factual claim is supported and citations match."
                )
                c1, c2 = st.columns(2)
                with st.spinner("Running both prompts on the same retrieved evidence..."):
                    out1 = ask_llm(basic, context)
                    out2 = ask_llm(engineered, context)
                with c1:
                    st.markdown("#### Basic prompt")
                    st.code(basic)
                    st.markdown(out1)
                with c2:
                    st.markdown("#### Engineered prompt")
                    st.code(engineered)
                    st.markdown(out2)
                st.info("This is a qualitative side-by-side comparison, not a statistically controlled benchmark.")

    with tabs[4]:
        st.subheader("Topics to revisit")
        weak = st.session_state.get("weak_topics", {})
        if weak:
            for topic, misses in sorted(weak.items(), key=lambda x: x[1], reverse=True):
                st.metric(topic, f"{misses} incorrect answer(s)")
            if st.button("Reset weak-topic record"):
                st.session_state["weak_topics"] = {}
                st.rerun()
        else:
            st.write("No weak topics recorded yet. Complete a practice quiz to start tracking.")
else:
    st.warning("Upload one or more lecture PDFs and click **Process uploaded lecture PDFs** to begin.")

with st.expander("How the system works and its limitations"):
    st.markdown(
        "- PDFs are parsed locally into page-labelled text passages.\n"
        "- A transparent keyword-overlap retriever selects passages relevant to each task.\n"
        "- Selected passages are sent to the model with instructions to cite the filename and page.\n"
        "- Quiz mistakes are tracked in the current Streamlit session only.\n"
        "- Retrieval is lexical, not a full semantic/vector search system; scans without selectable text may not work.\n"
        "- Model-generated answers and citations must be checked against the original PDFs."
    )
