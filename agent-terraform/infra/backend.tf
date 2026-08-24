terraform {
  backend "s3" {
    bucket       = "agent-service-tfstate-765120758351" 
    key          = "agent-service/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}