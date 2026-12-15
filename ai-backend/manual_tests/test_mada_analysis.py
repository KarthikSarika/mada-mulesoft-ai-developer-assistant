
import json
import urllib.request
from pathlib import Path


BASE_URL = "http://127.0.0.1:8000"


def main():
    xml_path = Path("sample-mule.xml")

    if not xml_path.exists():
        print(f"XML file not found: {xml_path}")
        return

    xml_content = xml_path.read_text(encoding="utf-8-sig")

    request_data = {
        "filename": xml_path.name,
        "xml_content": xml_content
    }

    request_body = json.dumps(request_data).encode("utf-8")

    request = urllib.request.Request(
        f"{BASE_URL}/analyze/xml",
        data=request_body,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(
                response.read().decode("utf-8")
            )

            print("HTTP Status:", response.status)
            print("Success:", result.get("success"))
            print("Message:", result.get("message"))

            analysis = result.get("analysis", {})

            print("\nAnalysis Status:", analysis.get("status"))
            print("\nAvailable Analysis Modules:")

            for name in analysis.get("analyses", {}):
                print("-", name)

            print("\nAnalyzer Errors:")
            print(json.dumps(
                analysis.get("errors", []),
                indent=4
            ))

    except Exception as error:
        print("Test failed:", error)


if __name__ == "__main__":
    main()
