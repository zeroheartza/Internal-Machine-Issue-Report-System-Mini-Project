from rest_framework import status
from rest_framework.test import APITestCase

from .models import History, Issue, Machine


class MachineIssueApiTests(APITestCase):
    def setUp(self):
        self.lathe = Machine.objects.create(name="CNC Lathe 01")
        self.conveyor = Machine.objects.create(name="Conveyor Line A")

    def report(self, machine, issue, description="details"):
        res = self.client.post(
            "/api/report_issue/",
            {"machine_id": machine.id, "issue": issue, "description": description},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        return res.data["issue_id"]

    def test_register_machine_rejects_duplicate_name(self):
        res = self.client.post("/api/register_machine/", {"name": "Air Compressor"}, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        res = self.client.post("/api/register_machine/", {"name": "Air Compressor"}, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_report_issue_requires_all_fields(self):
        res = self.client.post("/api/report_issue/", {"machine_id": self.lathe.id}, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_list_is_paginated_by_five(self):
        for i in range(7):
            self.report(self.lathe, f"Issue {i}")
        page1 = self.client.get("/api/retrive_all_issue_reports/?page=1").data
        page2 = self.client.get("/api/retrive_all_issue_reports/?page=2").data
        self.assertEqual(len(page1), 5)
        self.assertEqual(len(page2), 2)

    def test_filter_by_machine_and_status(self):
        self.report(self.lathe, "Spindle overheating")
        self.report(self.conveyor, "Belt misalignment")
        res = self.client.get(f"/api/filter_issue_reports/?machine_id={self.conveyor.id}&status=Open")
        self.assertEqual([i["issue"] for i in res.data], ["Belt misalignment"])

    def test_counting_includes_machines_without_issues(self):
        self.report(self.lathe, "A")
        self.report(self.lathe, "B")
        res = self.client.get("/api/counting_issue_reports/").data
        counts = {row["machine_id"]: row["issue_count"] for row in res}
        self.assertEqual(counts, {self.lathe.id: 2, self.conveyor.id: 0})

    def test_resolving_records_history(self):
        issue_id = self.report(self.lathe, "Coolant pump noise")
        res = self.client.post(
            f"/api/resolvingandhistory/{issue_id}/",
            {"status": "Resolved", "comment": "Replaced pump"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["status"], "Resolved")
        # first change also stores the original "Open" state
        self.assertEqual([h["status"] for h in res.data["history"]], ["Open", "Resolved"])
        self.assertEqual(Issue.objects.get(id=issue_id).status, "Resolved")
        self.assertEqual(History.objects.filter(issue_id=issue_id).count(), 2)

    def test_count_common_words(self):
        self.report(self.lathe, "Sensor error")
        self.report(self.lathe, "Sensor calibration")
        self.report(self.conveyor, "Belt misalignment")
        res = self.client.get("/api/count_common_words/?top_k=1")
        self.assertEqual(res.data, [{"word": "Sensor", "frequency": 2}])

    def test_detail_unknown_issue_returns_400(self):
        res = self.client.get("/api/retrieveissuedetail/999/")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
