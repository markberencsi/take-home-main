from django.test import TestCase
from rest_framework.test import APIClient

from matching.models import Mentor, MentorRequest, StudentProposal
from matching.services.student_proposal import StudentProposalService


class ReviewStudentPostTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.mentor = Mentor.objects.create(name="Alex", email="alex@example.com")
        self.mentor_request = MentorRequest.objects.create(student_name="Jamie")
        self.proposal = StudentProposal.objects.create(mentor=self.mentor, mentor_request=self.mentor_request)

    def test_records_accept_response(self):
        response = self.client.post(
            f"/api/review-student/{self.proposal.uuid}/",
            {"response": StudentProposal.ACCEPT},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.proposal.refresh_from_db()
        self.assertEqual(self.proposal.response["value"], StudentProposal.ACCEPT)

    def test_records_reject_response(self):
        response = self.client.post(
            f"/api/review-student/{self.proposal.uuid}/",
            {"response": StudentProposal.REJECT},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.proposal.refresh_from_db()
        self.assertEqual(self.proposal.response["value"], StudentProposal.REJECT)

    def test_rejects_decline_response_after_accepted(self):
        StudentProposalService.update_response(self.proposal, StudentProposal.ACCEPT)

        response = self.client.post(
            f"/api/review-student/{self.proposal.uuid}/",
            {"response": StudentProposal.REJECT},
            format="json",
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["error"], "Response already recorded")

    def test_rejects_accept_response_after_declined(self):
        StudentProposalService.update_response(self.proposal, StudentProposal.REJECT)

        response = self.client.post(
            f"/api/review-student/{self.proposal.uuid}/",
            {"response": StudentProposal.ACCEPT},
            format="json",
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["error"], "Response already recorded")


class ReviewStudentPatchTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.mentor = Mentor.objects.create(name="Alex", email="alex@example.com")
        self.mentor_request = MentorRequest.objects.create(student_name="Jamie")
        self.accepted_mentor_request = MentorRequest.objects.create(student_name="Cool Jamie")
        
        self.proposal = StudentProposal.objects.create(mentor=self.mentor, mentor_request=self.mentor_request)
        StudentProposalService.update_response(self.proposal, StudentProposal.REJECT)
        
        self.accepted_proposal = StudentProposal.objects.create(mentor=self.mentor, mentor_request=self.mentor_request)
        StudentProposalService.update_response(self.accepted_proposal, StudentProposal.ACCEPT)

    def test_records_accept_rating(self):
        response = self.client.patch(
            f"/api/review-student/{self.proposal.uuid}/",
            {"match_rating": 5},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.proposal.refresh_from_db()
        self.assertEqual(
            self.proposal.response["match_rating"], 5
        )


    def test_rejects_second_rating(self):
        response = self.client.patch(
            f"/api/review-student/{self.proposal.uuid}/",
            {"match_rating": 5},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.patch(
            f"/api/review-student/{self.proposal.uuid}/",
            {"match_rating": 3},
            format="json",
        )

        self.assertEqual(response.status_code, 409)
        self.proposal.refresh_from_db()
        self.assertEqual(
            self.proposal.response["match_rating"], 5
        )


    def test_rejects_reason_after_accepted(self):
        response = self.client.patch(
            f"/api/review-student/{self.accepted_proposal.uuid}/",
            {"match_rating": 5},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.patch(
            f"/api/review-student/{self.accepted_proposal.uuid}/",
            {"reason": {"no_good_fit": True}},
            format="json",
        )

        self.assertEqual(response.status_code, 422)
        self.accepted_proposal.refresh_from_db()
        self.assertEqual(
            self.accepted_proposal.response["match_rating"], 5
        )
        self.assertFalse(
            self.accepted_proposal.response.get("reason")
        )

    def test_records_decline_reason(self):
        response = self.client.patch(
            f"/api/review-student/{self.proposal.uuid}/",
            {"reason": {"no_good_fit": True}, "match_rating": 3},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.proposal.refresh_from_db()
        self.assertEqual(self.proposal.response["reason"], {"no_good_fit": True})
        self.assertEqual(self.proposal.response["match_rating"], 3)

    def test_rejects_second_reason(self):
        self.client.patch(
            f"/api/review-student/{self.proposal.uuid}/",
            {"reason": {"no_bandwidth": True}},
            format="json",
        )

        response = self.client.patch(
            f"/api/review-student/{self.proposal.uuid}/",
            {"reason": {"timezone_issue": True}},
            format="json",
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["error"], "Reason already recorded")


class ProposalActiveTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.mentor = Mentor.objects.create(name="Alex", email="alex@example.com")
        self.mentor_request = MentorRequest.objects.create(student_name="Jamie")
        self.proposal = StudentProposal.objects.create(mentor=self.mentor, mentor_request=self.mentor_request)

    def test_returns_student_and_open_status(self):
        response = self.client.get(f"/api/proposal-active/{self.proposal.uuid}/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["student_name"], "Jamie")
        self.assertFalse(response.data["is_matched"])
        self.assertIsNone(response.data["response_value"])
