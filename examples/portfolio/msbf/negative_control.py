"""Reproduce a deliberate bad repair in memory; never rewrite the source extract.

This standard-library check validates the business meaning and population, not the
Python reporting engine. Run verify_negative_control.js for the unchanged browser
core's profile and declared-contract results on the same two byte sequences.
"""
import csv
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path

from reproduce import verify

HERE = Path(__file__).resolve().parent
FIELDS = ("recession_energy_principal_usd", "recession_energy_day120_receivable_usd")


def purpose_checks(rows, authorized):
    paired = zero_balances = qualified_payoffs = positive_principals = 0
    inconsistent = []
    nonpositive = []
    absent = 0
    for number, row in enumerate(rows, 1):
        principal, balance = (row[field] for field in FIELDS)
        if bool(principal) != bool(balance):
            inconsistent.append(number)
        if not principal and not balance:
            absent += 1
        if principal and balance:
            paired += 1
        if principal and Decimal(principal) <= 0:
            nonpositive.append(number)
        if principal and Decimal(principal) > 0:
            positive_principals += 1
            if balance and Decimal(balance) == 0:
                qualified_payoffs += 1
        if balance and Decimal(balance) == 0:
            zero_balances += 1
    return {
        "blank_pairs": absent,
        "populated_pairs": paired,
        "positive_principal_records": positive_principals,
        "zero_balance_cells": zero_balances,
        "payoffs_with_positive_principal": qualified_payoffs,
        "governed_funding_count": authorized,
        "companion_availability_passes": not inconsistent,
        "positive_observed_principal_passes": not nonpositive,
        "populated_pairs_match_governed_funding": paired == authorized,
        "rejected_record_count": len(nonpositive),
        "first_rejected_record_numbers": nonpositive[:10],
        "purpose_status": "Passed" if not inconsistent and not nonpositive and paired == authorized else "Rejected",
    }


def main():
    # The original recount checks input hashes, decision totals and the source's
    # positive-principal/receivable meaning before constructing the bad copy.
    baseline = verify(False, False)
    original = (HERE / "input.csv").read_bytes()
    reader = csv.DictReader(io.StringIO(original.decode("utf-8"), newline=""))
    rows = list(reader)
    transformed = []
    changes = []
    for number, row in enumerate(rows, 1):
        copy = dict(row)
        if all(copy[field] == "" for field in FIELDS):
            for field in FIELDS:
                copy[field] = "0.00"
            changes.append(number)
        transformed.append(copy)
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=reader.fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(transformed)
    bad_bytes = output.getvalue().encode("utf-8")
    authorized = baseline["funded_baseline_stress"]["recession_energy"]
    before = purpose_checks(rows, authorized)
    after = purpose_checks(transformed, authorized)
    assert before["purpose_status"] == "Passed"
    assert after["purpose_status"] == "Rejected"
    assert len(changes) == after["rejected_record_count"] == 2332
    assert before["zero_balance_cells"] == 962 and after["zero_balance_cells"] == 3294
    assert before["payoffs_with_positive_principal"] == after["payoffs_with_positive_principal"] == 962
    assert before["positive_principal_records"] == after["positive_principal_records"] == authorized == 1005
    assert after["companion_availability_passes"]  # A weaker paired-null check is insufficient.
    assert not after["positive_observed_principal_passes"] and not after["populated_pairs_match_governed_funding"]
    assert (HERE / "input.csv").read_bytes() == original
    return {
        "experiment": "deliberate_negative_control_not_observed_source_corruption",
        "execution_scope": "standard_library_recorded_output_and_purpose_checks",
        "source_input_sha256": sha256(original).hexdigest(),
        "derived_in_memory_sha256": sha256(bad_bytes).hexdigest(),
        "rows": len(rows),
        "altered_records": len(changes),
        "altered_cells": 2 * len(changes),
        "source_unchanged": True,
        "original": before,
        "deliberate_zero_fill": after,
        "records": [
            {"record_number": number, "merchant_key": rows[number - 1]["merchant_key"],
             "original": {field: rows[number - 1][field] for field in FIELDS},
             "deliberate_zero_fill": {field: transformed[number - 1][field] for field in FIELDS}}
            for number in (1, 668)
        ],
    }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2) + "\n", end="")
