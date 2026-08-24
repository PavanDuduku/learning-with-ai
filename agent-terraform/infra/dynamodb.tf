resource "aws_dynamodb_table" "conversations" {
  name         = "agent-conversations"
  billing_mode = "PAY_PER_REQUEST"   # no capacity planning needed for learning scale
  hash_key     = "session_id"

  attribute {
    name = "session_id"
    type = "S"
  }
}
