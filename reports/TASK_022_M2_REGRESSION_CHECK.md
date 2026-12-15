# TASK-022 M2 · Local regression by frozen test ID

ใช้ test IDs จาก Milestone 1 พร้อมบันทึกผลเสียและ Skip ระดับ subtest. รันจาก repository root ด้วยคำสั่งในรายงาน Milestone 2. Exit 1 เมื่อ suite ยังมี baseline failure. รันชุด TASK-022 เพิ่มเติมแยกต่างหาก. Full Suite รวม owner-only Git integrity checks จึงอยู่ในขั้น Owner.

```python
from collections import Counter
import io
import json
import sys
import unittest

with open("reports/TASK_022_M1_LEXICAL_REGRESSION.json", encoding="utf-8") as stream:
    baseline = json.load(stream)


class Result(unittest.TextTestResult):
    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.methods = {}
        self.subtests = {}

    def addSuccess(self, test):
        self.methods[test.id()] = "PASS"
        super().addSuccess(test)

    def addFailure(self, test, err):
        self.methods[test.id()] = "FAIL"
        super().addFailure(test, err)

    def addError(self, test, err):
        self.methods[test.id()] = "ERROR"
        super().addError(test, err)

    def addSkip(self, test, reason):
        if isinstance(test, unittest.case._SubTest):
            self.subtests[test.id()] = "SKIP"
        else:
            self.methods[test.id()] = "SKIP"
        super().addSkip(test, reason)

    def addSubTest(self, test, subtest, err):
        if err:
            self.methods[test.id()] = "SUBTEST_RED"
            self.subtests[subtest.id()] = "FAIL" if issubclass(err[0], test.failureException) else "ERROR"
        else:
            self.methods.setdefault(test.id(), "PASS")
        super().addSubTest(test, subtest, err)


ids = tuple(baseline["methods"])
assert all(not name.startswith("tests.test_development_runner.") for name in ids)
suite = unittest.defaultTestLoader.loadTestsFromNames(ids)
log = io.StringIO()
result = unittest.TextTestRunner(stream=log, verbosity=0, resultclass=Result).run(suite)
assert result.testsRun == len(ids)
changes = {}
for key in ("methods", "subtests"):
    now, before = getattr(result, key), baseline[key]
    changes[key] = {
        name: [before.get(name), now.get(name)]
        for name in sorted(before.keys() | now.keys()) if before.get(name) != now.get(name)
    }
print(json.dumps(dict(tests=result.testsRun, methods=result.methods, subtests=result.subtests,
                      deltas=changes, counts=Counter(result.methods.values()), failures=len(result.failures),
                      errors=len(result.errors), skipped=len(result.skipped),
                      exit_status=int(not result.wasSuccessful()), summary=log.getvalue().splitlines()[-2:]),
                 ensure_ascii=False, indent=2))
sys.exit(not result.wasSuccessful())
```
