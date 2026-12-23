"""
Clicks the buttons in the Streamlit app (mock provider) and checks nothing crashes.
Run:  python tests/test_app.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import tempfile
from core import llm_client as _lc
_lc.LOG_FILE = os.path.join(tempfile.mkdtemp(), 'calls_log.csv')   # tests must not touch your real log
from streamlit.testing.v1 import AppTest

at = AppTest.from_file(os.path.join(ROOT, "app", "app.py"), default_timeout=60).run()
assert not at.exception, at.exception
print("PASS  app loads, providers:", at.sidebar.selectbox[0].options)

at.button(key="reply_button").click().run()
assert not at.exception and len(at.success) == 3, (at.exception, at.error)
print("PASS  Reply Assistant shows 3 replies")

at.button(key="json_button").click().run()
assert not at.exception and not at.error
print("PASS  JSON Generator works")

at.button(key="quiz_button").click().run()
assert not at.exception and not at.error and len(at.radio) == 5, (at.error, len(at.radio))
at.button(key="check_button").click().run()
assert not at.exception
print("PASS  Quiz Maker: 5 questions, scoring works, score:", at.metric[0].value)

def real_errors():
    # the quiz result boxes above are st.error too, so ignore those
    return [e.value for e in at.error if not e.value.startswith("Q")]


at.button(key="story_button").click().run()
assert not at.exception and not real_errors(), real_errors()
print("PASS  Story Image Creator works")

at.button(key="stream_button").click().run()
assert not at.exception and not real_errors(), real_errors()
print("PASS  Streaming demo works")
print("All app checks passed.")
