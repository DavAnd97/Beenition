from cdk8s import ApiObject, JsonPatch
from constructs import Construct


class BackendConfig(ApiObject):
    def __init__(self, scope: Construct, id: str, *, timeout_sec=30) -> None:
        super().__init__(scope, id, api_version="cloud.google.com/v1", kind="BackendConfig")

        self.add_json_patch(JsonPatch.add("/spec", {"timeoutSec": timeout_sec}))
