
def evaluate_classification(predicted_category, expected_category):
    return predicted_category == expected_category


def evaluate_routing(logs, expected_category):
    expected_logs = {
        "network": "Network department checked",
        "system": "System department checked",
        "software": "Software department checked",
        "general": "General IT department checked"
    }

    return expected_logs[expected_category] in logs


def evaluate_completeness(response):
    required_sections = [
        "Possible reason:",
        "Troubleshooting steps:",
        "Contact IT support:"
    ]

    sections_present = all(
        section in response for section in required_sections
    )

    step_count = sum(
        1 for line in response.splitlines()
        if line.strip().startswith(("1.", "2.", "3."))
    )

    return sections_present and step_count == 3


def evaluation_report(result, expected_category, response_time):

    predicted_category = (
        result["approved_category"] or result["category"]
    )

    classification = evaluate_classification(
        predicted_category, expected_category
    )

    routing = evaluate_routing(
        result["logs"], expected_category
    )

    completeness = evaluate_completeness(result["response"])

    print("\n======= EVALUATION REPORT =======")
    print("Classification:", "PASS" if classification else "FAIL")
    print("Routing:", "PASS" if routing else "FAIL")
    print("Completeness:", "PASS" if completeness else "FAIL")
    print(f"Response Time: {response_time:.2f} seconds")
