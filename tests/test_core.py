import importlib.util
from pathlib import Path

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"
spec = importlib.util.spec_from_file_location("study_app", APP_PATH)
app = importlib.util.module_from_spec(spec)
# Streamlit calls run during import, so test helpers through a separate AST-safe import is not ideal.
# These tests validate the pure helper logic copied into a minimal namespace from the source module.
import ast
source = APP_PATH.read_text(encoding="utf-8")
tree = ast.parse(source)
selected = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in {
    "split_words", "rank_passages", "build_context", "normalize_model_name", "parse_quiz_json", "explain_api_error"
}]
module = ast.Module(body=selected, type_ignores=[])
namespace = {"re": __import__("re"), "json": __import__("json"), "Counter": __import__("collections").Counter, "Any": object}
exec(compile(module, str(APP_PATH), "exec"), namespace)


def test_keyword_retrieval_ranks_matching_passage_first():
    passages = [
        {"file": "a.pdf", "page": 1, "text": "Retrieval augmented generation uses retrieved passages."},
        {"file": "b.pdf", "page": 2, "text": "Prompt refinement improves instructions."},
    ]
    result = namespace["rank_passages"]("retrieval passages", passages)
    assert result[0]["file"] == "a.pdf"


def test_context_keeps_filename_and_page():
    context = namespace["build_context"]([{"file": "lecture.pdf", "page": 3, "text": "RAG workflow"}])
    assert "lecture.pdf" in context and "PAGE: 3" in context


def test_model_prefix_is_optional():
    assert namespace["normalize_model_name"]("models/example-flash") == "example-flash"
    assert namespace["normalize_model_name"]("example-flash") == "example-flash"


def test_quiz_json_is_validated():
    raw = '[{"question":"What is RAG?","options":{"A":"A","B":"B","C":"C","D":"D"},"answer":"A","explanation":"Because A.","source":"a.pdf p.1"}]'
    quiz = namespace["parse_quiz_json"](raw, 1)
    assert len(quiz) == 1 and quiz[0]["answer"] == "A"


def test_invalid_quiz_answer_is_rejected():
    raw = '[{"question":"Q?","options":{"A":"A","B":"B","C":"C","D":"D"},"answer":"E"}]'
    try:
        namespace["parse_quiz_json"](raw, 1)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid answer letter should be rejected")


def test_api_error_messages_are_actionable():
    class ApiError(Exception):
        def __init__(self, code, message):
            super().__init__(message)
            self.code = code

    explain = namespace["explain_api_error"]
    assert "Wait" in explain(ApiError(503, "high demand"))
    assert "model" in explain(ApiError(404, "not found")).lower()
    assert "quota" in explain(ApiError(429, "resource exhausted")).lower()
    assert "API key" in explain(ApiError(401, "unauthenticated"))
