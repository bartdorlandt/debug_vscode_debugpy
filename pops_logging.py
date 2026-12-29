"""PoP latency health report, with logging to pops.log."""

import logging
import os

from constants import BUDGET_MS, POPS

log = logging.getLogger(__name__)


def analyze(samples, budget_ms):
    """Summarise one PoP. Note: it gets the samples, not the PoP itself."""
    avg = sum(samples) / len(samples)
    worst = max(samples)
    status = "OK" if avg <= budget_ms else "SLOW"
    return {"avg_ms": round(avg, 1), "worst_ms": worst, "status": status}


def report(pops=POPS):
    results = []
    for pop in pops:
        budget = BUDGET_MS[pop["region"]]
        samples = pop["samples"]
        log.debug("checking %s samples=%s budget=%s", pop["name"], samples, budget)
        stats = analyze(samples, budget)
        results.append({"pop": pop["name"], "region": pop["region"], **stats})
    return results


def main():
    logging.basicConfig(
        filename="pops.log",
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)-7s %(funcName)s:%(lineno)d %(message)s",
    )
    log.info("report started for %d PoPs", len(POPS))
    try:
        rows = report()
    except Exception:
        log.exception("report failed")
        raise
    for row in rows:
        print(f"{row['pop']:>4} {row['region']:>3} {row['avg_ms']:>7} {row['worst_ms']:>5}  {row['status']}")


if __name__ == "__main__":
    main()
