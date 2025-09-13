package gateway

default allow = false

# input example:
# {
#   "user": "demo",
#   "tools": ["web_search"],
#   "pii": true,
#   "client_ip": "..."
# }

allow {
  not input.pii
  every t in input.tools { t == "web_search" or t == "retrieval" }
}
