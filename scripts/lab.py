"""Deploy, verify, and clean up only the two stacks in this project."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from time import monotonic, sleep
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen
from uuid import uuid4

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest
from botocore.exceptions import ClientError, WaiterError


ROOT = Path(__file__).resolve().parents[1]
PROJECT = "CdkLearnerLab"
STACKS = {
    "foundation": ("cdk-lab-813-foundation", "CdkLabFoundation.template.json"),
    "application": ("cdk-lab-813-application", "CdkLabApplication.template.json"),
}


def find_stack(client, name):
    try:
        return client.describe_stacks(StackName=name)["Stacks"][0]
    except ClientError as exc:
        err = exc.response["Error"]
        if err["Code"] == "ValidationError" and "does not exist" in err["Message"]:
            return None
        raise


def owned_stack(client, name, owner):
    stack = find_stack(client, name)
    if stack and {tag["Key"]: tag["Value"] for tag in stack.get("Tags", [])}.get("Project") != PROJECT:
        raise SystemExit(f"Stack {name} belongs to another project.")
    if stack and {tag["Key"]: tag["Value"] for tag in stack.get("Tags", [])}.get("Owner") != owner:
        raise SystemExit(f"Stack {name} has a different Owner tag.")
    return stack


def outputs(stack):
    return {item["OutputKey"]: item["OutputValue"] for item in stack.get("Outputs", [])}


def deploy(client, stage, owner, role, template_dir):
    name, filename = STACKS[stage]
    body = (template_dir / filename).read_text(encoding="utf-8")
    client.validate_template(TemplateBody=body)
    params = {"Owner": owner}
    if stage == "application":
        foundation = owned_stack(client, STACKS["foundation"][0], owner)
        if not foundation or foundation["StackStatus"] not in {"CREATE_COMPLETE", "UPDATE_COMPLETE"}:
            raise SystemExit("Deploy the foundation successfully before creating the application.")
        params.update({key: value for key, value in outputs(foundation).items() if key != "ArtifactsBucket"})
    request = {
        "StackName": name,
        "TemplateBody": body,
        "Parameters": [{"ParameterKey": k, "ParameterValue": v} for k, v in params.items()],
        "RoleARN": role,
        "Tags": [{"Key": "Project", "Value": PROJECT}, {"Key": "Owner", "Value": owner}],
    }
    stack = owned_stack(client, name, owner)
    if stack:
        if stack["StackStatus"] not in {"CREATE_COMPLETE", "UPDATE_COMPLETE", "UPDATE_ROLLBACK_COMPLETE"}:
            raise SystemExit(f"{name}: {stack['StackStatus']}. See CloudFormation events before retrying.")
        try:
            client.update_stack(**request)
        except ClientError as exc:
            if "No updates are to be performed" in exc.response["Error"]["Message"]:
                print(name, "unchanged")
                return stack
            raise
        waiter = "stack_update_complete"
    else:
        client.create_stack(**request, TimeoutInMinutes=15)
        waiter = "stack_create_complete"
    print(name, waiter, "requested", flush=True)
    try:
        client.get_waiter(waiter).wait(StackName=name, WaiterConfig={"Delay": 10, "MaxAttempts": 90})
    except WaiterError:
        for event in client.describe_stack_events(StackName=name)["StackEvents"][:20]:
            if event["ResourceStatus"].endswith("FAILED"):
                print(event["LogicalResourceId"], event["ResourceStatusReason"], file=sys.stderr)
        raise
    return find_stack(client, name)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *_args, **_kwargs):
        return None


def send_api_request(session, url, method, data=None, *, signed=True):
    request = AWSRequest(method=method, url=url, data=data, headers={"Content-Type": "application/json"})
    if signed:
        credentials = session.get_credentials().get_frozen_credentials()
        SigV4Auth(credentials, "execute-api", session.region_name).add_auth(request)
    prepared = request.prepare()
    outgoing = Request(prepared.url, data=data, headers=dict(prepared.headers), method=method)
    try:
        with build_opener(NoRedirect()).open(outgoing, timeout=30) as result:
            return result.status, result.read(), result.headers
    except HTTPError as error:
        with error:
            return error.code, error.read(), error.headers


def api_request(session, url, method, expected, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    code, content, _ = send_api_request(session, url, method, data)
    if code != expected:
        raise RuntimeError(f"{method} {url}: expected HTTP {expected}, received {code} {content[:250]!r}")
    print(method, url, f"HTTP {code}")
    return json.loads(content)


def smoke(session, client, owner):
    stack = owned_stack(client, STACKS["application"][0], owner)
    if not stack:
        raise SystemExit("Deploy the application before running the smoke test.")
    url = outputs(stack)["ApiUrl"]
    assert api_request(session, url + "/health", "GET", 200)["status"] == "ok"
    note_id = "demo-" + uuid4().hex[:10]
    note_url = url + "/notes/" + note_id
    assert api_request(session, note_url, "GET", 404)["error"] == "Note not found"
    assert api_request(session, note_url, "PUT", 400, {})["error"]
    message = {"title": "Ghi chú thử nghiệm", "text": "AWS Learner Lab"}
    saved = api_request(session, note_url, "PUT", 200, message)
    assert saved == {"id": note_id, **message}
    assert api_request(session, note_url, "GET", 200) == saved
    try:
        with urlopen(url + "/health", timeout=20) as unsigned:
            raise RuntimeError(f"Unsigned request was accepted: HTTP {unsigned.status}")
    except HTTPError as error:
        if error.code not in (401, 403):
            raise
        print("Unsigned GET /health", f"HTTP {error.code}")
    print("Smoke test passed")


def verify_notes_api(session, url):
    # The configured stage limits normal traffic to five requests per second.
    note_path = "/notes/week2-" + uuid4().hex
    initial = {"title": "Ghi chú tuần 2", "text": "Bản đầu"}
    updated = {"title": "Ghi chú tuần 2", "text": "Bản cập nhật"}
    note_id = note_path.rsplit("/", 1)[1]
    validation_error = {"error": "Supply a non-empty title and optional text"}
    cases = [
        ("health", "GET", "/health", None, 200, {"status": "ok"}),
        ("missing note", "GET", note_path, None, 404, {"error": "Note not found"}),
        ("create", "PUT", note_path, initial, 200, {"id": note_id, **initial}),
        ("read", "GET", note_path, None, 200, {"id": note_id, **initial}),
        ("overwrite", "PUT", note_path, updated, 200, {"id": note_id, **updated}),
        ("read updated", "GET", note_path, None, 200, {"id": note_id, **updated}),
        ("missing title", "PUT", note_path, {}, 400, validation_error),
        ("blank title", "PUT", note_path, {"title": "  "}, 400, validation_error),
        ("malformed JSON", "PUT", note_path, b'{"title":', 400, validation_error),
        ("wrong field type", "PUT", note_path, {"title": "Valid", "text": 3}, 400, validation_error),
        ("title too long", "PUT", note_path, {"title": "a" * 121}, 400, validation_error),
        ("text too long", "PUT", note_path, {"title": "Valid", "text": "a" * 2001}, 400, validation_error),
        ("invalid note ID", "GET", "/notes/invalid.id", None, 400, {"error": "Invalid note ID"}),
        ("read after rejected writes", "GET", note_path, None, 200, {"id": note_id, **updated}),
    ]
    expected_logs = {}
    for label, method, path, body, status, payload in cases:
        data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8") if body is not None else None
        code, raw, headers = send_api_request(session, url + path, method, data)
        if code != status:
            raise RuntimeError(f"{label}: expected HTTP {status}, got {code}")
        if json.loads(raw) != payload:
            raise RuntimeError(f"{label}: unexpected response body")
        request_id = headers.get("X-Notes-Request-Id", "")
        if not re.fullmatch(r"[0-9A-Fa-f-]{36}", request_id) or request_id in expected_logs:
            raise RuntimeError(f"{label}: missing or repeated Lambda request ID. Deploy the current template.")
        route = method + (" /health" if path == "/health" else " /notes/{id}")
        expected_logs[request_id] = (route, status)
        print(f"PASS signed {method} {label}: HTTP {code} lambda_request_id={request_id}", flush=True)
        sleep(0.25)

    for method, path, data in [
        ("GET", "/health", None),
        ("GET", note_path, None),
        ("PUT", note_path, json.dumps(initial).encode("utf-8")),
    ]:
        code, _, headers = send_api_request(session, url + path, method, data, signed=False)
        if code not in (401, 403) or headers.get("X-Notes-Request-Id"):
            raise RuntimeError(f"Unsigned {method} {path}: expected gateway rejection, got HTTP {code}")
        print(f"PASS unsigned {method} {'/health' if path == '/health' else '/notes/{id}'}: HTTP {code}", flush=True)
        sleep(0.25)
    return expected_logs


def confirm_lambda_logs(client, log_group, start, expected):
    missing = dict(expected)
    deadline = monotonic() + 55
    print(f"Waiting for CloudWatch Logs: {log_group}", flush=True)
    paginator = client.get_paginator("filter_log_events")
    while True:
        for page in paginator.paginate(logGroupName=log_group, startTime=start, filterPattern='"notes_request"'):
            for event in page.get("events", []):
                match = re.search(r"notes_request id=([0-9A-Fa-f-]{36}) route=(.+?) status=(\d{3})\s*$",
                                  event["message"])
                if not match or match[1] not in missing:
                    continue
                request_id, route, status = match.groups()
                if missing[request_id] != (route, int(status)):
                    raise RuntimeError(f"CloudWatch log does not match HTTP result for {request_id}")
                del missing[request_id]
                timestamp = datetime.fromtimestamp(event["timestamp"] / 1000).astimezone().isoformat(timespec="seconds")
                print(f"MATCH {timestamp} {request_id} {route} HTTP {status}", flush=True)
        if not missing:
            return
        if monotonic() >= deadline:
            raise RuntimeError(f"CloudWatch did not return {len(missing)} of {len(expected)} Lambda log entries in time")
        sleep(5)


def verify_week2(session, client, owner):
    stack_name = STACKS["application"][0]
    stack = owned_stack(client, stack_name, owner)
    if not stack or stack["StackStatus"] not in {"CREATE_COMPLETE", "UPDATE_COMPLETE", "UPDATE_ROLLBACK_COMPLETE"}:
        raise SystemExit("Deploy the current application template successfully before running the Week 2 check.")
    url = outputs(stack)["ApiUrl"]
    if not re.fullmatch(r"https://[a-z0-9]+\.execute-api\." + re.escape(session.region_name) + r"\.amazonaws\.com", url):
        raise SystemExit("The application's ApiUrl does not match the Learner Lab API Gateway endpoint.")
    start = int(datetime.now().timestamp() * 1000) - 30000
    expected = verify_notes_api(session, url)
    confirm_lambda_logs(session.client("logs"), f"/aws/lambda/{stack_name}-api", start, expected)
    print(f"Week 2 passed: {len(expected) + 3} HTTP checks, {len(expected)} matching Lambda logs")


def verify_week3(session, client, owner):
    stack_name = STACKS["application"][0]
    stack = owned_stack(client, stack_name, owner)
    if not stack:
        raise SystemExit("Deploy the application stack before checking monitoring.")
    if not stack.get("RoleARN", "").endswith(":role/LabRole"):
        raise SystemExit("The application stack does not use LabRole.")

    function = session.client("lambda").get_function_configuration(
        FunctionName=f"{stack_name}-api",
    )
    if not function["Role"].endswith(":role/LabRole"):
        raise RuntimeError("The deployed Lambda does not use LabRole.")

    alarms = session.client("cloudwatch").describe_alarms_for_metric(
        Namespace="AWS/Lambda", MetricName="Errors",
        Dimensions=[{"Name": "FunctionName", "Value": function["FunctionName"]}],
    )["MetricAlarms"]
    settings = {
        "Statistic": "Sum", "Period": 300, "Threshold": 1,
        "EvaluationPeriods": 1, "TreatMissingData": "notBreaching",
        "ComparisonOperator": "GreaterThanOrEqualToThreshold",
    }
    matching = [
        alarm for alarm in alarms
        if all(alarm.get(key) == value for key, value in settings.items())
    ]
    if not matching:
        raise RuntimeError("No Lambda Errors alarm matches the expected settings.")
    for alarm in matching:
        print("ALARM", alarm["AlarmName"], alarm["StateValue"])
    verify_week2(session, client, owner)


def inventory(client, owner):
    for name, _ in STACKS.values():
        stack = owned_stack(client, name, owner)
        if not stack:
            print(name, "not found")
            continue
        print(name, stack["StackStatus"])
        pages = client.get_paginator("list_stack_resources").paginate(StackName=stack["StackId"])
        for page in pages:
            for resource in page["StackResourceSummaries"]:
                print(" ", resource["ResourceType"], resource["LogicalResourceId"],
                      resource.get("PhysicalResourceId", "-"), resource["ResourceStatus"])


def cleanup(session, client, owner, role):
    # Verify ownership of both stacks before deleting either of them.
    stacks = [owned_stack(client, STACKS[key][0], owner) for key in ("application", "foundation")]
    foundation = stacks[1]
    bucket = outputs(foundation).get("ArtifactsBucket") if foundation else None
    if bucket:
        try:
            listing = session.client("s3").list_object_versions(Bucket=bucket, MaxKeys=1)
        except ClientError as exc:
            if exc.response["Error"]["Code"] != "NoSuchBucket":
                raise
        else:
            if listing.get("Versions") or listing.get("DeleteMarkers") or listing.get("IsTruncated"):
                raise SystemExit(f"Back up and empty {bucket} before deleting the stacks.")
    for stack, stage in zip(stacks, ("application", "foundation")):
        name = STACKS[stage][0]
        if not stack:
            print(name, "not found")
            continue
        if stack["StackStatus"] != "DELETE_IN_PROGRESS":
            client.delete_stack(StackName=stack["StackId"], RoleARN=role)
        client.get_waiter("stack_delete_complete").wait(
            StackName=stack["StackId"], WaiterConfig={"Delay": 10, "MaxAttempts": 90},
        )
        print(name, "DELETE_COMPLETE")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["foundation", "application", "status", "inventory", "smoke", "verify-week2", "verify-week3", "cleanup"])
    parser.add_argument("--account", required=True, help="12-digit AWS Learner Lab account ID")
    parser.add_argument("--owner", required=True, help="Value of the Owner tag")
    parser.add_argument("--region", default="us-east-1", choices=["us-east-1", "us-west-2"])
    parser.add_argument("--templates", type=Path, default=ROOT / "cdk.out")
    args = parser.parse_args()
    session = boto3.Session(region_name=args.region)
    identity = session.client("sts").get_caller_identity()
    if identity["Account"] != args.account:
        raise SystemExit("AWS session does not match the requested Learner Lab account.")
    role = f"arn:{identity['Arn'].split(':')[1]}:iam::{args.account}:role/LabRole"
    print(f"Account {args.account} | Region {args.region} | {datetime.now().astimezone().isoformat(timespec='seconds')}")
    client = session.client("cloudformation")
    if args.action in STACKS:
        stack = deploy(client, args.action, args.owner, role, args.templates)
        print(stack["StackStatus"], json.dumps(outputs(stack), indent=2))
    elif args.action == "smoke":
        smoke(session, client, args.owner)
    elif args.action == "verify-week2":
        verify_week2(session, client, args.owner)
    elif args.action == "verify-week3":
        verify_week3(session, client, args.owner)
    elif args.action == "inventory":
        inventory(client, args.owner)
    elif args.action == "cleanup":
        cleanup(session, client, args.owner, role)
    else:
        for name, _ in STACKS.values():
            stack = owned_stack(client, name, args.owner)
            if not stack:
                print(name, "not found")
                continue
            print(name, stack["StackStatus"], stack.get("RoleARN"), json.dumps(outputs(stack), indent=2))


if __name__ == "__main__":
    main()
