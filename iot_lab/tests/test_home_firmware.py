"""FW-01 host C++ unit tests and Python <-> C++ measurement-v1 parity tests."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import mongomock

TESTS_DIR = Path(__file__).resolve().parent
IOT_LAB_DIR = TESTS_DIR.parent
ROOT_DIR = IOT_LAB_DIR.parent
sys.path.insert(0, str(IOT_LAB_DIR))
sys.path.insert(0, str(TESTS_DIR))

import check_fw05_readiness
import check_mqtt
import collector
import measurement_contract
import measurement_results
import measurement_service
import measurement_status
from health_records import Actor, HealthRecords
from health_records_demo import ASSESSMENT_A, ADMIN, OPERATOR, SITE, seed_demo
from model import validate as validate_raw
from storage import MongoStore
from test_firmware_contract import packet as raw_packet


class HomeFirmwareTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp_dir = tempfile.TemporaryDirectory()
        cls.binary = Path(cls.tmp_dir.name) / ("home_measurement_test.exe" if os.name == "nt" else "home_measurement_test")
        cpp = TESTS_DIR / "cpp" / "home_measurement_test.cpp"
        cmd = [
            "c++",
            "-std=c++17",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-I",
            str(ROOT_DIR / "firmware" / "HealthRawDirect"),
            str(cpp),
            "-o",
            str(cls.binary),
        ]
        compiled = subprocess.run(cmd, cwd=ROOT_DIR, capture_output=True, text=True)
        if compiled.returncode != 0:
            raise AssertionError(f"C++ test compile failed:\n{compiled.stdout}\n{compiled.stderr}")

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def test_cpp_unit_suite_passes_cleanly(self):
        res = subprocess.run([str(self.binary)], cwd=ROOT_DIR, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, msg=res.stdout + "\n" + res.stderr)
        self.assertIn("PASS: home_measurement_test", res.stdout)

    def test_build_mode_macro_selection_compiles_for_both_modes(self):
        probe_src = Path(self.tmp_dir.name) / "mode_probe.cpp"
        probe_src.write_text(
            '#include "BuildMode.h"\n'
            'int main() { return FIRMWARE_MODE; }\n',
            encoding="utf-8",
        )
        for flag, expected in [(None, 1), ("-DFIRMWARE_MODE=1", 1), ("-DFIRMWARE_MODE=2", 2)]:
            exe = Path(self.tmp_dir.name) / f"mode_{expected}.exe"
            cmd = ["c++", "-std=c++17", "-I", str(ROOT_DIR / "firmware" / "HealthRawDirect")]
            if flag:
                cmd.append(flag)
            cmd.extend([str(probe_src), "-o", str(exe)])
            c = subprocess.run(cmd, cwd=ROOT_DIR, capture_output=True, text=True)
            self.assertEqual(c.returncode, 0, msg=c.stderr)
            r = subprocess.run([str(exe)], cwd=ROOT_DIR)
            self.assertEqual(r.returncode, expected)

    def test_cpp_backend_end_to_end_contract_and_reconcile_parity(self):
        now = [datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)]
        now_s = int(now[0].timestamp())
        device_id = "TEST-HOME-FW"
        boot_id = "boot_" + "4" * 32

        db = mongomock.MongoClient(tz_aware=True).fw01_parity_test
        records = HealthRecords(db, clock=lambda: now[0], transaction_runner=lambda fn: fn(None))
        records.setup()
        seed_demo(records)
        operator = Actor(OPERATOR, SITE)
        admin = Actor(ADMIN, SITE)
        service = measurement_service.MeasurementService(records)
        service.setup()
        service.register_device(admin, device_id)
        processor = measurement_status.MeasurementStatus(service)
        processor.setup()
        results = measurement_results.MeasurementResults(processor)
        results.setup()
        records.submit_assessment(operator, ASSESSMENT_A, 1)
        store = MongoStore.__new__(MongoStore)
        store.db = db

        def outbox_payload(topic_suffix: str) -> str:
            sent = []

            class CapPub:
                def publish(self, topic, payload, **kwargs):
                    sent.append((topic, payload))
                    return type("R", (), {"rc": 0})()

            service.tick(CapPub())
            for topic, payload in reversed(sent):
                if topic.endswith(topic_suffix):
                    return payload
            raise AssertionError(f"no {topic_suffix} published")

        # Launch persistent C++ Controller REPL representing ESP32 HOME_ASSESSMENT firmware
        proc = subprocess.Popen(
            [str(self.binary), "--wire-repl", device_id, boot_id],
            cwd=ROOT_DIR,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            def step_cpp(cmd_line: str):
                proc.stdin.write(cmd_line + "\n")
                proc.stdin.flush()
                line = proc.stdout.readline().strip()
                self.assertTrue(line, msg="C++ REPL closed unexpectedly")
                return line

            # 1. Backend probes device -> C++ handles query -> backend records device_observation
            service.probe_device(operator, device_id)
            q_json = outbox_payload("/measurement_control")
            ds_line = step_cpp(f"CMD {now_s} 1000 1 1 0 {q_json}")
            self.assertTrue(ds_line.startswith("DEVICE_STATUS "), msg=ds_line)
            ds = json.loads(ds_line.split(" ", 1)[1])
            measurement_contract.validate_message("device_status", ds)
            service.record_device_observation(f"iot/{device_id}/measurement_status", ds)

            # 2. Backend creates request -> C++ receives start -> accepted + waiting_confirmation
            req = service.create_request(operator, ASSESSMENT_A, device_id, "op_" + "a" * 32)
            start_json = outbox_payload("/measurement_control")
            proc.stdin.write(f"CMD {now_s} 1500 1 1 0 {start_json}\n")
            proc.stdin.flush()
            st_accepted_line = proc.stdout.readline().strip()
            st_wait_line = proc.stdout.readline().strip()
            self.assertTrue(st_accepted_line.startswith("STATUS "), msg=st_accepted_line)
            self.assertTrue(st_wait_line.startswith("STATUS "), msg=st_wait_line)

            st_accepted = json.loads(st_accepted_line.split(" ", 1)[1])
            st_wait = json.loads(st_wait_line.split(" ", 1)[1])
            for st in (st_accepted, st_wait):
                measurement_contract.validate_message("status", st)
                self.assertEqual(st["digest"], measurement_contract.status_digest(st))

            ack_1 = processor.ingest_status(f"iot/{device_id}/measurement_status", st_accepted)
            self.assertTrue(ack_1["saved"])
            self.assertFalse(ack_1["finalized"])
            ack_2 = processor.ingest_status(f"iot/{device_id}/measurement_status", st_wait)
            self.assertTrue(ack_2["saved"])
            self.assertFalse(ack_2["finalized"])

            # Verify ACK parsing in C++ without unlocking raw delete
            ack_1_reply = step_cpp(f"ACK 0 {json.dumps(ack_1, separators=(',', ':'))}")
            self.assertIn("applied=0", ack_1_reply)  # rev 1 superseded by rev 2
            ack_2_reply = step_cpp(f"ACK 0 {json.dumps(ack_2, separators=(',', ':'))}")
            self.assertIn("applied=1 can_delete=0 active=1", ack_2_reply)

            # 3. User presses GPIO33 -> waiting_contact -> acquiring -> commits raw -> complete
            st_contact = json.loads(step_cpp(f"CONFIRM {now_s + 2} 3500").split(" ", 1)[1])
            st_acq = json.loads(step_cpp(f"ACQUIRING {now_s + 3} 4500").split(" ", 1)[1])
            st_up = json.loads(step_cpp(f"COMMIT {now_s + 19} 20500").split(" ", 1)[1])
            st_done = json.loads(step_cpp(f"UPLOADED {now_s + 22} 23500").split(" ", 1)[1])

            red = [70000 + (i % 17) for i in range(1500)]
            ir = [80000 + (i % 23) for i in range(1500)]
            expected_sha = measurement_contract.samples_digest(red, ir)
            self.assertEqual(st_done["samples_sha256"], expected_sha)
            self.assertEqual(st_done["session_id"], st_accepted["session_id"])

            # Save raw batches into Mongo as collector would
            for b in range(1, 31):
                pkt = raw_packet(b)
                start_i = (b - 1) * 50
                pkt.update(
                    device_id=device_id,
                    session_id=st_accepted["session_id"],
                    red=red[start_i : start_i + 50],
                    ir=ir[start_i : start_i + 50],
                )
                parsed = validate_raw(json.dumps(pkt), f"iot/{device_id}/raw", now[0])
                store.save_raw(parsed)
                processor.note_raw(device_id, st_accepted["session_id"])

            for st in (st_contact, st_acq, st_up, st_done):
                measurement_contract.validate_message("status", st)
                ack = processor.ingest_status(f"iot/{device_id}/measurement_status", st)
                self.assertTrue(ack["saved"])

            # Before worker finalizes, C++ MUST deny deleting raw
            self.assertIn("DELETE_DENIED", step_cpp("DELETE_RAW"))

            # Worker verifies raw + assignment + DATA-05 saves technical result + emits finalized=true ACK
            sent_acks = []
            pub = type(
                "Pub",
                (),
                {"publish": lambda _self, t, p, **kw: sent_acks.append((t, json.loads(p))) or type("R", (), {"rc": 0})()},
            )()
            processor.reconcile_pending()
            self.assertEqual(results.tick(), 1)
            processor.flush_acks(pub)

            self.assertTrue(sent_acks, msg="finalized status_ack expected")
            final_topic, final_ack = sent_acks[-1]
            self.assertEqual(final_topic, f"iot/{device_id}/measurement_status_ack")
            self.assertTrue(final_ack["saved"])
            self.assertTrue(final_ack["finalized"])

            # Feed finalized ACK into C++ -> allows raw deletion -> clears active manifest
            ack_final_res = step_cpp(f"ACK 1 {json.dumps(final_ack, separators=(',', ':'))}")
            self.assertIn("applied=1 can_delete=1", ack_final_res)
            self.assertIn("DELETED active=0", step_cpp("DELETE_RAW"))

            # Reconcile query proves idle & releases lease
            now[0] = now[0] + timedelta(seconds=25)
            service.probe_device(operator, device_id)
            q2_json = outbox_payload("/measurement_control")
            ds2 = json.loads(step_cpp(f"CMD {int(now[0].timestamp())} 25000 1 1 0 {q2_json}").split(" ", 1)[1])
            measurement_contract.validate_message("device_status", ds2)
            self.assertEqual(ds2["phase"], "idle")
            self.assertEqual(ds2["last_fence"], req["fence"])
            self.assertEqual(ds2["raw_pending"], 0)
            self.assertEqual(ds2["metadata_pending"], 0)
            service.record_device_observation(f"iot/{device_id}/measurement_status", ds2)
            self.assertIsNone(db.device_leases.find_one({"_id": device_id})["owner_request"])
        finally:
            for stream in (proc.stdin, proc.stdout, proc.stderr):
                if stream is not None:
                    stream.close()
            proc.terminate()
            proc.wait(timeout=5)

    def test_cpp_backend_remote_cancel_parity(self):
        now = [datetime(2026, 12, 1, 11, 0, 0, tzinfo=timezone.utc)]
        now_s = int(now[0].timestamp())
        device_id = "TEST-HOME-CANCEL"
        boot_id = "boot_" + "7" * 32

        db = mongomock.MongoClient(tz_aware=True).fw01_cancel_parity_test
        records = HealthRecords(db, clock=lambda: now[0], transaction_runner=lambda fn: fn(None))
        records.setup()
        seed_demo(records)
        operator = Actor(OPERATOR, SITE)
        admin = Actor(ADMIN, SITE)
        service = measurement_service.MeasurementService(records)
        service.setup()
        service.register_device(admin, device_id)
        processor = measurement_status.MeasurementStatus(service)
        processor.setup()
        records.submit_assessment(operator, ASSESSMENT_A, 1)

        def outbox_find(cmd_type: str) -> str:
            sent = []

            class CapPub:
                def publish(self, topic, payload, **kwargs):
                    sent.append((topic, payload))
                    return type("R", (), {"rc": 0})()

            service.tick(CapPub())
            for topic, payload in reversed(sent):
                if topic.endswith("/measurement_control") and json.loads(payload)["type"] == cmd_type:
                    return payload
            raise AssertionError(f"no {cmd_type} published in {[json.loads(p)['type'] for _, p in sent]}")

        proc = subprocess.Popen(
            [str(self.binary), "--wire-repl", device_id, boot_id],
            cwd=ROOT_DIR,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            def step_cpp(cmd_line: str):
                proc.stdin.write(cmd_line + "\n")
                proc.stdin.flush()
                line = proc.stdout.readline().strip()
                self.assertTrue(line, msg="C++ REPL closed unexpectedly")
                return line

            service.probe_device(operator, device_id)
            q_json = outbox_find("query")
            ds = json.loads(step_cpp(f"CMD {now_s} 1000 1 1 0 {q_json}").split(" ", 1)[1])
            service.record_device_observation(f"iot/{device_id}/measurement_status", ds)

            req = service.create_request(operator, ASSESSMENT_A, device_id, "op_" + "b" * 32)
            start_json = outbox_find("start")
            proc.stdin.write(f"CMD {now_s} 1500 1 1 0 {start_json}\n")
            proc.stdin.flush()
            st_acc = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            st_wait = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_acc)
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_wait)

            # Operator cancels remotely via MeasurementService -> C++ accepts cancel -> finalized=true ACK
            service.cancel_request(operator, req["_id"])
            cancel_json = outbox_find("cancel")
            st_canc = json.loads(step_cpp(f"CMD {now_s + 3} 4500 1 1 0 {cancel_json}").split(" ", 1)[1])
            measurement_contract.validate_message("status", st_canc)
            self.assertEqual(st_canc["state"], "cancelled")
            self.assertEqual(st_canc["reason"], "cancelled_by_operator")
            ack = processor.ingest_status(f"iot/{device_id}/measurement_status", st_canc)
            self.assertTrue(ack["saved"])
            self.assertTrue(ack["finalized"])
            ack_res = step_cpp(f"ACK 0 {json.dumps(ack, separators=(',', ':'))}")
            self.assertIn("applied=1", ack_res)

            now[0] = now[0] + timedelta(seconds=20)
            service.probe_device(operator, device_id)
            q2 = outbox_find("query")
            ds2 = json.loads(step_cpp(f"CMD {int(now[0].timestamp())} 20000 1 1 0 {q2}").split(" ", 1)[1])
            self.assertEqual(ds2["phase"], "idle")
            self.assertEqual(ds2["metadata_pending"], 0)
            service.record_device_observation(f"iot/{device_id}/measurement_status", ds2)
            self.assertIsNone(db.device_leases.find_one({"_id": device_id})["owner_request"])
        finally:
            for stream in (proc.stdin, proc.stdout, proc.stderr):
                if stream is not None:
                    stream.close()
            proc.terminate()
            proc.wait(timeout=5)

    def test_fw02_faults_timeout_flash_cancel_and_reboot_parity(self):
        now = [datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)]
        device_id = "TEST-HOME-FW02"
        boot_1 = "boot_" + "5" * 32
        boot_2 = "boot_" + "8" * 32

        db = mongomock.MongoClient(tz_aware=True).fw02_faults_parity_test
        records = HealthRecords(db, clock=lambda: now[0], transaction_runner=lambda fn: fn(None))
        records.setup()
        seed_demo(records)
        operator = Actor(OPERATOR, SITE)
        admin = Actor(ADMIN, SITE)
        service = measurement_service.MeasurementService(records)
        service.setup()
        service.register_device(admin, device_id)
        processor = measurement_status.MeasurementStatus(service)
        processor.setup()
        records.submit_assessment(operator, ASSESSMENT_A, 1)

        def outbox_find(cmd_type: str) -> str:
            sent = []

            class CapPub:
                def publish(self, topic, payload, **kwargs):
                    sent.append((topic, payload))
                    return type("R", (), {"rc": 0})()

            service.tick(CapPub())
            for topic, payload in reversed(sent):
                if topic.endswith("/measurement_control") and json.loads(payload)["type"] == cmd_type:
                    return payload
            raise AssertionError(f"no {cmd_type} published")

        proc = subprocess.Popen(
            [str(self.binary), "--wire-repl", device_id, boot_1],
            cwd=ROOT_DIR,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            def step_cpp(cmd_line: str):
                proc.stdin.write(cmd_line + "\n")
                proc.stdin.flush()
                line = proc.stdout.readline().strip()
                self.assertTrue(line, msg="C++ REPL closed unexpectedly")
                return line

            def probe_and_observe(up_ms: int):
                service.probe_device(operator, device_id)
                q_json = outbox_find("query")
                ds = json.loads(step_cpp(f"CMD {int(now[0].timestamp())} {up_ms} 1 1 0 {q_json}").split(" ", 1)[1])
                measurement_contract.validate_message("device_status", ds)
                service.record_device_observation(f"iot/{device_id}/measurement_status", ds)
                return ds

            probe_and_observe(1000)

            # 1. Contact timeout -> backend finalizes -> re-measure requires NEW request
            req_1 = service.create_request(operator, ASSESSMENT_A, device_id, "op_" + "c" * 32)
            start_1 = outbox_find("start")
            proc.stdin.write(f"CMD {int(now[0].timestamp())} 1500 1 1 0 {start_1}\n")
            proc.stdin.flush()
            st_acc_1 = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            st_wait_1 = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_acc_1)
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_wait_1)

            st_conf_1 = json.loads(step_cpp(f"CONFIRM {int(now[0].timestamp()) + 2} 3500").split(" ", 1)[1])
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_conf_1)

            # Advance clock past contact search deadline
            now[0] = now[0] + timedelta(seconds=62)
            st_to = json.loads(step_cpp(f"TIMEOUT {int(now[0].timestamp())} 63500").split(" ", 1)[1])
            measurement_contract.validate_message("status", st_to)
            self.assertEqual(st_to["state"], "failed")
            self.assertEqual(st_to["reason"], "contact_timeout")
            self.assertEqual(st_to["session_id"], st_acc_1["session_id"])

            ack_to = processor.ingest_status(f"iot/{device_id}/measurement_status", st_to)
            self.assertTrue(ack_to["finalized"])
            self.assertIn("active=0", step_cpp(f"ACK 0 {json.dumps(ack_to, separators=(',', ':'))}"))
            probe_and_observe(64000)
            self.assertIsNone(db.device_leases.find_one({"_id": device_id})["owner_request"])

            # 2. Sensor error mid-capture on second request -> new session_id -> finalized -> lease released
            req_2 = service.create_request(operator, ASSESSMENT_A, device_id, "op_" + "d" * 32)
            self.assertGreater(req_2["fence"], req_1["fence"])
            start_2 = outbox_find("start")
            proc.stdin.write(f"CMD {int(now[0].timestamp())} 65000 1 1 0 {start_2}\n")
            proc.stdin.flush()
            st_acc_2 = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            st_wait_2 = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            self.assertNotEqual(st_acc_2["session_id"], st_acc_1["session_id"])
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_acc_2)
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_wait_2)
            processor.ingest_status(
                f"iot/{device_id}/measurement_status",
                json.loads(step_cpp(f"CONFIRM {int(now[0].timestamp()) + 1} 66000").split(" ", 1)[1]),
            )
            processor.ingest_status(
                f"iot/{device_id}/measurement_status",
                json.loads(step_cpp(f"ACQUIRING {int(now[0].timestamp()) + 2} 67000").split(" ", 1)[1]),
            )
            st_sens = json.loads(step_cpp(f"FAIL sensor_error {int(now[0].timestamp()) + 5} 70000").split(" ", 1)[1])
            measurement_contract.validate_message("status", st_sens)
            self.assertEqual(st_sens["state"], "failed")
            self.assertEqual(st_sens["reason"], "sensor_error")
            ack_sens = processor.ingest_status(f"iot/{device_id}/measurement_status", st_sens)
            self.assertTrue(ack_sens["finalized"])
            step_cpp(f"ACK 0 {json.dumps(ack_sens, separators=(',', ':'))}")
            now[0] = now[0] + timedelta(seconds=20)
            probe_and_observe(71000)
            self.assertIsNone(db.device_leases.find_one({"_id": device_id})["owner_request"])

            # 3. Mid-capture power loss/reset -> REBOOT recovers cleanly with interrupted -> new boot_id
            req_3 = service.create_request(operator, ASSESSMENT_A, device_id, "op_" + "e" * 32)
            self.assertGreater(req_3["fence"], req_2["fence"])
            start_3 = outbox_find("start")
            proc.stdin.write(f"CMD {int(now[0].timestamp())} 72000 1 1 0 {start_3}\n")
            proc.stdin.flush()
            st_acc_3 = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            st_wait_3 = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_acc_3)
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_wait_3)
            processor.ingest_status(
                f"iot/{device_id}/measurement_status",
                json.loads(step_cpp(f"CONFIRM {int(now[0].timestamp()) + 1} 73000").split(" ", 1)[1]),
            )

            now[0] = now[0] + timedelta(seconds=5)
            st_reboot = json.loads(step_cpp(f"REBOOT {boot_2} 0 {int(now[0].timestamp())} 500").split(" ", 1)[1])
            measurement_contract.validate_message("status", st_reboot)
            self.assertEqual(st_reboot["boot_id"], boot_2)
            self.assertEqual(st_reboot["state"], "failed")
            self.assertEqual(st_reboot["reason"], "interrupted")
            self.assertEqual(st_reboot["session_id"], st_acc_3["session_id"])
            ack_rb = processor.ingest_status(f"iot/{device_id}/measurement_status", st_reboot)
            self.assertTrue(ack_rb["finalized"])
            step_cpp(f"ACK 0 {json.dumps(ack_rb, separators=(',', ':'))}")
            now[0] = now[0] + timedelta(seconds=20)
            ds_idle = probe_and_observe(21000)
            self.assertEqual(ds_idle["boot_id"], boot_2)
            self.assertEqual(ds_idle["phase"], "idle")
            self.assertEqual(ds_idle["last_fence"], req_3["fence"])
            self.assertIsNone(db.device_leases.find_one({"_id": device_id})["owner_request"])

            # 4. Button cancel after raw commit (UPLOADING) keeps raw until finalized=true
            req_4 = service.create_request(operator, ASSESSMENT_A, device_id, "op_" + "f" * 32)
            self.assertGreater(req_4["fence"], req_3["fence"])
            start_4 = outbox_find("start")
            proc.stdin.write(f"CMD {int(now[0].timestamp())} 22000 1 1 0 {start_4}\n")
            proc.stdin.flush()
            st_acc_4 = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            st_wait_4 = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_acc_4)
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_wait_4)
            processor.ingest_status(
                f"iot/{device_id}/measurement_status",
                json.loads(step_cpp(f"CONFIRM {int(now[0].timestamp()) + 1} 23000").split(" ", 1)[1]),
            )
            processor.ingest_status(
                f"iot/{device_id}/measurement_status",
                json.loads(step_cpp(f"ACQUIRING {int(now[0].timestamp()) + 2} 24000").split(" ", 1)[1]),
            )
            st_up_4 = json.loads(step_cpp(f"COMMIT {int(now[0].timestamp()) + 18} 40000").split(" ", 1)[1])
            processor.ingest_status(f"iot/{device_id}/measurement_status", st_up_4)
            st_btn_canc = json.loads(step_cpp(f"CANCEL_BTN {int(now[0].timestamp()) + 19} 41000").split(" ", 1)[1])
            measurement_contract.validate_message("status", st_btn_canc)
            self.assertEqual(st_btn_canc["state"], "cancelled")
            self.assertEqual(st_btn_canc["reason"], "cancelled_on_device")
            self.assertEqual(st_btn_canc["sample_count"], 1500)
            self.assertIn("DELETE_DENIED", step_cpp("DELETE_RAW"))

            red = [70000 + (i % 17) for i in range(1500)]
            ir = [80000 + (i % 23) for i in range(1500)]
            store = MongoStore.__new__(MongoStore)
            store.db = db
            for b in range(1, 31):
                pkt = raw_packet(b)
                start_i = (b - 1) * 50
                pkt.update(
                    device_id=device_id,
                    session_id=st_acc_4["session_id"],
                    red=red[start_i : start_i + 50],
                    ir=ir[start_i : start_i + 50],
                )
                store.save_raw(validate_raw(json.dumps(pkt), f"iot/{device_id}/raw", now[0]))
                processor.note_raw(device_id, st_acc_4["session_id"])

            ack_4_wait = processor.ingest_status(f"iot/{device_id}/measurement_status", st_btn_canc)
            self.assertTrue(ack_4_wait["saved"])
            processor.reconcile_pending()
            sent_4 = []
            pub_4 = type(
                "Pub4",
                (),
                {"publish": lambda _s, t, p, **kw: sent_4.append((t, json.loads(p))) or type("R", (), {"rc": 0})()},
            )()
            processor.flush_acks(pub_4)
            # Even with raw present, backend finalizes cancelled status or keeps reconciling cleanly:
            # verify C++ obeys finalized flag strictly and refuses early delete before finalized=true.
            step_cpp(f"ACK 1 {json.dumps(ack_4_wait, separators=(',', ':'))}")
            if not ack_4_wait["finalized"]:
                self.assertIn("DELETE_DENIED", step_cpp("DELETE_RAW"))
                self.assertTrue(sent_4 and sent_4[-1][1]["finalized"], msg="backend finalized ACK expected")
                self.assertIn("can_delete=1", step_cpp(f"ACK 1 {json.dumps(sent_4[-1][1], separators=(',', ':'))}"))
            self.assertIn("DELETED active=0", step_cpp("DELETE_RAW"))
            now[0] = now[0] + timedelta(seconds=25)
            ds_done = probe_and_observe(42000)
            self.assertEqual(ds_done["phase"], "idle")
            self.assertEqual(ds_done["last_fence"], req_4["fence"])
        finally:
            for stream in (proc.stdin, proc.stdout, proc.stderr):
                if stream is not None:
                    stream.close()
            proc.terminate()
            proc.wait(timeout=5)

    def test_fw03_worker_collector_non_retained_acl_and_reminder_isolation(self):
        now = [datetime(2026, 12, 1, 13, 0, 0, tzinfo=timezone.utc)]
        device_id = "TEST-HOME-FW03"
        boot_id = "boot_" + "3" * 32

        db = mongomock.MongoClient(tz_aware=True).fw03_mqtt_acl_test
        records = HealthRecords(db, clock=lambda: now[0], transaction_runner=lambda fn: fn(None))
        records.setup()
        seed_demo(records)
        operator = Actor(OPERATOR, SITE)
        admin = Actor(ADMIN, SITE)
        service = measurement_service.MeasurementService(records)
        service.setup()
        service.register_device(admin, device_id)
        processor = measurement_status.MeasurementStatus(service)
        processor.setup()
        records.submit_assessment(operator, ASSESSMENT_A, 1)

        published = []
        acks_sent = []

        class FakeMqttClient:
            def __init__(self):
                self.subscriptions = []
                self.on_connect = None
                self.on_message = None

            def subscribe(self, topic, qos=0):
                self.subscriptions.append((topic, qos))
                return (0, len(self.subscriptions))

            def publish(self, topic, payload, qos=0, retain=False):
                published.append((topic, payload, qos, retain))
                return type("R", (), {"rc": 0})()

            def ack(self, mid, qos):
                acks_sent.append((mid, qos))

            def disconnect(self):
                pass

        store = MongoStore.__new__(MongoStore)
        store.db = db
        monitor = type("Mon", (), {"confirm": lambda *_a: None})()
        client = FakeMqttClient()
        collector.configure_callbacks(client, store, monitor, measurement=service, statuses=processor)

        # Verify collector subscribes to iot/+/measurement_status at QoS 1
        reason_ok = type("Reason", (), {"is_failure": False})()
        client.on_connect(client, None, {}, reason_ok, None)
        self.assertIn(("iot/+/measurement_status", 1), client.subscriptions)

        # 1. Worker query/control publish is strictly QoS=1, retain=False on iot/<device>/measurement_control
        service.probe_device(operator, device_id)
        service.tick(client)
        ctrl_msgs = [p for p in published if p[0] == f"iot/{device_id}/measurement_control"]
        self.assertTrue(ctrl_msgs)
        for topic, payload, qos, retain in ctrl_msgs:
            self.assertEqual(topic, f"iot/{device_id}/measurement_control")
            self.assertEqual(qos, 1)
            self.assertFalse(retain)

        # 2. Retained device_status / measurement_status and spoofed cross-device topic must be rejected
        q_cmd = json.loads(ctrl_msgs[-1][1])
        valid_ds = {
            "schema_version": 1,
            "type": "device_status",
            "device_id": device_id,
            "command_id": q_cmd["command_id"],
            "boot_id": boot_id,
            "active_request_id": None,
            "active_fence": None,
            "last_fence": 0,
            "phase": "idle",
            "raw_pending": 0,
            "metadata_pending": 0,
            "clock_synced": True,
            "uptime_ms": 1000,
        }
        client.on_message(
            client,
            None,
            type("M", (), {"topic": f"iot/{device_id}/measurement_status", "payload": json.dumps(valid_ds).encode(), "retain": True, "qos": 1, "mid": 10})(),
        )
        self.assertEqual(db.device_observations.count_documents({}), 0)

        client.on_message(
            client,
            None,
            type("M", (), {"topic": "iot/OTHER-DEVICE/measurement_status", "payload": json.dumps(valid_ds).encode(), "retain": False, "qos": 1, "mid": 11})(),
        )
        self.assertEqual(db.device_observations.count_documents({}), 0)

        # Non-retained matching topic succeeds
        client.on_message(
            client,
            None,
            type("M", (), {"topic": f"iot/{device_id}/measurement_status", "payload": json.dumps(valid_ds).encode(), "retain": False, "qos": 1, "mid": 12})(),
        )
        self.assertEqual(db.device_observations.count_documents({}), 1)

        # 3. MeasurementStatus ACK publish via collector is strictly QoS=1, retain=False on iot/<device>/measurement_status_ack
        req = service.create_request(operator, ASSESSMENT_A, device_id, "op_" + "e" * 32)
        st = {
            "schema_version": 1,
            "type": "measurement_status",
            "device_id": device_id,
            "request_id": req["_id"],
            "lease_token": req["lease_token"],
            "fence": req["fence"],
            "boot_id": boot_id,
            "revision": 1,
            "session_id": f"{device_id}-abc-1",
            "state": "accepted",
            "reason": "none",
            "sample_count": 0,
            "samples_sha256": None,
            "clock_synced": True,
            "reported_at_s": int(now[0].timestamp()),
            "uptime_ms": 2000,
        }
        st["digest"] = measurement_contract.status_digest(st)
        client.on_message(
            client,
            None,
            type("M", (), {"topic": f"iot/{device_id}/measurement_status", "payload": json.dumps(st).encode(), "retain": False, "qos": 1, "mid": 13})(),
        )
        ack_msgs = [p for p in published if p[0] == f"iot/{device_id}/measurement_status_ack"]
        self.assertEqual(len(ack_msgs), 1)
        self.assertEqual(ack_msgs[0][2], 1)
        self.assertFalse(ack_msgs[0][3])

        # 4. Reminder control topic payloads are never accepted as measurement commands by C++ HomeMeasure::JsonWire
        proc = subprocess.Popen(
            [str(self.binary), "--wire-repl", device_id, boot_id],
            cwd=ROOT_DIR,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            reminder_payload = json.dumps(
                {
                    "device_id": device_id,
                    "event_id": "a" * 64,
                    "event": "measurement_due",
                    "expires_at": int(now[0].timestamp()) + 120,
                }
            )
            proc.stdin.write(f"CMD {int(now[0].timestamp())} 3000 1 1 0 {reminder_payload}\n")
            proc.stdin.flush()
            reply = proc.stdout.readline().strip()
            self.assertEqual(reply, "REJECTED_WIRE")
        finally:
            for stream in (proc.stdin, proc.stdout, proc.stderr):
                if stream is not None:
                    stream.close()
            proc.terminate()
            proc.wait(timeout=5)

    def test_check_mqtt_home_subscribes_measurement_status(self):
        subs = []

        class FakeCheckClient:
            def __init__(self, *_a, **_kw):
                self.on_connect = None
                self.on_subscribe = None

            def username_pw_set(self, *_a):
                pass

            def tls_set(self, **_kw):
                pass

            def connect(self, *_a, **_kw):
                reason = type("R", (), {"is_failure": False})()
                self.on_connect(self, None, {}, reason, None)

            def subscribe(self, items, qos=0):
                topics = [t for t, _q in items] if isinstance(items, list) else [(items, qos)]
                subs.extend(items if isinstance(items, list) else [(items, qos)])
                ok_code = type("C", (), {"is_failure": False})()
                self.on_subscribe(self, None, 1, [ok_code for _ in topics], None)

            def loop_start(self):
                pass

            def disconnect(self):
                pass

            def loop_stop(self):
                pass

        with unittest.mock.patch.object(check_mqtt.mqtt, "Client", FakeCheckClient):
            rc = check_mqtt.main(["--home"])
        self.assertEqual(rc, 0)
        self.assertIn(("iot/+/measurement_status", 1), subs)

    def test_fw04_crash_recovery_raw_compatibility_and_orphan_isolation(self):
        now = [datetime(2026, 12, 1, 13, 0, 0, tzinfo=timezone.utc)]
        now_s = int(now[0].timestamp())
        device_id = "TEST-HOME-FW04"
        boot_1 = "boot_" + "4" * 32
        boot_2 = "boot_" + "5" * 32
        boot_3 = "boot_" + "6" * 32
        boot_4 = "boot_" + "7" * 32

        db = mongomock.MongoClient(tz_aware=True).fw04_recovery_test
        records = HealthRecords(db, clock=lambda: now[0], transaction_runner=lambda fn: fn(None))
        records.setup()
        seed_demo(records)
        operator = Actor(OPERATOR, SITE)
        admin = Actor(ADMIN, SITE)
        service = measurement_service.MeasurementService(records)
        service.setup()
        service.register_device(admin, device_id)
        processor = measurement_status.MeasurementStatus(service)
        processor.setup()
        results = measurement_results.MeasurementResults(processor)
        results.setup()
        store = MongoStore.__new__(MongoStore)
        store.db = db
        records.submit_assessment(operator, ASSESSMENT_A, 1)

        # 1. Orphan/unowned raw saved with missing/absent manifest goes strictly to unassigned_sessions
        #    and NEVER auto-assigns to an active patient assessment.
        orphan_sid = f"{device_id}-legacy-orphan-0"
        red = [70000 + (i % 17) for i in range(1500)]
        ir = [80000 + (i % 23) for i in range(1500)]
        for b in range(1, 31):
            pkt = raw_packet(b)
            start_i = (b - 1) * 50
            pkt.update(
                device_id=device_id,
                session_id=orphan_sid,
                red=red[start_i : start_i + 50],
                ir=ir[start_i : start_i + 50],
            )
            self.assertNotIn("request_id", pkt)
            self.assertNotIn("patient_id", pkt)
            parsed = validate_raw(json.dumps(pkt), f"iot/{device_id}/raw", now[0])
            store.save_raw(parsed)
            note = processor.note_raw(device_id, orphan_sid)
            self.assertEqual(note, "unassigned")
        self.assertEqual(results.tick(), 0)
        unassigned_doc = db.unassigned_sessions.find_one({"device_id": device_id, "session_id": orphan_sid})
        self.assertIsNotNone(unassigned_doc)
        self.assertEqual(unassigned_doc["state"], "unassigned")
        self.assertEqual(db.assessment_results.count_documents({"assessment_id": ASSESSMENT_A}), 0)

        def outbox_last(cmd_type: str) -> str:
            sent = []

            class CapPub:
                def publish(self, topic, payload, **kwargs):
                    sent.append((topic, payload))
                    return type("R", (), {"rc": 0})()

            service.tick(CapPub())
            for topic, payload in reversed(sent):
                if topic.endswith("/measurement_control") and json.loads(payload)["type"] == cmd_type:
                    return payload
            raise AssertionError(f"missing {cmd_type}")

        proc = subprocess.Popen(
            [str(self.binary), "--wire-repl", device_id, boot_1],
            cwd=ROOT_DIR,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        try:
            def step_cpp(line: str) -> str:
                proc.stdin.write(line + "\n")
                proc.stdin.flush()
                reply = proc.stdout.readline().strip()
                self.assertTrue(reply, msg="C++ REPL exited unexpectedly")
                return reply

            # 2. Start capture and reach acquiring, then simulate crash right AFTER .ready written on LittleFS
            #    but BEFORE NVS manifest commitRawSamples().
            service.probe_device(operator, device_id)
            q1 = json.loads(step_cpp(f"CMD {now_s} 1000 1 1 0 {outbox_last('query')}").split(" ", 1)[1])
            service.record_device_observation(f"iot/{device_id}/measurement_status", q1)

            req = service.create_request(operator, ASSESSMENT_A, device_id, "op_" + "d" * 32)
            proc.stdin.write(f"CMD {now_s} 1500 1 1 0 {outbox_last('start')}\n")
            proc.stdin.flush()
            st_acc = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            st_wait = json.loads(proc.stdout.readline().strip().split(" ", 1)[1])
            st_contact = json.loads(step_cpp(f"CONFIRM {now_s + 2} 3000").split(" ", 1)[1])
            st_acq = json.loads(step_cpp(f"ACQUIRING {now_s + 3} 4000").split(" ", 1)[1])
            for st in (st_acc, st_wait, st_contact, st_acq):
                self.assertTrue(processor.ingest_status(f"iot/{device_id}/measurement_status", st)["saved"])

            # Power loss with .ready committed on LittleFS (hasReady=1) -> recovers straight to uploading
            now[0] = now[0] + timedelta(seconds=19)
            st_up = json.loads(step_cpp(f"REBOOT {boot_2} 1 {int(now[0].timestamp())} 250").split(" ", 1)[1])
            measurement_contract.validate_message("status", st_up)
            self.assertEqual(st_up["state"], "uploading")
            self.assertEqual(st_up["session_id"], st_acc["session_id"])
            self.assertEqual(st_up["samples_sha256"], measurement_contract.samples_digest(red, ir))
            self.assertIn("DELETE_DENIED", step_cpp("DELETE_RAW"))

            # Upload 30 raw batches -> complete -> reboot BEFORE finalized=true -> replays same digest/boot
            for b in range(1, 31):
                pkt = raw_packet(b)
                start_i = (b - 1) * 50
                pkt.update(
                    device_id=device_id,
                    session_id=st_acc["session_id"],
                    red=red[start_i : start_i + 50],
                    ir=ir[start_i : start_i + 50],
                )
                parsed = validate_raw(json.dumps(pkt), f"iot/{device_id}/raw", now[0])
                store.save_raw(parsed)
                processor.note_raw(device_id, st_acc["session_id"])

            st_done = json.loads(step_cpp(f"UPLOADED {int(now[0].timestamp()) + 2} 2500").split(" ", 1)[1])
            self.assertEqual(st_done["state"], "complete")
            for st in (st_up, st_done):
                ack = processor.ingest_status(f"iot/{device_id}/measurement_status", st)
                self.assertTrue(ack["saved"])
                self.assertFalse(ack["finalized"])

            st_replay = json.loads(step_cpp(f"REBOOT {boot_3} 1 {int(now[0].timestamp()) + 4} 180").split(" ", 1)[1])
            self.assertEqual(st_replay["digest"], st_done["digest"])
            self.assertEqual(st_replay["boot_id"], boot_2)
            self.assertIn("DELETE_DENIED", step_cpp("DELETE_RAW"))

            # 3. Worker finalizes result -> ACK finalized=true -> crash BEFORE remove() -> post-reboot cleanup succeeds
            sent_acks = []
            pub = type(
                "Pub",
                (),
                {"publish": lambda _s, t, p, **kw: sent_acks.append((t, json.loads(p))) or type("R", (), {"rc": 0})()},
            )()
            processor.reconcile_pending()
            self.assertEqual(results.tick(), 1)
            processor.flush_acks(pub)
            final_ack = sent_acks[-1][1]
            self.assertTrue(final_ack["saved"] and final_ack["finalized"])

            ack_res = step_cpp(f"ACK 1 {json.dumps(final_ack, separators=(',', ':'))}")
            self.assertIn("applied=1 can_delete=1 active=1", ack_res)
            self.assertEqual(step_cpp(f"REBOOT {boot_4} 1 {int(now[0].timestamp()) + 6} 120"), "NOOP")
            self.assertIn("DELETED active=0", step_cpp("DELETE_RAW"))

            # Resulting assessment_result belongs strictly to ASSESSMENT_A and orphan stays unassigned
            self.assertEqual(db.assessment_results.count_documents({"assessment_id": ASSESSMENT_A}), 1)
            self.assertEqual(db.unassigned_sessions.find_one({"session_id": orphan_sid})["state"], "unassigned")
        finally:
            for stream in (proc.stdin, proc.stdout, proc.stderr):
                if stream is not None:
                    stream.close()
            proc.terminate()
            proc.wait(timeout=5)

    def test_fw05_preflight_redacts_secrets_and_verifies_separation(self):
        pem = "-----BEGIN CERTIFICATE-----\nMIIBFAKECERT\n-----END CERTIFICATE-----\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fw_dir = root / "firmware" / "HealthRawDirect"
            fw_dir.mkdir(parents=True)
            certs = root / "iot_lab" / "data" / "certs"
            certs.mkdir(parents=True)
            (certs / "mqtt-ca.pem").write_text(pem, encoding="utf-8")

            (fw_dir / "BuildMode.h").write_text(
                "#define FIRMWARE_MODE FIRMWARE_MODE_WEARABLE_EMERGENCY\n", encoding="utf-8"
            )
            (fw_dir / "HealthRawDirect.ino").write_text(
                'const char* DEVICE_ID = "esp32-01";\n', encoding="utf-8"
            )
            (fw_dir / "WiFiConfig.h").write_text(
                'const char* WIFI_SSID = "SecretSsidToken";\nconst char* WIFI_PASS = "SecretWifiPass";\n',
                encoding="utf-8",
            )
            (fw_dir / "MqttCloud.h").write_text(
                'constexpr char CLOUD_HOST[] = "broker.example.net";\n'
                "constexpr unsigned short CLOUD_PORT = 8883;\n"
                'constexpr char CLOUD_USER[] = "device_esp32_01";\n'
                'constexpr char CLOUD_PASSWORD[] = "SecretDeviceMqttPass";\n'
                f'constexpr char CLOUD_CA[] = R"PEM(\n{pem})PEM";\n',
                encoding="utf-8",
            )
            for name in ("fw01-wearable", "fw01-home"):
                bdir = root / ".build" / name
                bdir.mkdir(parents=True)
                (bdir / "HealthRawDirect.ino.bin").write_bytes(b"\xe9\x00\x00\x00")

            shared_env = type(
                "EnvCfg",
                (),
                {
                    "MONGO_DB": "signal_lab_home",
                    "MONGO_URI": "mongodb+srv://u_shared:SecretDbPass@cluster.example.net/",
                    "MONGO_APP_URI": "",
                    "MONGO_SERVICE_URI": "",
                    "MONGO_SCHEMA_URI": "",
                    "HEALTH_SITE_ID": "",
                    "MEASUREMENT_CONTROL_ENABLED": False,
                    "MQTT_HOST": "broker.example.net",
                    "MQTT_PORT": 8883,
                    "MQTT_TLS": True,
                    "MQTT_CA_FILE": "data/certs/mqtt-ca.pem",
                    "MQTT_USER": "device_esp32_01",
                    "MQTT_PASSWORD": "SecretDeviceMqttPass",
                },
            )()
            rep_shared = check_fw05_readiness.evaluate_readiness(repo_root=root, env_cfg=shared_env)
            self.assertFalse(rep_shared["ready"])
            self.assertIn("mqtt_separate_device_and_service_accounts", rep_shared["blockers"])
            self.assertIn("mongo_app_uri_set", rep_shared["blockers"])
            self.assertIn("mongo_service_uri_set", rep_shared["blockers"])
            self.assertIn("health_site_id_valid", rep_shared["blockers"])
            self.assertIn("measurement_control_flag_enabled", rep_shared["blockers"])
            dumped = json.dumps(rep_shared)
            for secret_val in ("SecretDeviceMqttPass", "SecretWifiPass", "SecretSsidToken", "SecretDbPass"):
                self.assertNotIn(secret_val, dumped)

            split_env = type(
                "EnvCfg",
                (),
                {
                    "MONGO_DB": "signal_lab_home",
                    "MONGO_URI": "mongodb+srv://u_service:SecretSvcPass@cluster.example.net/",
                    "MONGO_APP_URI": "mongodb+srv://u_app:SecretAppPass@cluster.example.net/",
                    "MONGO_SERVICE_URI": "mongodb+srv://u_service:SecretSvcPass@cluster.example.net/",
                    "MONGO_SCHEMA_URI": "mongodb+srv://u_schema:SecretSchPass@cluster.example.net/",
                    "HEALTH_SITE_ID": "site_" + "a" * 32,
                    "MEASUREMENT_CONTROL_ENABLED": True,
                    "MQTT_HOST": "broker.example.net",
                    "MQTT_PORT": 8883,
                    "MQTT_TLS": True,
                    "MQTT_CA_FILE": "data/certs/mqtt-ca.pem",
                    "MQTT_USER": "svc_collector",
                    "MQTT_PASSWORD": "SecretServiceMqttPass",
                },
            )()
            rep_ready = check_fw05_readiness.evaluate_readiness(repo_root=root, env_cfg=split_env)
            self.assertTrue(rep_ready["ready"], msg=rep_ready)
            self.assertEqual(rep_ready["blockers"], [])
            dumped_ready = json.dumps(rep_ready)
            for secret_val in ("SecretServiceMqttPass", "SecretAppPass", "SecretSvcPass", "SecretSchPass", "svc_collector", "device_esp32_01"):
                self.assertNotIn(secret_val, dumped_ready)


if __name__ == "__main__":
    unittest.main()
