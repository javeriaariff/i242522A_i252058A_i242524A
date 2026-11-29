
"""LIFELINE Phase 2 integrated command-line runner."""

import argparse
import json
from pathlib import Path

from src.data_loader import (
    load_case,
    load_module_data,
    load_windows,
    load_incidents,
    load_radio,
    sample_case_ids,
)

from src.validation import validate_case, ValidationError
from src.campaign_coordinator import (
    run_campaign,
    compare,
    member2_day,
)

from src.decision_modules import module_e, module_g, module_h, module_i


def run_module_e(radio):
    """Run Member 2 Module E on one case's radio data."""

    log = radio["log"]
    patterns = radio["patterns"]

    result = {
        "radio_length": len(log),
        "pattern_results": [],
    }

    # KMP pattern matching
    for pattern, expected_count in patterns:
        if not pattern:
            continue

        stats = {}
        positions = module_e.kmp_search(log, pattern, stats)
        baseline_positions = module_e.naive_search(log, pattern)

        result["pattern_results"].append({
            "pattern": pattern,
            "expected_count": expected_count,
            "actual_count": len(positions),
            "matches_expected": len(positions) == expected_count,
            "matches_naive": positions == baseline_positions,
            "character_comparisons": stats.get("char_comparisons"),
        })

    # Edit distance between the two reports
    distance, script = module_e.edit_distance(
        radio["report_a"],
        radio["report_b"],
    )

    result["edit_distance"] = {
        "distance": distance,
        "script": script,
        "script_cost": module_e.script_cost(script),
    }

    # Huffman compression
    if log:
        codes, total_bits = module_e.huffman(log)

        result["huffman"] = {
            "unique_characters": len(codes),
            "encoded_bits": total_bits,
            "original_bits": len(log) * 8,
            "codes": codes,
        }
    else:
        result["huffman"] = None

    return result


def run_integrated_case(data_dir, case_id, do_compare=False):
    """Run all applicable modules for one case."""

    # --------------------------------------------------
    # 1. Load and validate Member 1 campaign data
    # --------------------------------------------------

    case = load_case(data_dir, case_id)
    case["case_id"] = case_id

    problems = validate_case(case)

    if problems:
        raise ValidationError("\n".join(problems))

    # --------------------------------------------------
    # 2. Load Member 2 data
    # --------------------------------------------------

    windows = load_windows(data_dir, [case_id])[case_id]
    incidents = load_incidents(data_dir, [case_id])[case_id]
    radio = load_radio(data_dir, [case_id])[case_id]

    # C and D run once per campaign day.
    extra_modules = {
        "member2": lambda ctx: member2_day(
            windows,
            incidents,
            ctx["day"],
        )
    }

    # --------------------------------------------------
    # 3. Run primary campaign
    # --------------------------------------------------

    primary_days = run_campaign(
        case,
        mode="primary",
        extra_modules=extra_modules,
    )

    campaign_result = {
        "primary": primary_days,
    }

    # --------------------------------------------------
    # 4. Optional baseline campaign comparison
    # --------------------------------------------------

    if do_compare:
        baseline_days = run_campaign(
            case,
            mode="baseline",
        )

        campaign_result["baseline"] = baseline_days
        campaign_result["comparison"] = compare(
            primary_days,
            baseline_days,
        )

    # --------------------------------------------------
    # 5. Run Member 2 Module E once
    # --------------------------------------------------

    module_e_result = run_module_e(radio)

    # --------------------------------------------------
    # 6. Load and run Member 3 Modules G, H and I
    # --------------------------------------------------

    module_data = load_module_data(data_dir, case_id)

    # Keep case metadata available to Module H.
    module_data["case_id"] = case_id

    member3_result = {
        "G": module_g.solve(module_data),
        "H": module_h.solve(module_data),
        "I": module_i.solve(module_data),
    }

    # --------------------------------------------------
    # 7. Return combined result
    # --------------------------------------------------

    return {
        "case_id": case_id,
        "validation": {
            "member1_campaign_inputs": "passed",
        },
        "campaign": campaign_result,
        "member2": {
            "E": module_e_result,
        },
        "member3": member3_result,
    }


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="LIFELINE Phase 2 integrated campaign runner."
    )

    selection = parser.add_mutually_exclusive_group(required=True)

    selection.add_argument(
        "--cases",
        type=str,
        help="Comma-separated case IDs, e.g. 53-00 or 53-00,53-01",
    )

    selection.add_argument(
        "--tier",
        choices=["S", "M", "L", "X"],
        help="Dataset tier to sample.",
    )

    parser.add_argument(
        "--n",
        type=int,
        help="Number of cases to sample when using --tier.",
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=53,
        help="Sampling group seed (default: 53).",
    )

    parser.add_argument(
        "--data",
        type=str,
        default="data/phase2_datasets",
        help="Dataset directory.",
    )

    parser.add_argument(
        "--compare",
        action="store_true",
        help="Run baseline campaign and compare it with primary.",
    )

    parser.add_argument(
        "--out",
        type=str,
        help="Optional JSON output file path.",
    )

    args = parser.parse_args()

    if args.tier and (args.n is None or args.n <= 0):
        parser.error("--tier requires a positive --n value.")

    if args.n is not None and args.n <= 0:
        parser.error("--n must be positive.")

    return args


def main():
    args = parse_arguments()

    data_dir = args.data

    # --------------------------------------------------
    # Select cases
    # --------------------------------------------------

    if args.cases:
        case_ids = [
            case_id.strip()
            for case_id in args.cases.split(",")
            if case_id.strip()
        ]

        if not case_ids:
            raise ValueError("No valid case IDs were supplied.")

    else:
        case_ids = sample_case_ids(
            data_dir,
            args.tier,
            args.n,
            group_seed=args.seed,
        )

    print(f"Selected cases: {case_ids}")

    # --------------------------------------------------
    # Run integrated pipeline
    # --------------------------------------------------

    results = []

    for index, case_id in enumerate(case_ids, start=1):
        print(
            f"\n[{index}/{len(case_ids)}] "
            f"Running case {case_id}..."
        )

        result = run_integrated_case(
            data_dir,
            case_id,
            do_compare=args.compare,
        )

        results.append(result)

        print(f"Case {case_id} completed.")

    # --------------------------------------------------
    # Build final output
    # --------------------------------------------------

    output = {
        "project": "LIFELINE Phase 2",
        "number_of_cases": len(results),
        "comparison_enabled": args.compare,
        "results": results,
    }

    json_output = json.dumps(
        output,
        indent=4,
        default=str,
    )

    if args.out:
        output_path = Path(args.out)
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        output_path.write_text(
            json_output,
            encoding="utf-8",
        )

        print(f"\nResults saved to: {output_path}")

    else:
        print("\n========== FINAL RESULTS ==========")
        print(json_output)

    print("\nAll selected cases completed successfully.")


if __name__ == "__main__":
    main()
