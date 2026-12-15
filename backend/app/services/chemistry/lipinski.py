"""Lipinski Rule of Five (Lipinski et al., Adv. Drug Deliv. Rev. 1997).

Poor oral absorption is more likely when MORE THAN ONE of these limits is exceeded.
It is a rule of thumb for orally absorbed small molecules, not a test of drug suitability.
"""

from dataclasses import dataclass

from app.services.chemistry.descriptors import MolecularDescriptors


@dataclass(frozen=True)
class RuleCheck:
    key: str
    label: str
    value: float
    limit: float
    unit: str | None
    passed: bool


@dataclass(frozen=True)
class LipinskiResult:
    rules: list[RuleCheck]
    violations: int
    passes: bool  # True when at most one rule is violated


MAX_ALLOWED_VIOLATIONS = 1


def evaluate_lipinski(d: MolecularDescriptors) -> LipinskiResult:
    rules = [
        RuleCheck("molecular_weight", "Molecular weight ≤ 500 g/mol", d.molecular_weight, 500, "g/mol", d.molecular_weight <= 500),
        RuleCheck("logp", "LogP ≤ 5", d.logp, 5, None, d.logp <= 5),
        RuleCheck("h_bond_donors", "H-bond donors ≤ 5", d.h_bond_donors, 5, None, d.h_bond_donors <= 5),
        RuleCheck("h_bond_acceptors", "H-bond acceptors ≤ 10", d.h_bond_acceptors, 10, None, d.h_bond_acceptors <= 10),
    ]
    violations = sum(not rule.passed for rule in rules)
    return LipinskiResult(rules=rules, violations=violations, passes=violations <= MAX_ALLOWED_VIOLATIONS)
