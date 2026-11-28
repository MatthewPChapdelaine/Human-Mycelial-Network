"""Bounded local voting; this is not a global consensus protocol."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from math import isfinite
from typing import Mapping


@dataclass(frozen=True)
class ProposalResult:
    proposal_id: str
    accepted: bool
    participating_nodes: int
    approving_nodes: int
    quorum_met: bool


def resolve_proposal(
    proposal_id: str,
    votes: Mapping[str, bool],
    *,
    eligible_nodes: set[str],
    quorum: float = 0.5,
) -> ProposalResult:
    """Resolve one proposal from eligible voters, ignoring non-member votes."""
    if not proposal_id:
        raise ValueError("proposal_id must not be empty")
    if not isfinite(quorum) or not 0 < quorum <= 1:
        raise ValueError("quorum must be greater than 0 and at most 1")
    if any(not isinstance(vote, bool) for vote in votes.values()):
        raise ValueError("votes must be boolean")

    eligible_votes = [vote for node, vote in votes.items() if node in eligible_nodes]
    participating = len(eligible_votes)
    if not participating:
        return ProposalResult(proposal_id, False, 0, 0, False)

    counts = Counter(eligible_votes)
    quorum_met = participating / len(eligible_nodes) >= quorum if eligible_nodes else False
    approving = counts[True]
    return ProposalResult(
        proposal_id=proposal_id,
        accepted=quorum_met and approving > participating / 2,
        participating_nodes=participating,
        approving_nodes=approving,
        quorum_met=quorum_met,
    )
