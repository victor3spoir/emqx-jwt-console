variable "REPO" {
  default = "ghcr.io"
}
target "backend" {
  context = "./backend"
}

target "frontend" {
  context = "./frontend"
  
}