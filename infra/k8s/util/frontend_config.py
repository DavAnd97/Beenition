from cdk8s import ApiObject, JsonPatch
from constructs import Construct


class FrontendConfig(ApiObject):
    def __init__(self, scope: Construct, id: str, *, redirect_to_https: bool = True):
        super().__init__(scope, id, api_version="networking.gke.io/v1beta1", kind="FrontendConfig")

        self.add_json_patch(
            JsonPatch.add("/spec", {"redirectToHttps": {"enabled": redirect_to_https}}),
        )
