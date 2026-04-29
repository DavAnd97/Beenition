from cdk8s import Size, Chart
from cdk8s_plus_28 import (
    Deployment,
    ContainerProps,
    Service,
    ServicePort,
    ServiceType,
    ContainerResources,
    CpuResources,
    Cpu,
    MemoryResources,
    ContainerSecurityContextProps,
    PersistentVolumeClaim,
    PersistentVolumeAccessMode,
    PersistentVolumeMode,
    VolumeMount,
    Volume,
    EnvValue,
)


class Postgres:
    def __init__(self, chart: Chart):
        pvc = PersistentVolumeClaim(
            chart,
            id="postgres-pvc",
            access_modes=[PersistentVolumeAccessMode.READ_WRITE_ONCE],
            storage=Size.gibibytes(100),
            volume_mode=PersistentVolumeMode.FILE_SYSTEM,
            storage_class_name="standard-rwo",
        )

        volume = Volume.from_persistent_volume_claim(chart, id="postgres-volume", claim=pvc)

        deploy = Deployment(
            chart,
            "postgis-deployment",
            replicas=1,
            volumes=[volume],
            containers=[
                ContainerProps(
                    name="postgis",
                    image="postgis/postgis:17-3.5",
                    port=5432,
                    resources=ContainerResources(
                        cpu=CpuResources(request=Cpu.millis(100)),
                        memory=MemoryResources(request=Size.mebibytes(128)),
                    ),
                    volume_mounts=[
                        VolumeMount(
                            path="/var/lib/postgresql/data", volume=volume, sub_path="postgres"
                        )
                    ],
                    env_variables={
                        "POSTGRES_DB": EnvValue.from_value("beenition"),
                        "POSTGRES_USER": EnvValue.from_value("beenition"),
                        "POSTGRES_PASSWORD": EnvValue.from_value("beenition"),
                    },
                    security_context=ContainerSecurityContextProps(
                        ensure_non_root=False,
                        read_only_root_filesystem=False,
                    ),
                ),
            ],
        )

        self.postgres_service = Service(
            chart,
            "postgis-service",
            type=ServiceType.CLUSTER_IP,
            ports=[ServicePort(port=5432, target_port=5432)],
            selector=deploy.to_pod_selector(),
        )

    @property
    def service(self):
        return self.postgres_service
