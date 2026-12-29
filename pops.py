"""PoP latency health report."""

from constants import BUDGET_MS, POPS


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
        # print(f"checking, pop {pop["name"]}, samples {samples}")
        # print(f"checking, {pop["name"]=}, {samples=}")
        stats = analyze(samples, budget)
        results.append({"pop": pop["name"], "region": pop["region"], **stats})
    return results

def main():
    for row in report():
            print(f"{row['pop']:>4} {row['region']:>3} {row['avg_ms']:>7} {row['worst_ms']:>5}  {row['status']}")


if __name__ == "__main__":
    main()