import json
from pathlib import Path

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import CriticalIssue, Issue, LowPriorityIssue, Reporter

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTERS_FILE = BASE_DIR / "reporters.json"
ISSUES_FILE = BASE_DIR / "issues.json"


def read_json(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def write_json(file_path, data):
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def append_json(file_path, record):
    records = read_json(file_path)
    records.append(record)
    write_json(file_path, records)


def parse_request_body(request):
    try:
        return json.loads(request.body)
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON body")


@csrf_exempt
def reporters(request):
    if request.method == "POST":
        try:
            data = parse_request_body(request)
            reporter = Reporter(
                data["id"],
                data["name"],
                data["email"],
                data["team"],
            )
            reporter.validate()

            reporters_data = read_json(REPORTERS_FILE)
            reporters_data.append(reporter.to_dict())
            write_json(REPORTERS_FILE, reporters_data)

            return JsonResponse(reporter.to_dict(), status=201)
        except ValueError as error:
            return JsonResponse({"error": str(error)}, status=400)
        except KeyError as error:
            return JsonResponse(
                {"error": f"Missing field: {error.args[0]}"},
                status=400,
            )

    if request.method == "GET":
        reporters_data = read_json(REPORTERS_FILE)
        reporter_id = request.GET.get("id")

        if reporter_id is not None:
            try:
                reporter_id = int(reporter_id)
            except ValueError:
                return JsonResponse({"error": "Invalid reporter ID"}, status=400)

            for reporter in reporters_data:
                if reporter["id"] == reporter_id:
                    return JsonResponse(reporter, status=200)

            return JsonResponse({"error": "Reporter not found"}, status=404)

        return JsonResponse(reporters_data, safe=False, status=200)

    return JsonResponse({"error": "Method not allowed"}, status=405)


def build_issue(data):
    if data["priority"] == "critical":
        return CriticalIssue(
            data["id"],
            data["title"],
            data["description"],
            data["status"],
            data["priority"],
            data["reporter_id"],
            data.get("created_at"),
        )
    if data["priority"] == "low":
        return LowPriorityIssue(
            data["id"],
            data["title"],
            data["description"],
            data["status"],
            data["priority"],
            data["reporter_id"],
            data.get("created_at"),
        )
    return Issue(
        data["id"],
        data["title"],
        data["description"],
        data["status"],
        data["priority"],
        data["reporter_id"],
        data.get("created_at"),
    )


@csrf_exempt
def issues(request):
    if request.method == "POST":
        data = {}
        try:
            data = parse_request_body(request)
            issue = build_issue(data)
            issue.validate()

            append_json(ISSUES_FILE, issue.to_dict())

            response_data = issue.to_dict()
            response_data["message"] = issue.describe()
            return JsonResponse(response_data, status=201)
        except ValueError as error:
            error_response = {"error": str(error)}
            failed_record = dict(data)
            failed_record["error"] = str(error)
            append_json(ISSUES_FILE, failed_record)
            return JsonResponse(error_response, status=400)
        except KeyError as error:
            error_message = f"Missing field: {error.args[0]}"
            error_response = {"error": error_message}
            failed_record = dict(data)
            failed_record["error"] = error_message
            append_json(ISSUES_FILE, failed_record)
            return JsonResponse(error_response, status=400)

    if request.method == "GET":
        issues_data = read_json(ISSUES_FILE)
        issue_id = request.GET.get("id")
        status = request.GET.get("status")

        if issue_id is not None:
            try:
                issue_id = int(issue_id)
            except ValueError:
                return JsonResponse({"error": "Invalid issue ID"}, status=400)

            for issue in issues_data:
                if issue.get("id") == issue_id:
                    return JsonResponse(issue, status=200)

            return JsonResponse({"error": "Issue not found"}, status=404)

        if status is not None:
            filtered_issues = [
                issue
                for issue in issues_data
                if issue.get("status") == status
            ]
            return JsonResponse(filtered_issues, safe=False, status=200)

        return JsonResponse(issues_data, safe=False, status=200)

    return JsonResponse({"error": "Method not allowed"}, status=405)