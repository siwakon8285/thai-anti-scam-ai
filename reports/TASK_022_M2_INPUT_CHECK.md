# TASK-022 · Track B Input Integrity

CPython 3.14.8 บน Darwin arm64. ส่งข้อความ UTF-8 ที่กำหนดผ่าน pipe และ macOS pseudo-terminal แล้วเทียบ echo กับ INPUT ที่ Runner แสดง. Probe นี้ควบคุมไบต์ที่ป้อนเองและไม่ได้จำลองการกดปุ่มผ่าน Thai IME. Echo ใช้สำหรับตรวจ terminal driver ส่วนผลวิเคราะห์ให้ยึด Runtime trace.

```python
import ast
from io import StringIO
import json
import os
import pty
import subprocess
import sys

from scripts.experiments.owner_human_evaluation_r2 import Evaluation, main
from tests.test_task_022_m2_continuity import INPUT_PAIRS
from thai_ai.normalization import normalize_text

inputs = tuple(text for pair in INPUT_PAIRS for text in pair)
encoded = ("\n".join((*inputs, ":quit")) + "\n").encode()
output = StringIO()
assert main(["B"], input_stream=StringIO(encoded.decode()), output=output) == 0

def rows(text):
    return [ast.literal_eval(row.split("|",1)[1].strip()) for row in text.splitlines()
            if row.startswith("INPUT ")]

assert rows(output.getvalue()) == list(inputs)
command = [sys.executable, "-B", "-m", "scripts.experiments.owner_human_evaluation_r2", "B"]
with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
    piped, stderr = child.communicate(encoded, timeout=20)
    assert child.returncode == 0 and not stderr
assert rows(piped.decode()) == list(inputs)
master, slave = pty.openpty()
try:
    with subprocess.Popen(command, stdin=slave, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
        os.write(master, encoded)
        stdout, stderr = child.communicate(timeout=20)
        assert child.returncode == 0 and not stderr
    os.set_blocking(master, False)
    echo = os.read(master, 8192).decode().splitlines()
    assert rows(stdout.decode()) == list(inputs)
    assert echo == [*inputs, ":quit"]
finally:
    os.close(slave)
    os.close(master)

evaluation = Evaluation("B")
results = []
for raw in inputs:
    row = evaluation.submit(raw)
    results.append(dict(raw=raw, matching_text=normalize_text(raw).matching_text,
                        runtime_input=row.get("INPUT_TRACE", {}).get("runtime_input", "NOT_EXPOSED"),
                        pilot_raw=row.get("INPUT_TRACE", {}).get("pilot_raw", "NOT_EXPOSED"),
                        response=row["RESPONSE"], status=row["STATUS"]))
assert all(item["raw"] == item["matching_text"] for item in results)
print(json.dumps(dict(pipe="MATCH",pty_echo="MATCH",pty_input="MATCH",rows=results),ensure_ascii=False,indent=2))
```
