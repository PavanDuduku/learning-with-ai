import json
import boto3

dynamodb = boto3.resource("dynamodb", region_name="us-east-1")
table = dynamodb.Table("agent-conversations")


def load_messages(session_id):
    response = table.get_item(Key={"session_id": session_id})
    item = response.get("Item")
    return json.loads(item["messages"]) if item else []


def save_messages(session_id, messages):
    table.put_item(Item={"session_id": session_id, "messages": json.dumps(messages)})
