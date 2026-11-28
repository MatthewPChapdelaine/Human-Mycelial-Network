import unittest

from mycelial_network import resolve_proposal


class ConsensusTests(unittest.TestCase):
    def test_requires_quorum_and_strict_majority(self):
        members = {"a", "b", "c", "d"}
        result = resolve_proposal(
            "p", {"a": True, "outsider": True}, eligible_nodes=members
        )
        self.assertFalse(result.accepted)
        self.assertFalse(result.quorum_met)
        self.assertEqual(result.participating_nodes, 1)

        result = resolve_proposal(
            "p",
            {"a": True, "b": True, "c": False, "d": False},
            eligible_nodes=members,
        )
        self.assertFalse(result.accepted)
        self.assertTrue(result.quorum_met)

        result = resolve_proposal(
            "p", {"a": True, "b": True, "c": True, "d": False},
            eligible_nodes=members,
        )
        self.assertTrue(result.accepted)

    def test_empty_membership_cannot_reach_quorum(self):
        result = resolve_proposal("p", {"outsider": True}, eligible_nodes=set())
        self.assertFalse(result.accepted)
        self.assertFalse(result.quorum_met)

    def test_invalid_quorum_is_rejected(self):
        with self.assertRaises(ValueError):
            resolve_proposal("p", {}, eligible_nodes={"a"}, quorum=0)


if __name__ == "__main__":
    unittest.main()
