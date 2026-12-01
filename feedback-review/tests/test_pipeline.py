"""Behavior checks for coverage, provenance, merge constraints, and review state."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "feedback_pipeline.py"
spec = importlib.util.spec_from_file_location("pipeline", SCRIPT)
pipeline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pipeline)


class FeedbackPipelineTests(unittest.TestCase):
    def setUp(self):
        self.dataset = pipeline.read_json(ROOT / "examples" / "feedback_demo.json")
        self.knowledge = pipeline.read_json(ROOT / "examples" / "knowledge_demo.json")
        self.policy = pipeline.read_json(ROOT / "references" / "policy.json")
        self.bundle = pipeline.create_bundle(self.dataset, self.knowledge, self.policy)
        self.analysis = pipeline.read_json(ROOT / "examples" / "ai_analysis_demo.json")

    def test_report_preserves_source_and_totals(self):
        files = pipeline.render_reports(self.bundle, self.analysis)
        data = json.loads(files["结果数据.json"])
        self.assertEqual(data["records"], self.dataset["records"])
        self.assertEqual(data["record_count"], 20)
        self.assertEqual(data["group_count"], 11)
        self.assertEqual(sum(data["category_counts"].values()), 20)
        self.assertEqual(data["review_counts"], {"pending": 11})
        self.assertEqual(data["groups"][0]["severity"], "高")

    def test_second_batch_has_independent_size_and_result(self):
        dataset = pipeline.read_json(ROOT / "examples" / "feedback_new.json")
        bundle = pipeline.create_bundle(dataset, self.knowledge, self.policy)
        analysis = pipeline.read_json(ROOT / "examples" / "ai_analysis_new.json")
        data = json.loads(pipeline.render_reports(bundle, analysis)["结果数据.json"])
        self.assertEqual((data["record_count"], data["group_count"]), (8, 6))
        self.assertEqual(sum(data["category_counts"].values()), 8)

    def test_duplicate_input_id_rejected(self):
        self.dataset["records"].append(deepcopy(self.dataset["records"][0]))
        with self.assertRaisesRegex(pipeline.ValidationError, "重复编号"):
            pipeline.create_bundle(self.dataset, self.knowledge, self.policy)

    def test_missing_source_rejected(self):
        self.analysis["groups"] = [g for g in self.analysis["groups"] if g["id"] != "G009"]
        with self.assertRaisesRegex(pipeline.ValidationError, "F018"):
            pipeline.validate_analysis(self.bundle, self.analysis)

    def test_duplicate_group_assignment_rejected(self):
        extra = deepcopy(self.analysis["groups"][0])
        extra["id"] = "G099"
        self.analysis["groups"].append(extra)
        with self.assertRaisesRegex(pipeline.ValidationError, "多个组"):
            pipeline.validate_analysis(self.bundle, self.analysis)

    def test_conflicting_source_conditions_rejected(self):
        missing = self.analysis["groups"][1]
        omitted = self.analysis["groups"][2]
        missing["source_ids"] += omitted["source_ids"]
        missing["evidence"] += omitted["evidence"]
        self.analysis["groups"].remove(omitted)
        with self.assertRaisesRegex(pipeline.ValidationError, "前提冲突"):
            pipeline.validate_analysis(self.bundle, self.analysis)

    def test_unavailable_faq_rejected(self):
        self.analysis["groups"][0]["faq_id"] = "FAQ999"
        with self.assertRaisesRegex(pipeline.ValidationError, "未知FAQ"):
            pipeline.validate_analysis(self.bundle, self.analysis)

    def test_inapplicable_faq_rejected(self):
        self.analysis["groups"][0]["faq_id"] = "FAQ003"
        with self.assertRaisesRegex(pipeline.ValidationError, "不适用"):
            pipeline.validate_analysis(self.bundle, self.analysis)

    def test_invented_evidence_rejected(self):
        self.analysis["groups"][0]["evidence"][0]["quote"] = "这是一个不存在的原文引用"
        with self.assertRaisesRegex(pipeline.ValidationError, "引用不在原话"):
            pipeline.validate_analysis(self.bundle, self.analysis)

    def test_stale_analysis_rejected(self):
        self.dataset["records"][0]["text"] += " 后续新增了一句说明。"
        changed = pipeline.create_bundle(self.dataset, self.knowledge, self.policy)
        with self.assertRaisesRegex(pipeline.ValidationError, "指纹不匹配"):
            pipeline.validate_analysis(changed, self.analysis)

    def test_stale_human_review_rejected(self):
        review = json.loads(pipeline.render_reports(self.bundle, self.analysis)["人工复核.json"])
        self.analysis["groups"][0]["suggestion"] += " 新增一次检查。"
        with self.assertRaisesRegex(pipeline.ValidationError, "重新人工复核"):
            pipeline.render_reports(self.bundle, self.analysis, review)

    def test_partial_review_preserves_pending_groups(self):
        review = json.loads(pipeline.render_reports(self.bundle, self.analysis)["人工复核.json"])
        review["reviewer"] = "测试用复核角色"
        review["decisions"] = [{"group_id": "G001", "decision": "confirmed", "note": "测试确认"}]
        result = json.loads(pipeline.render_reports(self.bundle, self.analysis, review)["结果数据.json"])
        self.assertEqual(result["review_counts"], {"confirmed": 1, "pending": 10})

    def test_existing_output_is_preserved(self):
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder) / "result"
            pipeline.write_folder(destination, {"note.md": "previous result"})
            with self.assertRaisesRegex(pipeline.ValidationError, "已存在"):
                pipeline.write_folder(destination, {"note.md": "new result"})
            self.assertEqual((destination / "note.md").read_text(), "previous result")

    def test_cli_failure_produces_no_result_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            (base / "bundle.json").write_text(pipeline.dump_json(self.bundle), encoding="utf-8")
            self.analysis["groups"].pop()
            (base / "bad.json").write_text(pipeline.dump_json(self.analysis), encoding="utf-8")
            result = subprocess.run([
                sys.executable, "-X", "utf8", str(SCRIPT), "finish",
                "--bundle", str(base / "bundle.json"),
                "--analysis", str(base / "bad.json"),
                "--out", str(base / "output"),
            ], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(result.returncode, 2)
            self.assertIn("F020", result.stderr)
            self.assertFalse((base / "output").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
