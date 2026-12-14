import base64
from app.services.gmail_service import parse_message
def test_parse_message():
    content=base64.urlsafe_b64encode(b"Submit report by Friday").decode().rstrip("=")
    raw={"id":"m1","threadId":"t1","payload":{"mimeType":"text/plain","headers":[
      {"name":"From","value":"Recruiter <r@example.com>"},{"name":"Subject","value":"Report"}],
      "body":{"data":content}}}
    parsed=parse_message(raw)
    assert parsed["sender"]=="r@example.com"
    assert parsed["subject"]=="Report"
    assert "Submit report" in parsed["body"]
