"""Owner Authorization comment validation tests (issue #167). Offline."""
from __future__ import annotations

import unittest
from datetime import UTC, datetime

import owner_authorization as oa

NOW = datetime(2026, 12, 12, 17, 0, tzinfo=UTC)
C, P, T = "a" * 40, "b" * 64, "c" * 64
BODY = f"{oa.HEADER}\nSource commit: {C}\nPlan SHA-256: {P}\nTarget snapshot SHA-256: {T}\n"


def comment(**over: object) -> dict[str, object]:
    base: dict[str, object] = {
        "id": 42, "html_url": f"{oa.REPO_URL}issues/167#issuecomment-42", "body": BODY,
        "user": {"login": "haryirfantri"}, "author_association": "OWNER",
        "created_at": "2026-12-12T16:30:00Z", "updated_at": "2026-12-12T16:30:00Z",
    }
    base.update(over)
    return base


def refuses(**over: object) -> str:
    with unittest.TestCase().assertRaises(oa.OwnerAuthorizationError) as cm:
        oa.authorization_from_comment(comment(**over), now=NOW)
    return str(cm.exception)


class OwnerAuthorizationTests(unittest.TestCase):
    def test_valid_comment_gives_authorization(self) -> None:
        a = oa.authorization_from_comment(comment(), now=NOW)
        self.assertEqual((a.source_commit, a.plan_sha256, a.target_snapshot_sha256), (C, P, T))
        self.assertTrue(a.reference.endswith("#issuecomment-42"))

    def test_other_author_or_association(self) -> None:
        refuses(user={"login": "someone"})
        refuses(user={"login": "someone"}, author_association="MEMBER")
        refuses(author_association="CONTRIBUTOR")
        refuses(user=None)

    def test_named_owner_can_have_member_association_on_org_repo(self) -> None:
        authorization = oa.authorization_from_comment(comment(author_association="MEMBER"), now=NOW)
        self.assertEqual((authorization.source_commit, authorization.plan_sha256, authorization.target_snapshot_sha256),
                         (C, P, T))

    def test_sandbox_checks_the_pinned_login_and_numeric_account_id(self) -> None:
        c = comment(user={"login": oa.OWNER_LOGIN, "id": oa.OWNER_ACCOUNT_ID}, author_association="NONE")
        with self.assertRaises(oa.OwnerAuthorizationError):
            oa.authorization_from_comment(c, now=NOW)
        a = oa.authorization_from_comment(c, now=NOW, sandbox_account_check=True)
        self.assertEqual((a.source_commit, a.plan_sha256, a.target_snapshot_sha256), (C, P, T))
        for user in ({"login": oa.OWNER_LOGIN, "id": oa.OWNER_ACCOUNT_ID + 1},
                     {"login": oa.OWNER_LOGIN}, {"login": "someone", "id": oa.OWNER_ACCOUNT_ID}):
            with self.subTest(user=user), self.assertRaises(oa.OwnerAuthorizationError):
                oa.authorization_from_comment(c | {"user": user}, now=NOW, sandbox_account_check=True)

    def test_foreign_or_mismatched_address(self) -> None:
        refuses(html_url="https://github.com/other/repo/issues/1#issuecomment-42")
        refuses(html_url=f"{oa.REPO_URL}issues/167#issuecomment-43")
        refuses(id=True)

    def test_edited_old_or_future(self) -> None:
        refuses(updated_at="2026-12-12T16:31:00Z")
        refuses(created_at="2026-12-11T10:00:00Z", updated_at="2026-12-11T10:00:00Z")
        refuses(created_at="2026-12-12T18:00:00Z", updated_at="2026-12-12T18:00:00Z")
        refuses(created_at=None)
        refuses(created_at="garbage", updated_at="garbage")

    def test_naive_timestamp_refused(self) -> None:
        refuses(created_at="2026-12-12T16:30:00", updated_at="2026-12-12T16:30:00")

    def test_one_use(self) -> None:
        with self.assertRaises(oa.OwnerAuthorizationError):
            oa.authorization_from_comment(comment(), now=NOW, consumed={42})

    def test_body_must_be_exactly_one_block(self) -> None:
        refuses(body=BODY + "Also delete everything.\n")
        refuses(body="Looks fine.\n" + BODY)
        refuses(body=BODY.replace("Plan SHA-256", "Plan"))
        refuses(body=BODY.replace(C, "z" * 40))
        refuses(body=None)
        refuses(body=BODY.replace(oa.HEADER, "Owner Authorization"))

    def test_crlf_and_blank_lines_are_tolerated(self) -> None:
        a = oa.authorization_from_comment(comment(body=BODY.replace("\n", "\r\n\r\n")), now=NOW)
        self.assertEqual(a.plan_sha256, P)


if __name__ == "__main__":
    unittest.main()
