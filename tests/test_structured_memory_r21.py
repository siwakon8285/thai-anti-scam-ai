"""Independent typed memory oracles. No text input or Production writes."""

import unittest
from unittest.mock import patch

from thai_ai.conversation import TurnKey


class StructuredMemoryTests(unittest.TestCase):
    def setUp(self):
        from experiments.thai_pilot import structured_memory
        self.m = structured_memory
        self.s = self.m.new_store("demo", "owner")
        self.key = self.m.FactKey("owner", "cat-a", "QUANTITY")

    def command(self, attempt, op, key=None, value=None, **kwargs):
        return self.m.Command(TurnKey("demo", self.s.version.generation, attempt), op,
                              key or self.key, value, **kwargs)

    def act(self, command, *, published=True, before=None):
        before = before or self.s
        proposal = self.m.prepare(before, command)
        return self.m.commit(before, proposal, self.m.Receipt(proposal, published))

    def test_generic_quantity_transfer_and_simulation(self):
        q = self.m.Quantity
        for entity, unit, amount in (("cat-a", "head", 3), ("snack-a", "pack", 18), ("car-a", "vehicle", 0)):
            with self.subTest(entity=entity):
                k = self.m.FactKey("owner", entity, "QUANTITY")
                original = self.act(self.command(1, "SET", k, q(amount, unit))).state
                increased = self.act(self.command(2, "INCREASE", k, q(2, unit), prior_revision=1), before=original)
                self.assertEqual(increased.value, q(amount + 2, unit))
                simulated = self.act(self.command(3, "SIMULATE", k, q(1, unit), mode="HYPOTHETICAL",
                                                 simulated_op="DECREASE", prior_revision=2), before=increased.state)
                self.assertEqual(simulated.value, q(amount + 1, unit))
                self.assertIs(simulated.state, increased.state)
                down = self.act(self.command(3, "DECREASE", k, q(2, unit), prior_revision=2), before=increased.state)
                self.assertEqual(down.value, q(amount, unit))
                self.assertEqual(original.facts[0].value, q(amount, unit))

    def test_unknown_unit_ownership_and_scope_controls(self):
        q = self.m.Quantity
        third = self.m.FactKey("other", "cat-a", "QUANTITY")
        for operation in (self.command(1, "SET", third, q(3, "head")),
                          *(self.command(1, "SET", value=q(3, "head"), mode=mode)
                            for mode in ("HYPOTHETICAL", "QUESTION", "NEGATED", "QUOTED", "DESIRED", "AMBIGUOUS"))):
            self.assertIs(self.act(operation).state, self.s)
        installed = self.act(self.command(1, "SET", value=q(None, "head"))).state
        self.assertEqual(self.act(self.command(2, "READ"), before=installed).value, q(None, "head"))
        for operation in (self.command(2, "INCREASE", value=q(1, "head"), prior_revision=1),
                          self.command(2, "CORRECT", value=q(1, "pack"), prior_revision=1),
                          self.command(2, "CORRECT", value=q(1, "head"), prior_revision=0)):
            self.assertIs(self.act(operation, before=installed).state, installed)

    def test_generic_set_correction_confirmation_and_retraction(self):
        for predicate, value in (("ATTRIBUTE", "red"), ("PREFERENCE", "tea"), ("RELATION", "friend"),
                                 ("POSSESSION", "bicycle"), ("EVENT", "visited"), ("PLAN", "visit")):
            with self.subTest(predicate=predicate):
                key = self.m.FactKey("owner", "entity-a", predicate)
                original = self.act(self.command(1, "SET", key, value)).state
                conflict = self.act(self.command(2, "SET", key, "different"), before=original)
                self.assertEqual(conflict.status, "CONFLICT")
                self.assertIs(conflict.state, original)
                corrected = self.act(self.command(2, "CORRECT", key, "different", prior_revision=1), before=original)
                self.assertEqual(corrected.value, "different")
                ack = self.act(self.command(3, "CONFIRM", key, "different", prior_revision=2), before=corrected.state)
                self.assertIs(ack.state, corrected.state)
                affirmed = self.act(self.command(3, "CONFIRM", key, "different", prior_revision=2,
                                                 mode="CONFIRMED_REFERENCE"), before=corrected.state)
                self.assertEqual(affirmed.state.facts[0].epistemic, "CONFIRMED")
                removed = self.act(self.command(4, "RETRACT", key, prior_revision=3), before=affirmed.state)
                self.assertFalse(removed.state.facts)

    def test_reference_and_atomicity(self):
        q = self.m.Quantity
        p = self.m.prepare(self.s, self.command(1, "SET", value=q(2, "head")))
        self.assertIs(self.m.commit(self.s, p, self.m.Receipt(p, False)).state, self.s)
        different = self.m.prepare(self.s, self.command(1, "SET", value=q(9, "head")))
        self.assertIs(self.m.commit(self.s, p, self.m.Receipt(different, True)).state, self.s)
        foreign = self.m.new_store("other-session", "owner")
        self.assertIs(self.m.commit(foreign, p, self.m.Receipt(p, True)).state, foreign)
        other_owner = self.m.new_store("other-session", "other")
        other_key = self.m.FactKey("other", "cat-a", "QUANTITY")
        other_cmd = self.m.Command(TurnKey("other-session", 0, 1), "SET", other_key, q(9, "head"))
        other_proposal = self.m.prepare(other_owner, other_cmd)
        other_ready = self.m.commit(other_owner, other_proposal, self.m.Receipt(other_proposal, True))
        self.assertEqual(other_ready.value, q(9, "head"))
        self.assertEqual(self.m.resolve(other_ready.state, owner="owner", predicate="QUANTITY"), ())
        first = self.m.commit(self.s, p, self.m.Receipt(p, True)).state
        self.assertIs(self.m.commit(first, p, self.m.Receipt(p, True)).state, first)
        self.assertEqual(self.m.resolve(first, owner="owner", predicate="QUANTITY"), (self.key,))
        other = self.m.FactKey("owner", "cat-b", "QUANTITY")
        second = self.act(self.command(2, "SET", other, q(8, "head")), before=first).state
        self.assertEqual(set(self.m.resolve(second, owner="owner", predicate="QUANTITY")), {self.key, other})
        self.assertEqual(self.m.resolve(second, owner="owner", predicate="QUANTITY", entity="cat-b"), (other,))
        self.assertEqual(self.m.resolve(second, owner="stranger", predicate="QUANTITY"), ())
        reset = self.m.reset(second)
        self.assertEqual((reset.version.generation, reset.version.revision, reset.facts), (1, 0, ()))
        self.assertIs(self.m.commit(reset, p, self.m.Receipt(p, True)).state, reset)

    def test_failure_negative_amount_and_capacity(self):
        q = self.m.Quantity
        with self.assertRaises(ValueError):
            q(-1, "head")
        before = self.m.new_store("demo", "owner", max_facts=1)
        first = self.act(self.command(1, "SET", value=q(1, "head")), before=before).state
        underflow = self.act(self.command(2, "DECREASE", value=q(2, "head"), prior_revision=1), before=first)
        self.assertIs(underflow.state, first)
        other = self.m.FactKey("owner", "item-b", "QUANTITY")
        self.assertIs(self.act(self.command(2, "SET", other, q(1, "item")), before=first).state, first)
        with self.assertRaises(TypeError):
            self.m.prepare(first, object())
        self.assertEqual(first.facts[0].value, q(1, "head"))

    def test_processing_failure_keeps_base_snapshot(self):
        value = self.m.Quantity(3, "head")
        proposal = self.m.prepare(self.s, self.command(1, "SET", value=value))
        with patch.object(self.m, "_replace_fact", side_effect=RuntimeError("synthetic failure")):
            with self.assertRaisesRegex(RuntimeError, "synthetic failure"):
                self.m.commit(self.s, proposal, self.m.Receipt(proposal, True))
        self.assertEqual((self.s.version.revision, self.s.facts), (0, ()))
        recovered = self.m.commit(self.s, proposal, self.m.Receipt(proposal, True))
        self.assertEqual(recovered.state.facts[0].value, value)
