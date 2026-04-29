from cdk8s import ApiObject, JsonPatch
from constructs import Construct


class ManagedCertificate(ApiObject):
    def __init__(self, scope: Construct, id: str, *, domains: list[str]):
        super().__init__(scope, id, api_version="networking.gke.io/v1", kind="ManagedCertificate")

        if len(domains) == 0:
            raise ValueError("At least one domain is required")

        self.add_json_patch(
            JsonPatch.add("/spec", {"domains": domains}),
        )
