"""Self-check with a fake API: python3 test_publish.py"""
import os, tempfile, publish
from pathlib import Path

calls = []
def fake(method, url, token, params=None, body=None, headers=None):
    calls.append((method, url.split("/")[-1], params))
    if url.endswith("content_publishing_limit"): return {"data": [{"quota_usage": 1, "config": {"quota_total": 100}}]}
    if url.endswith("/media"): return {"id": "C1", "uri": "https://rupload.facebook.com/ig-api-upload/v26.0/C1"}
    if "rupload" in url: assert headers["file_size"] == "3"; return {"success": True}
    if url.endswith("/C1"): return {"status_code": "FINISHED"}
    if url.endswith("media_publish"): assert params == {"creation_id": "C1"}; return {"id": "M1"}
    if url.endswith("/M1"): return {"permalink": "https://www.instagram.com/reel/x/"}
    raise AssertionError(url)

publish.call = fake
publish.STATE = Path(tempfile.mkdtemp())
os.environ.update(IG_USER_ID="U", IG_ACCESS_TOKEN="T")
v = publish.STATE / "v.mp4"; v.write_bytes(b"abc")

publish.main([str(v), "--caption", "oi"])  # dry run: only the quota call
assert [c[1] for c in calls] == ["content_publishing_limit"], calls
calls.clear()
publish.main([str(v), "--caption", "oi", "--confirm"])
assert [c[1] for c in calls] == ["content_publishing_limit", "media", "C1", "C1", "media_publish", "M1"], calls
assert "instagram.com/reel/x" in (publish.STATE / "log.md").read_text()
print("ok")
