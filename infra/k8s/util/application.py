from cdk8s import Chart
from cdk8s_plus_28 import Namespace
from constructs import Construct

from src.common.config import Mode


class Application(Chart):
    def __init__(self, scope: Construct, id: str, environment_mode: Mode):
        super().__init__(scope, id)
        self.environment_mode = environment_mode
        self.id = id
        self._namespace_name = f"{self.id}-{self.environment_mode.name.lower()}"
        self._namespace = Namespace(
            self, self._namespace_name, metadata={"name": self._namespace_name}
        )

    @property
    def namespace(self) -> str | None:
        return self._namespace_name
