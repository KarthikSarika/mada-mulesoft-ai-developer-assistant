
from pathlib import Path

from app.agents.mule_project_analyzer import MuleProjectAnalyzer
from app.agents.analysis_report_agent import AnalysisReportAgent


XML_FILE = Path(
    r"C:\Users\Karthik\AnypointStudio\studio-workspace"
    r"\poc-3-student-batch-papi\src\main\mule\implementation.xml"
)


def main():
    print("Starting MADA Analysis Report Test...")

    if not XML_FILE.exists():
        print(f"XML file not found: {XML_FILE}")
        return

    # 1. Run the existing unified analyzer.
    analyzer = MuleProjectAnalyzer()
    analysis_result = analyzer.analyze_file(str(XML_FILE))

    # 2. Generate the readable report.
    report_agent = AnalysisReportAgent()
    report = report_agent.generate_report(analysis_result)

    # 3. Display the report.
    print("\nMADA ANALYSIS REPORT")
    print("=" * 65)
    print(report)
    print("=" * 65)

    # 4. Save the report.
    output_file = Path("mada-analysis-report.md")
    output_file.write_text(report, encoding="utf-8")

    print(f"\nReport saved successfully: {output_file}")


if __name__ == "__main__":
    main()
