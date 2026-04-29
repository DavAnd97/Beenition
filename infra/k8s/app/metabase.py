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
    PersistentVolumeClaim,
    PersistentVolumeAccessMode,
    PersistentVolumeMode,
    Volume,
    VolumeMount,
)

from infra.k8s.util.image import get_image_by_tag


class Metabase:
    def __init__(self, environment_ingress: Ingress, chart: Chart):
        metabase_pvc = PersistentVolumeClaim(
            chart,
            id="metabase-postgres-pvc",
            access_modes=[PersistentVolumeAccessMode.READ_WRITE_ONCE],
            storage=Size.gibibytes(10),
            volume_mode=PersistentVolumeMode.FILE_SYSTEM,
            storage_class_name="standard-rwo",
        )

        metabase_pv = Volume.from_persistent_volume_claim(
            chart, id="metabase-postgres-volume", claim=metabase_pvc
        )

        postgres_deploy = Deployment(
            chart,
            "metabase-postgres",
            replicas=1,
            containers=[
                ContainerProps(
                    name="postgres",
                    image="postgres:latest",
                    port=5432,
                    resources=ContainerResources(
                        cpu=CpuResources(request=Cpu.millis(100), limit=Cpu.millis(300)),
                        memory=MemoryResources(request=Size.mebibytes(128)),
                    ),
                    env_variables={
                        "POSTGRES_DB": EnvValue.from_value("metabase"),
                        "POSTGRES_USER": EnvValue.from_value("metabase"),
                        "POSTGRES_PASSWORD": EnvValue.from_value("metabase"),
                    },
                    security_context=ContainerSecurityContextProps(
                        ensure_non_root=False,
                        read_only_root_filesystem=False,
                    ),
                    volume_mounts=[
                        VolumeMount(
                            path="/var/lib/postgresql/data", volume=metabase_pv, sub_path="postgres"
                        )
                    ],
                ),
            ],
        )

        metabase_postgres_service = Service(
            chart,
            "metabase-postgres-service",
            type=ServiceType.CLUSTER_IP,
            ports=[ServicePort(port=5432, target_port=5432)],
            selector=postgres_deploy.to_pod_selector(),
        )

        deploy = Deployment(
            chart,
            "metabase-deployment",
            replicas=1,
            containers=[
                ContainerProps(
                    name="metabase",
                    image="metabase/metabase:v0.51.5",
                    port=3000,
                    resources=ContainerResources(
                        cpu=CpuResources(request=Cpu.millis(100), limit=Cpu.millis(300)),
                        # memory=MemoryResources(
                        #     request=Size.mebibytes(128)
                        # ),
                    ),
                    env_variables={
                        "MB_DB_TYPE": EnvValue.from_value("postgres"),
                        "MB_DB_DBNAME": EnvValue.from_value("metabase"),
                        "MB_DB_PORT": EnvValue.from_value(str(int(metabase_postgres_service.port))),
                        "MB_DB_USER": EnvValue.from_value("metabase"),
                        "MB_DB_PASS": EnvValue.from_value("metabase"),
                        "MB_DB_HOST": EnvValue.from_value(metabase_postgres_service.name),
                    },
                    liveness=Probe.from_http_get(
                        path="/api/health",
                        initial_delay_seconds=Duration.seconds(600),
                    ),
                    readiness=Probe.from_http_get(
                        path="/api/health",
                        initial_delay_seconds=Duration.seconds(600),
                    ),
                    security_context=ContainerSecurityContextProps(
                        ensure_non_root=False,
                        read_only_root_filesystem=False,
                    ),
                ),
            ],
        )
        service = Service(
            chart,
            "metabase-service",
            type=ServiceType.CLUSTER_IP,
            ports=[ServicePort(port=3000, target_port=3000)],
            selector=deploy.to_pod_selector(),
        )

        environment_ingress.add_host_rule(
            "metabase.beenition.com", "/", IngressBackend.from_service(service)
        )
