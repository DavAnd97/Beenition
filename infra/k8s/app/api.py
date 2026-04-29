import json

from cdk8s import Size, Chart, Duration
from cdk8s_plus_28 import (
    Deployment,
    ContainerProps,
    Service,
    ServicePort,
    ServiceType,
    Ingress,
    IngressBackend,
    ContainerResources,
    CpuResources,
    Cpu,
    MemoryResources,
    ContainerSecurityContextProps,
    EnvValue,
    Probe,
    ServiceAccount,
    VolumeMount,
    Secret,
    Volume,
    PathMapping,
)

from infra.k8s.util.gcp.backend import BackendConfig
from infra.k8s.util.image import get_image_by_tag


class API:
    def __init__(
        self,
        environment_ingress: Ingress,
        chart: Chart,
        postgres_service: Service,
        llm_vision_service: Service,
    ):
        service_account = ServiceAccount.from_service_account_name(
            chart,
            "bootstrap-service-account-1",
            "bootstrap-service-account",
        )

        service_account_secret = Secret(
            chart,
            "bootstrap-service-account-secret",
            string_data={
                "google-cloud-key": json.dumps(
                    {
                        "type": "service_account",
                        "project_id": "beenition",
                        "private_key_id": "f9407cbbb127c8646a34034a87ac980403fbac36",
                        "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQCsCRf1uxJghyPH\nZVdz2auYr9RuwctB4VOQMXbKghBNKrwTRu1IFrBg0yOJ8FgSHlJj6jOExZJfFz4t\nuEan7kcCA0Kc1GWJRpTC5hORtDJHbu0dM3+scFuK9ARFpQ9OwV14t4euf0V/RIXh\nxnicBHbfc23zlS45cYVMYn1Z4dJbNikRl0O0Mti30uj+azoNVeiNlPUJjVN+7Kde\nua/mBHR/ROlSsrD7nx3+byqa6CFvlAU2KCkG8/iMaTTDlaQx8FscenbTUEoZe3Ew\n+pkq+tfxkiPL+ulOmNDg2jF853bZoSrA/czBtyLqJLFTWBNGD/RJ4FRoZ8JI8Zt2\n79O0XgklAgMBAAECggEASQTJEycWOztQz9qvPkBW6YVD1MjThUBmz+52vahr09z+\nG+6AWxcqQMaNMIh/UR1mmfr3Z/TV1h+O6CftcWyc3flVRiyOdjArhvfRuYeyyYgH\nA1xu5dmAuV8uCwNull5TVqALamChtk12x+gOHCZ28AvV0MvyZTZOPigVjVdgig6m\nKSTZ6WwC1Jjox+IQ2CO/zuwq6zTGtOTSPMuCKprd36t3TJhw14UsbS5Ui1LokOfZ\nN3JVp6aor3YLYz0RAgE4UlYBMUTnzN66AZqlsF9XN7KXXsbxZR0CaU3Rdt4JF1oj\nkUfo75UGLpyns+OZBBR2r1GhzswlAwVsKtkUcFbDBwKBgQDZTZkF+eZHrQzEz+YS\n9reAeqHfBPuUNToj2Qvp0mOud0yr3KpVBNLeJLFaqfsFPc3VRkr0qM+ffs3fYE5L\n/XKgf/XPFJm47Eyisd7OSHWA8dWJu5Fl8BnX2hCvos7Wid89YhU8K+WDQkJExQfG\n6zk+qN/n9JxCJ35CopeWGoiy2wKBgQDKq9bcOOOwhBQqvH1Z1S7xXFmDn8nIEhwj\nKMjKPXTEz7ZRbBPEY2BwehJ3Ly+kEANcDxEkR94PZimDxOkz+w+t1RBmibmZUZqo\n46pkmJUSY5Q+yvnYS6O64RRi6L9lspVqtZ713uyya3jEzNP6ZPUxSz5cHNy52yTA\nC46M7arz/wKBgQCitafPAb+cC8dz1ve/W10rpqduBp0Z7IEMNojlG9Pn3wxZ43Dn\nGCWMkIz8BisfUZe+ClQ1vfE4zAn7KHF4FN6vryCvXg18mfMIH4dljnvtgScTao8E\ndTPknDPCT3XwzmuJ2tdrprLEBej49U9NcvP6JxkA5ffa0ReJbZVzn4qb4QKBgBDA\nfWT8is1nTWdu5wmK1nN6x6daiMoxvQOm9lnJFKLD7HT0cvnToQALBwW078Im1LBC\nSo9uJUuujRXoK8JxKQ2cQ9vF3IJwvVDiaI4iEohPlMxP6LDZJ7JlslKunEtipHkK\nhBYclAH3YicaKxdSSvYFGyVv+Uqfc30wN1sstemvAoGAEX0V61bfR1IxhA3wciFK\nhuVg07rHWv3Y/YJwO41VMFYruugeWjN35dZ4YjoS1nXsKutlKe2t2m5/ru+aEkyw\nqrm1CEcw3pRaFGZ+RTO+ZXBbeFOrd7sY255LPfXz9MsVdsXIJvwop23sa+3T20Ne\nf9Qp5yyKffgSyhnTPnZhmwo=\n-----END PRIVATE KEY-----\n",
                        "client_email": "bootstrap@beenition.iam.gserviceaccount.com",
                        "client_id": "100066252602770536523",
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                        "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/bootstrap%40beenition.iam.gserviceaccount.com",
                        "universe_domain": "googleapis.com",
                    }
                )
            },
        )

        deploy = Deployment(
            chart,
            "api-deployment",
            replicas=1,
            service_account=service_account,
            automount_service_account_token=True,
            init_containers=[
                ContainerProps(
                    name="alembic",
                    image=get_image_by_tag("main"),
                    env_variables={
                        "MODE": EnvValue.from_value("prod"),
                        "DB_CONFIG__HOST": EnvValue.from_value(postgres_service.name),
                        "DB_CONFIG__USER": EnvValue.from_value("beenition"),
                        "DB_CONFIG__PASSWORD": EnvValue.from_value("beenition"),
                        "DB_CONFIG__DATABASE": EnvValue.from_value("beenition"),
                    },
                    command=["bash", "-c", "poetry run alembic upgrade head"],
                    resources=ContainerResources(
                        cpu=CpuResources(request=Cpu.millis(100)),
                        memory=MemoryResources(
                            limit=Size.mebibytes(128), request=Size.mebibytes(128)
                        ),
                    ),
                    security_context=ContainerSecurityContextProps(
                        ensure_non_root=False,
                        read_only_root_filesystem=False,
                    ),
                )
            ],
            containers=[
                ContainerProps(
                    name="api",
                    image=get_image_by_tag("main"),
                    port=8000,
                    resources=ContainerResources(
                        cpu=CpuResources(request=Cpu.millis(100)),
                        memory=MemoryResources(request=Size.mebibytes(128)),
                    ),
                    volume_mounts=[
                        VolumeMount(
                            # Google Application Credentials
                            path="/app/gcloud/",
                            volume=Volume.from_secret(
                                chart,
                                "google-cloud-key-volume",
                                secr=service_account_secret,
                                items={
                                    "google-cloud-key": PathMapping(
                                        path="application_default_credentials.json"
                                    )
                                },
                            ),
                        )
                    ],
                    env_variables={
                        "MODE": EnvValue.from_value("prod"),
                        "DB_CONFIG__HOST": EnvValue.from_value(postgres_service.name),
                        "DB_CONFIG__USER": EnvValue.from_value("beenition"),
                        "DB_CONFIG__PASSWORD": EnvValue.from_value("beenition"),
                        "DB_CONFIG__DATABASE": EnvValue.from_value("beenition"),
                        "NEW_RELIC_APP_NAME": EnvValue.from_value("client-service-prod"),
                        "NEW_RELIC_CONFIG_FILE": EnvValue.from_value("newrelic.ini"),
                        "LLAVA_CONFIG__HOST": EnvValue.from_value(llm_vision_service.name),
                        "LLAVA_CONFIG__PORT": EnvValue.from_value(str(llm_vision_service.port)),
                        "GOOGLE_APPLICATION_CREDENTIALS": EnvValue.from_value(
                            "/app/gcloud/application_default_credentials.json"
                        ),
                    },
                    liveness=Probe.from_http_get(
                        path="/health/v1/liveness",
                        initial_delay_seconds=Duration.seconds(60),
                    ),
                    readiness=Probe.from_http_get(
                        path="/health/v1/readiness",
                        initial_delay_seconds=Duration.seconds(60),
                    ),
                    command=[
                        "bash",
                        "-c",
                        "poetry run newrelic-admin run-program  uvicorn --host 0.0.0.0 --port 8000 src.service.client.main:app",
                    ],
                    security_context=ContainerSecurityContextProps(
                        ensure_non_root=False,
                        read_only_root_filesystem=False,
                    ),
                ),
            ],
        )

        backend = BackendConfig(
            chart,
            "api-backend",
            timeout_sec=120,
        )

        service = Service(
            chart,
            "api-service",
            metadata={
                "annotations": {
                    "cloud.google.com/backend-config": f'{{"default": "{backend.name}"}}'
                }
            },
            type=ServiceType.CLUSTER_IP,
            ports=[ServicePort(port=8000, target_port=8000)],
            selector=deploy.to_pod_selector(),
        )

        environment_ingress.add_host_rule(
            "api.beenition.com", "/", IngressBackend.from_service(service)
        )
