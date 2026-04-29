from cdk8s import App, Chart
from cdk8s_plus_28 import EnvValue, Ingress
from dotenv import find_dotenv, dotenv_values
import pathlib

from infra.k8s.util.frontend_config import FrontendConfig
from infra.k8s.util.gcp.managed_cert import ManagedCertificate
from infra.k8s.util.application import Application
from src.common.config import Mode, _MODE_TO_ENVFILE


class Environment:
    def __init__(
        self, environment: Mode, static_ip_name: str | None = None, domains: list[str] | None = None
    ):
        self.environment = environment
        filename = _MODE_TO_ENVFILE[environment]
        filepath = find_dotenv(filename)
        data = dotenv_values(filepath)
        self.application_settings = self.application_settings = {
            k: EnvValue.from_value(v) for k, v in data.items() if v
        }
        self._app = None
        self._ingress = None
        self._environment_chart = None
        self.out_dir = pathlib.Path(f"k8s-manifest/{self.environment}")
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.static_ip_name = static_ip_name
        self.domains = domains

    @property
    def app(self) -> App:
        if self._app is None:
            self._app = App(outdir=str(self.out_dir))
        return self._app

    @property
    def environment_chart(self) -> Chart:
        if not self._environment_chart:
            self._environment_chart = Application(self.app, "main", self.environment)
        return self._environment_chart

    @property
    def ingress(self) -> Ingress:
        if not self._ingress:
            if not self.domains:
                raise RuntimeError("Cannot have no domains")
            certificate = ManagedCertificate(
                self.environment_chart, f"{self.environment}-managed-cert", domains=self.domains
            )
            frontend = FrontendConfig(
                self.environment_chart,
                f"{self.environment}-frontend-config",
                redirect_to_https=True,
            )

            self._ingress = Ingress(
                self.environment_chart,
                f"{self.environment}-server-ingress",
            )
            self._ingress.metadata.add_annotation("kubernetes.io/ingress.class", "gce")
            self._ingress.metadata.add_annotation(
                "networking.gke.io/managed-certificates", certificate.name
            )
            self._ingress.metadata.add_annotation(
                "networking.gke.io/v1beta1.FrontendConfig", frontend.name
            )
            if self.static_ip_name:
                self._ingress.metadata.add_annotation(
                    "kubernetes.io/ingress.global-static-ip-name", self.static_ip_name
                )
        return self._ingress

    def synthesize(self) -> None:
        # Delete all in the outdir
        for file in self.out_dir.iterdir():
            file.unlink()
        self.app.synth()

    def __enter__(self) -> tuple[App, Mode, dict[str, EnvValue], Ingress, Chart]:
        return (
            self.app,
            self.environment,
            self.application_settings,
            self.ingress,
            self.environment_chart,
        )

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.synthesize()
