"""Deploy, verify, and clean up only the two stacks in this project."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen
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


def api_request(session, url, method, expected, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = AWSRequest(method=method, url=url, data=data, headers={"Content-Type": "application/json"})
    SigV4Auth(session.get_credentials().get_frozen_credentials(), "execute-api", session.region_name).add_auth(request)
    signed = request.prepare()
    try:
        with urlopen(Request(signed.url, data=data, headers=dict(signed.headers), method=method), timeout=30) as result:
            code, content = result.status, result.read()
    except HTTPError as error:
        code, content = error.code, error.read()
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["foundation", "application", "status", "smoke", "cleanup"])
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
    else:
        order = ("application", "foundation") if args.action == "cleanup" else tuple(STACKS)
        for stage in order:
            name, _ = STACKS[stage]
            stack = owned_stack(client, name, args.owner)
            if not stack:
                print(name, "not found")
                continue
            if args.action == "cleanup":
                client.delete_stack(StackName=name, RoleARN=role)
                client.get_waiter("stack_delete_complete").wait(
                    StackName=name, WaiterConfig={"Delay": 10, "MaxAttempts": 90},
                )
                print(name, "DELETE_COMPLETE")
            else:
                print(name, stack["StackStatus"], stack.get("RoleARN"), json.dumps(outputs(stack), indent=2))


if __name__ == "__main__":
    main()
