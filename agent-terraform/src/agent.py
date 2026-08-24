import json
import logging
import boto3

from tools import tool_config, execute_tool

logger = logging.getLogger()
logger.setLevel(logging.INFO)

bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
MODEL_ID = "amazon.nova-lite-v1:0"


def run_agent(user_message, messages=None):
    """
    messages=None means "start a fresh conversation." Passing in an
    existing list (loaded from DynamoDB by storage.py) means "continue
    this conversation" — same function handles both cases.
    """
    if messages is None:
        messages = []
    messages.append({"role": "user", "content": [{"text": user_message}]})

    while True:
        response = bedrock.converse(
            modelId=MODEL_ID,
            messages=messages,
            toolConfig=tool_config,
        )

        stop_reason = response["stopReason"]
        output_message = response["output"]["message"]
        messages.append(output_message)

        if stop_reason == "tool_use":
            tool_use_blocks = [c["toolUse"] for c in output_message["content"] if "toolUse" in c]
            tool_result_contents = []

            for block in tool_use_blocks:
                tool_name = block["name"]
                tool_use_id = block["toolUseId"]
                tool_input = block.get("input", {})

                logger.info(json.dumps({"event": "tool_call", "tool": tool_name, "input": tool_input}))

                try:
                    result = execute_tool(tool_name, tool_input)
                    status = "success"
                except Exception as e:
                    result = {"error": str(e)}
                    status = "error"

                tool_result_contents.append({
                    "toolResult": {
                        "toolUseId": tool_use_id,
                        "content": [{"json": {"result": result}}],
                        "status": status,
                    }
                })

            messages.append({"role": "user", "content": tool_result_contents})
            continue

        else:
            final_text = next(c["text"] for c in output_message["content"] if "text" in c)
            return final_text, messages
